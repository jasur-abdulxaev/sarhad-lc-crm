"""Read-only ledger reconciliation and complete database fingerprints."""
import hashlib
import json
import re

from django.apps import apps
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.db.models import F, Sum
from django.db.models.functions import Coalesce

from billing.models import Allocation, AllocationReversal, Invoice, Payment, Refund
from billing.services import available, invoice_state, total
from gamification.models import CoinEntry, CoinWallet, Redemption
from reporting.models import PayrollLine, PayrollPosition


def inspect():
    errors = []
    early_refunds = Refund.objects.filter(paid_at__lt=F('payment__received_at'))
    early_reversals = AllocationReversal.objects.filter(refund__isnull=False).annotate(
        allocation_time=Coalesce('allocation__effective_at', 'allocation__created_at')).filter(
        refund__paid_at__lt=F('allocation_time'))
    errors.extend(f'refund-date:{pk}' for pk in early_refunds.values_list('pk', flat=True)[:20])
    errors.extend(f'refund-allocation-date:{pk}' for pk in early_reversals.values_list('pk', flat=True)[:20])
    for payment in Payment.objects.all():
        if available(payment) < 0 or total(payment.refunds.all()) > payment.amount:
            errors.append(f'payment:{payment.pk}')
    for invoice in Invoice.objects.all():
        state = invoice_state(invoice)
        if invoice.gross - invoice.discount != invoice.net or state['obligation'] < 0 or state['paid'] > state['obligation']:
            errors.append(f'invoice:{invoice.pk}')
    for allocation in Allocation.objects.all():
        if total(allocation.reversals.all()) > allocation.amount:
            errors.append(f'allocation:{allocation.pk}')
    for wallet in CoinWallet.objects.all():
        if total(wallet.entries.all()) != wallet.balance:
            errors.append(f'wallet:{wallet.pk}')
    reversible_kinds = {CoinEntry.Kind.EARN, CoinEntry.Kind.REDEEM, CoinEntry.Kind.DEDUCTION}
    for entry in CoinEntry.objects.filter(reversal_of__isnull=False).select_related('reversal_of'):
        original = entry.reversal_of
        if entry.amount != -original.amount or entry.wallet_id != original.wallet_id or original.kind not in reversible_kinds:
            errors.append(f'coin-reversal:{entry.pk}')
    for redemption in Redemption.objects.select_related('entry'):
        if redemption.entry.kind != 'redeem' or redemption.entry.amount != -redemption.quantity * redemption.unit_price:
            errors.append(f'redemption:{redemption.pk}')
    for position in PayrollPosition.objects.select_related('allocation'):
        if position.remaining != position.allocation.amount - total(position.allocation.reversals.all()):
            errors.append(f'payroll-position:{position.pk}')
        shares = {str(row['teacher_id']): row['amount'] for row in PayrollLine.objects.filter(
            allocation_id=position.pk).values('teacher_id').annotate(amount=Sum('amount')) if row['amount']}
        if shares != position.shares:
            errors.append(f'payroll-shares:{position.pk}')
    if errors:
        raise CommandError('Ledger integrity failed: ' + ', '.join(errors[:20]))
    tables = {}
    for model in sorted(apps.get_models(), key=lambda model: model._meta.label_lower):
        digest = hashlib.sha256()
        count = 0
        for row in model.objects.order_by(model._meta.pk.name).values().iterator(chunk_size=500):
            digest.update(json.dumps(row, sort_keys=True, default=str, separators=(',', ':')).encode())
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
            with connection.cursor() as cursor:
                cursor.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
                if snapshot:
                    cursor.execute(f"SET TRANSACTION SNAPSHOT '{snapshot}'")
            result = inspect()
        self.stdout.write(json.dumps(result, sort_keys=True) if options['json'] else
            f"Ledger integrity PASS; {len(result['tables'])} table fingerprints checked.")
