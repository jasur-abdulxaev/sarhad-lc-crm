import csv
from collections import defaultdict
from datetime import date, datetime, time
from cloudflare.compat import repeatable_read
from io import StringIO
from zoneinfo import ZoneInfo

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import connection, transaction
from django.db.models import Count, Exists, Max, OuterRef, Q, Sum
from django.utils import timezone

from accounts.models import User
from academics.lessons import tashkent_today
from academics.models import LessonSession, SessionRoster
from academics.services import Conflict
from billing import services as billing
from billing.models import Allocation, AllocationReversal, Invoice, InvoiceAdjustment, Payment, Refund
from gamification.models import CoinEntry
from .models import CashEntry, PayrollLine, ReportSnapshot, SalaryAgreement
from .payroll import lock_reporting, pending_sources

FORMULA = 'management-month-v2'


def attendance_buckets(marks):
    return {
        'present': marks.get('present', 0) + marks.get('late', 0),
        'absent': marks.get('absent', 0) + marks.get('excused', 0),
        'unmarked': marks.get('unmarked', 0),
    }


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
    invoices = Invoice.objects.filter(billing_month__lte=month).values_list('id', 'billing_month', 'gross', 'discount', 'net',
        'enrollment__student_id', 'enrollment__student__full_name', 'enrollment__student__internal_code',
        'enrollment__group_id', 'enrollment__group__name')
    adjustments = defaultdict(int)
    for invoice_id, amount in InvoiceAdjustment.objects.filter(created_at__lt=cutoff).values_list('invoice_id', 'amount'):
        adjustments[invoice_id] += amount
    allocated = defaultdict(int)
    by_payment = defaultdict(int)
    allocations = Allocation.objects.filter(Q(effective_at__lt=cutoff) | Q(effective_at__isnull=True, created_at__lt=cutoff))
    for invoice_id, payment_id, amount in allocations.values_list('invoice_id', 'payment_id', 'amount'):
        allocated[invoice_id] += amount
        by_payment[payment_id] += amount
    reversals = AllocationReversal.objects.filter(Q(refund__paid_at__lt=cutoff) | Q(adjustment__created_at__lt=cutoff)).select_related('allocation')
    for invoice_id, payment_id, amount in reversals.values_list('allocation__invoice_id', 'allocation__payment_id', 'amount'):
        allocated[invoice_id] -= amount
        by_payment[payment_id] -= amount
    refunded = defaultdict(int)
    for payment_id, amount in Refund.objects.filter(paid_at__lt=cutoff).values_list('payment_id', 'amount'):
        refunded[payment_id] += amount
    students, groups = {}, {}
    summary = dict(gross=0, discount=0, billed_net=0, collected=0, refunds=0, net_receipts=0,
        expenses=0, payouts=0, net_cash_movement=0, debt=0, credit=0)
    for invoice_id, invoice_month, gross, discount, net, student_id, student_name, code, group_id, group_name in invoices:
        student_id, group_id = str(student_id), str(group_id)
        students.setdefault(student_id, {'id': student_id, 'name': student_name,
            'code': code, 'debt': 0, 'credit': 0, 'billed_net': 0})
        groups.setdefault(group_id, {'id': group_id, 'name': group_name, 'debt': 0, 'billed_net': 0})
        obligation = net + adjustments[invoice_id]
        debt = max(0, obligation - allocated[invoice_id])
        summary['debt'] += debt
        students[student_id]['debt'] += debt
        groups[group_id]['debt'] += debt
        if invoice_month == month:
            summary['gross'] += gross
            summary['discount'] += discount
            summary['billed_net'] += obligation
            students[student_id]['billed_net'] += obligation
            groups[group_id]['billed_net'] += obligation
    for payment_id, amount, received_at, student_id, student_name, code in Payment.objects.filter(
        received_at__lt=cutoff).values_list('id', 'amount', 'received_at', 'student_id', 'student__full_name', 'student__internal_code'):
        credit = max(0, amount - refunded[payment_id] - by_payment[payment_id])
        summary['credit'] += credit
        student_id = str(student_id)
        students.setdefault(student_id, {'id': student_id, 'name': student_name,
            'code': code, 'debt': 0, 'credit': 0, 'billed_net': 0})
        students[student_id]['credit'] += credit
        if received_at >= start:
            summary['collected'] += amount
    summary['refunds'] = billing.total(Refund.objects.filter(paid_at__gte=start, paid_at__lt=cutoff))
    summary['net_receipts'] = summary['collected'] - summary['refunds']
    cash = CashEntry.objects.filter(paid_at__gte=start, paid_at__lt=cutoff)
    cash_totals = cash.aggregate(expenses=Sum('amount', filter=Q(kind='expense')),
        payouts=Sum('amount', filter=Q(kind='payout')))
    summary['expenses'] = cash_totals['expenses'] or 0
    summary['payouts'] = cash_totals['payouts'] or 0
    summary['net_cash_movement'] = summary['net_receipts'] - summary['expenses'] - summary['payouts']
    payroll = []
    # Group once instead of four aggregate round trips for every teacher.
    accrued_by_teacher = {row['teacher_id']: row for row in PayrollLine.objects.filter(
        source__effective_at__lt=cutoff).values('teacher_id').annotate(
            to_date=Sum('amount'), period=Sum('amount', filter=Q(source__effective_at__gte=start)))}
    paid_by_teacher = {row['teacher_id']: row for row in CashEntry.objects.filter(
        kind='payout', paid_at__lt=cutoff).values('teacher_id').annotate(
            to_date=Sum('amount'), period=Sum('amount', filter=Q(paid_at__gte=start)))}
    agreed = SalaryAgreement.objects.filter(teacher=OuterRef('teacher'), start_date__lte=OuterRef('local_date')).filter(
        Q(end_date__isnull=True) | Q(end_date__gte=OuterRef('local_date')))
    no_rate = set(LessonSession.objects.filter(local_date__gte=month, local_date__lt=end.date()).exclude(status='cancelled').exclude(
        Exists(agreed)).order_by().values_list('teacher', flat=True))
    for teacher in User.objects.filter(role='TEACHER').order_by('username'):
        accrued_totals = accrued_by_teacher.get(teacher.pk, {})
        paid_totals = paid_by_teacher.get(teacher.pk, {})
        accrued = accrued_totals.get('period') or 0
        paid = paid_totals.get('period') or 0
        accrued_to_date = accrued_totals.get('to_date') or 0
        paid_to_date = paid_totals.get('to_date') or 0
        payroll.append({'id': str(teacher.pk), 'name': teacher.get_full_name() or teacher.username,
            'accrued': accrued, 'paid': paid, 'payable': accrued_to_date - paid_to_date,
            'no_rate': teacher.pk in no_rate})
    roster = SessionRoster.objects.filter(session__local_date__gte=month,
        session__local_date__lt=end.date(), session__local_date__lte=timezone.localtime(cutoff, ZoneInfo('Asia/Tashkent')).date()).exclude(session__status='cancelled')
    marks = {row['mark']: row['count'] for row in roster.order_by().values('mark').annotate(count=Count('pk'))}
    attendance = attendance_buckets(marks)
    marked = sum(value for mark, value in attendance.items() if mark != 'unmarked')
    attendance['completeness'] = round(marked * 100 / sum(attendance.values()), 1) if sum(attendance.values()) else None
    attendance['percent'] = round(attendance['present'] * 100 / marked, 1) if marked else None
    entries = CoinEntry.objects.filter(created_at__gte=start, created_at__lt=cutoff)
    coin_totals = {row['kind']: row['amount'] for row in entries.order_by().values('kind').annotate(amount=Sum('amount'))}
    coins = {kind: coin_totals.get(kind, 0) for kind in CoinEntry.Kind.values}
    # Coins buy real gifts, so many small awards must be as visible as one big one (D74).
    kept = Q(reversal__isnull=True) | Q(reversal__created_at__gte=cutoff)
    givers = [{'name': f"{row['actor__first_name']} {row['actor__last_name']}".strip() or row['actor__username'],
        'times': row['times'], 'given': row['given'] or 0, 'returned': row['total'] - (row['given'] or 0)}
        for row in entries.filter(kind='earn').order_by().values('actor', 'actor__username', 'actor__first_name', 'actor__last_name').annotate(
            times=Count('pk'), total=Sum('amount'), given=Sum('amount', filter=kept)).order_by('-total', 'actor__username')]
    largest = list(entries.filter(kind='earn').order_by('-amount', 'id').values(
        'amount', 'actor__username', 'wallet__student__full_name', 'group__name')[:10])
    pending = pending_sources()
    body = {'month': str(month), 'formula': FORMULA, 'generated_at': now.isoformat(), 'as_of': cutoff.isoformat(),
        'summary': summary, 'students': sorted(students.values(), key=lambda row: (row['name'], row['id'])),
        'groups': sorted(groups.values(), key=lambda row: (row['name'], row['id'])), 'payroll': payroll,
        'attendance': attendance, 'coins': coins, 'coin_givers': givers, 'largest_awards': largest, 'payroll_pending': pending}
    body['fingerprint'] = report_hash(body)
    return body


def report_hash(body):
    return billing.digest({key: value for key, value in body.items() if key not in ('generated_at', 'as_of', 'fingerprint')})


def month_report(*, actor, month):
    def authorize():
        # A report is a read: locking the account serialized every concurrent
        # report from the same admin for the entire collection transaction.
        if not User.objects.filter(pk=actor.pk, is_active=True, role__in=['ADMIN', 'SUPERADMIN']).exists():
            raise PermissionDenied

    if connection.in_atomic_block:
        authorize()
        return collect(month)
    with transaction.atomic():
        repeatable_read()
        authorize()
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
    for row in body.get('coin_givers', []):  # saved copies from before D74 have none
        rows.extend([['Coin bergan', row['name'], row[key], key] for key in ('given', 'returned', 'times')])
    for row in body['largest_awards']:
        rows.append(['Yirik award', row['wallet__student__full_name'], row['amount'],
            row['actor__username'] + ' · ' + (row['group__name'] or '')])
    for row in rows:
        writer.writerow([safe_cell(value) for value in row])
    return '\ufeff' + output.getvalue()
