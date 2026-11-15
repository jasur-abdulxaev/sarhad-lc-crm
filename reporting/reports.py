import csv
from collections import defaultdict
from datetime import date, datetime, time
from io import StringIO
from zoneinfo import ZoneInfo

from django.core.exceptions import ValidationError
from django.db import connection, transaction
from django.db.models import Max
from django.utils import timezone

from accounts.models import User
from academics.lessons import tashkent_today
from academics.models import SessionRoster
from academics.services import Conflict, _actor
from billing import services as billing
from billing.models import Allocation, AllocationReversal, Invoice, InvoiceAdjustment, Payment, Refund
from gamification.models import CoinEntry
from .models import CashEntry, PayrollLine, ReportSnapshot
from .payroll import lock_reporting, pending_sources

FORMULA = 'management-month-v1'


def bounds(month):
    if not isinstance(month, date) or month.day != 1 or month > tashkent_today().replace(day=1):
        raise ValidationError('Joriy yoki o‘tgan oyning birinchi sanasini tanlang.')
    next_month = month.replace(year=month.year + 1, month=1) if month.month == 12 else month.replace(month=month.month + 1)
    zone = ZoneInfo('Asia/Tashkent')
    return datetime.combine(month, time.min, zone), datetime.combine(next_month, time.min, zone)


def collect(month):
    start, end = bounds(month)
    now = timezone.now()
    cutoff = min(end, now)
    invoices = list(Invoice.objects.filter(billing_month__lte=month).select_related('enrollment__student', 'enrollment__group'))
    adjustments = defaultdict(int)
    for row in InvoiceAdjustment.objects.filter(created_at__lt=cutoff):
        adjustments[row.invoice_id] += row.amount
    allocated = defaultdict(int)
    by_payment = defaultdict(int)
    from django.db.models import Q
    allocations = Allocation.objects.filter(Q(effective_at__lt=cutoff) | Q(effective_at__isnull=True, created_at__lt=cutoff))
    for row in allocations:
        allocated[row.invoice_id] += row.amount
        by_payment[row.payment_id] += row.amount
    reversals = AllocationReversal.objects.filter(Q(refund__paid_at__lt=cutoff) | Q(adjustment__created_at__lt=cutoff)).select_related('allocation')
    for row in reversals:
        allocated[row.allocation.invoice_id] -= row.amount
        by_payment[row.allocation.payment_id] -= row.amount
    refunded = defaultdict(int)
    for row in Refund.objects.filter(paid_at__lt=cutoff):
        refunded[row.payment_id] += row.amount
    students, groups = {}, {}
    summary = dict(gross=0, discount=0, billed_net=0, collected=0, refunds=0, net_receipts=0,
        expenses=0, payouts=0, net_cash_movement=0, debt=0, credit=0)
    for invoice in invoices:
        student, group = invoice.enrollment.student, invoice.enrollment.group
        students.setdefault(str(student.pk), {'id': str(student.pk), 'name': student.full_name,
            'code': student.internal_code, 'debt': 0, 'credit': 0, 'billed_net': 0})
        groups.setdefault(str(group.pk), {'id': str(group.pk), 'name': group.name, 'debt': 0, 'billed_net': 0})
        obligation = invoice.net + adjustments[invoice.pk]
        debt = max(0, obligation - allocated[invoice.pk])
        summary['debt'] += debt
        students[str(student.pk)]['debt'] += debt
        groups[str(group.pk)]['debt'] += debt
        if invoice.billing_month == month:
            summary['gross'] += invoice.gross
            summary['discount'] += invoice.discount
            summary['billed_net'] += obligation
            students[str(student.pk)]['billed_net'] += obligation
            groups[str(group.pk)]['billed_net'] += obligation
    for payment in Payment.objects.filter(received_at__lt=cutoff).select_related('student'):
        credit = max(0, payment.amount - refunded[payment.pk] - by_payment[payment.pk])
        summary['credit'] += credit
        student = payment.student
        students.setdefault(str(student.pk), {'id': str(student.pk), 'name': student.full_name,
            'code': student.internal_code, 'debt': 0, 'credit': 0, 'billed_net': 0})
        students[str(student.pk)]['credit'] += credit
        if payment.received_at >= start:
            summary['collected'] += payment.amount
    summary['refunds'] = billing.total(Refund.objects.filter(paid_at__gte=start, paid_at__lt=cutoff))
    summary['net_receipts'] = summary['collected'] - summary['refunds']
    cash = CashEntry.objects.filter(paid_at__gte=start, paid_at__lt=cutoff)
    summary['expenses'] = billing.total(cash.filter(kind='expense'))
    summary['payouts'] = billing.total(cash.filter(kind='payout'))
    summary['net_cash_movement'] = summary['net_receipts'] - summary['expenses'] - summary['payouts']
    payroll = []
    for teacher in User.objects.filter(role='TEACHER').order_by('username'):
        lines = PayrollLine.objects.filter(teacher=teacher)
        accrued = billing.total(lines.filter(source__effective_at__gte=start, source__effective_at__lt=cutoff))
        paid = billing.total(cash.filter(kind='payout', teacher=teacher))
        accrued_to_date = billing.total(lines.filter(source__effective_at__lt=cutoff))
        paid_to_date = billing.total(CashEntry.objects.filter(kind='payout', teacher=teacher, paid_at__lt=cutoff))
        payroll.append({'id': str(teacher.pk), 'name': teacher.get_full_name() or teacher.username,
            'accrued': accrued, 'paid': paid, 'payable': accrued_to_date - paid_to_date})
    roster = SessionRoster.objects.filter(session__local_date__gte=month,
        session__local_date__lt=end.date(), session__local_date__lte=timezone.localtime(cutoff, ZoneInfo('Asia/Tashkent')).date()).exclude(session__status='cancelled')
    attendance = {mark: roster.filter(mark=mark).count() for mark in SessionRoster.Mark.values}
    marked = sum(value for mark, value in attendance.items() if mark != 'unmarked')
    attendance['completeness'] = round(marked * 100 / sum(attendance.values()), 1) if sum(attendance.values()) else None
    attendance['percent'] = round((attendance['present'] + attendance['late']) * 100 / marked, 1) if marked else None
    entries = CoinEntry.objects.filter(created_at__gte=start, created_at__lt=cutoff)
    coins = {kind: billing.total(entries.filter(kind=kind)) for kind in CoinEntry.Kind.values}
    largest = list(entries.filter(kind='earn').order_by('-amount', 'id').values(
        'amount', 'actor__username', 'wallet__student__full_name', 'group__name')[:10])
    pending = pending_sources()
    body = {'month': str(month), 'formula': FORMULA, 'generated_at': now.isoformat(), 'as_of': cutoff.isoformat(),
        'summary': summary, 'students': sorted(students.values(), key=lambda row: (row['name'], row['id'])),
        'groups': sorted(groups.values(), key=lambda row: (row['name'], row['id'])), 'payroll': payroll,
        'attendance': attendance, 'coins': coins, 'largest_awards': largest, 'payroll_pending': pending}
    body['fingerprint'] = report_hash(body)
    return body


