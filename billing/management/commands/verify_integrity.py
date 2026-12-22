"""Read-only ledger reconciliation and complete database fingerprints."""
import hashlib
import json
import re
from collections import defaultdict

from django.apps import apps
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import F, Sum
from django.db.models.functions import Coalesce

from cloudflare.compat import repeatable_read
from billing.models import Allocation, AllocationReversal, Invoice, InvoiceAdjustment, Payment, Refund
from gamification.models import CoinEntry, CoinWallet, Redemption
from reporting.models import PayrollLine, PayrollPosition


def _totals(model, field):
    return dict(model.objects.order_by().values(field).annotate(total=Sum('amount')).values_list(field, 'total'))


def _plain(value):
    # str() of a photo is a memory address, different on every run.
    return bytes(value).hex() if isinstance(value, (bytes, memoryview)) else str(value)


def inspect():
    errors = []
    early_refunds = Refund.objects.filter(paid_at__lt=F('payment__received_at'))
    early_reversals = AllocationReversal.objects.filter(refund__isnull=False).annotate(
        allocation_time=Coalesce('allocation__effective_at', 'allocation__created_at')).filter(
        refund__paid_at__lt=F('allocation_time'))
    errors.extend(f'refund-date:{pk}' for pk in early_refunds.values_list('pk', flat=True)[:20])
    errors.extend(f'refund-allocation-date:{pk}' for pk in early_reversals.values_list('pk', flat=True)[:20])
    refunds = _totals(Refund, 'payment_id')
    paid = _totals(Allocation, 'payment_id')
    returned_allocations = _totals(AllocationReversal, 'allocation__payment_id')
    for payment in Payment.objects.all():
        returned = refunds.get(payment.pk, 0)
        allocated = paid.get(payment.pk, 0) - returned_allocations.get(payment.pk, 0)
        if payment.amount - returned - allocated < 0 or returned > payment.amount:
            errors.append(f'payment:{payment.pk}')
    changes = _totals(InvoiceAdjustment, 'invoice_id')
    billed = _totals(Allocation, 'invoice_id')
    released = _totals(AllocationReversal, 'allocation__invoice_id')
    for invoice in Invoice.objects.all():
        obligation = invoice.net + changes.get(invoice.pk, 0)
        applied = billed.get(invoice.pk, 0) - released.get(invoice.pk, 0)
        if invoice.gross - invoice.discount != invoice.net or obligation < 0 or applied > obligation:
            errors.append(f'invoice:{invoice.pk}')
    reversals = _totals(AllocationReversal, 'allocation_id')
    for allocation in Allocation.objects.all():
        if reversals.get(allocation.pk, 0) > allocation.amount:
            errors.append(f'allocation:{allocation.pk}')
    balances = _totals(CoinEntry, 'wallet_id')
    for wallet in CoinWallet.objects.all():
        if balances.get(wallet.pk, 0) != wallet.balance:
            errors.append(f'wallet:{wallet.pk}')
    reversible_kinds = {CoinEntry.Kind.EARN, CoinEntry.Kind.REDEEM, CoinEntry.Kind.DEDUCTION}
    for entry in CoinEntry.objects.filter(reversal_of__isnull=False).select_related('reversal_of'):
        original = entry.reversal_of
        if entry.amount != -original.amount or entry.wallet_id != original.wallet_id or original.kind not in reversible_kinds:
            errors.append(f'coin-reversal:{entry.pk}')
    for redemption in Redemption.objects.select_related('entry'):
        if redemption.entry.kind != 'redeem' or redemption.entry.amount != -redemption.quantity * redemption.unit_price:
            errors.append(f'redemption:{redemption.pk}')
    payroll = defaultdict(dict)
    lines = PayrollLine.objects.order_by().values('allocation_id', 'teacher_id').annotate(
        total=Sum('amount')).values_list('allocation_id', 'teacher_id', 'total')
    for allocation_id, teacher_id, amount in lines:
        if amount:
            payroll[allocation_id][str(teacher_id)] = amount
    for position in PayrollPosition.objects.select_related('allocation'):
        if position.remaining != position.allocation.amount - reversals.get(position.pk, 0):
            errors.append(f'payroll-position:{position.pk}')
        if payroll.get(position.pk, {}) != position.shares:
            errors.append(f'payroll-shares:{position.pk}')
    if errors:
        raise CommandError('Ledger integrity failed: ' + ', '.join(errors[:20]))
    tables = {}
    for model in sorted(apps.get_models(), key=lambda model: model._meta.label_lower):
        digest = hashlib.sha256()
        count = 0
        for row in model.objects.order_by(model._meta.pk.name).values().iterator(chunk_size=500):
            digest.update(json.dumps(row, sort_keys=True, default=_plain, separators=(',', ':')).encode())
            digest.update(b'\n')
            count += 1
        tables[model._meta.label_lower] = {'rows': count, 'sha256': digest.hexdigest()}
    return {'schema': 1, 'integrity': 'pass', 'tables': tables}


class Command(BaseCommand):
    help = 'Read-only money/coin/payroll reconciliation and table hashes; no personal values are printed.'
    requires_system_checks = []

    def add_arguments(self, parser):
        parser.add_argument('--snapshot', help='PostgreSQL exported snapshot, while its exporting transaction remains open.')
        parser.add_argument('--json', action='store_true')

    def handle(self, *args, **options):
        snapshot = options['snapshot']
        if snapshot and not re.fullmatch(r'[0-9A-Fa-f-]+', snapshot):
            raise CommandError('Invalid PostgreSQL snapshot ID.')
        with transaction.atomic():
            repeatable_read(read_only=True, snapshot=snapshot)
            result = inspect()
        self.stdout.write(json.dumps(result, sort_keys=True) if options['json'] else
            f"Ledger integrity PASS; {len(result['tables'])} table fingerprints checked.")