def report_hash(body):
    return billing.digest({key: value for key, value in body.items() if key not in ('generated_at', 'as_of', 'fingerprint')})


def month_report(*, actor, month):
    if connection.in_atomic_block:
        _actor(actor)
        return collect(month)
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ')
        _actor(actor)
        return collect(month)


def snapshot(*, actor, month, fingerprint, reason, key):
    body = month_report(actor=actor, month=month)
    return persist_snapshot(actor=actor, month=month, fingerprint=fingerprint, reason=reason, key=key, body=body)


@transaction.atomic
def persist_snapshot(*, actor, month, fingerprint, reason, key, body):
    actor = lock_reporting(actor)
    payload = dict(month=month, fingerprint=fingerprint, reason=reason)
    key, result = billing.request_result(actor, 'report-snapshot', key, payload, ReportSnapshot)
    if result:
        return result
    if not reason.strip() or len(reason) > 300:
        raise ValidationError('Snapshot/tahrir sababi kerak.')
    if report_hash(body) != fingerprint:
        raise Conflict('Hisobot o‘zgargan. Yangilab qayta tekshiring.')
    version = (ReportSnapshot.objects.filter(month=month).aggregate(value=Max('version'))['value'] or 0) + 1
    obj = ReportSnapshot.objects.create(month=month, version=version, body=body, fingerprint=fingerprint, reason=reason, actor=actor)
    return billing.finish(actor, 'report-snapshot', key, payload, obj, reason)


def safe_cell(value):
    if isinstance(value, str) and value.lstrip().startswith(('=', '+', '-', '@', '\t', '\r', '\n')):
        return "'" + value
    return value


def export_csv(body):
    output = StringIO(newline='')
    writer = csv.writer(output)
    writer.writerow(['Bo‘lim', 'Nomi', 'Qiymat', 'Tafsilot'])
    rows = [['Hisobot', 'Oy', body['month'], body['formula']], ['Hisobot', 'Yaratilgan', body['generated_at'], body['as_of']]]
    rows.extend(['Jami', key, value, 'UZS'] for key, value in body['summary'].items())
    for row in body['students']:
        rows.extend([['O‘quvchi', row['name'], row[key], row['code'] + ' · ' + key] for key in ('billed_net', 'debt', 'credit')])
    for row in body['groups']:
        rows.extend([['Guruh', row['name'], row[key], key] for key in ('billed_net', 'debt')])
    for row in body['payroll']:
        rows.extend([['Maosh', row['name'], row[key], key] for key in ('accrued', 'paid', 'payable')])
    rows.extend(['Davomat', key, value, ''] for key, value in body['attendance'].items())
    rows.extend(['Coin', key, value, ''] for key, value in body['coins'].items())
    rows.append(['Maosh', 'Kutilayotgan manbalar', body['payroll_pending'], ''])
    for row in body['largest_awards']:
        rows.append(['Yirik award', row['wallet__student__full_name'], row['amount'],
            row['actor__username'] + ' · ' + (row['group__name'] or '')])
    for row in rows:
        writer.writerow([safe_cell(value) for value in row])
    return '\ufeff' + output.getvalue()
