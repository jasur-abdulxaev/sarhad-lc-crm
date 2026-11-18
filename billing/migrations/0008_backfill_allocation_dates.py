from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [('billing', '0007_allocation_effective_at')]
    operations = [migrations.RunSQL("""
        ALTER TABLE billing_allocation DISABLE TRIGGER history_guard;
        UPDATE billing_allocation a SET effective_at = CASE
          WHEN EXISTS (SELECT 1 FROM billing_idempotencyrecord r WHERE r.operation='payment'
            AND r.result_id=a.payment_id AND r.created_at >= a.created_at) THEN p.received_at
          WHEN EXISTS (SELECT 1 FROM billing_idempotencyrecord r WHERE r.operation='allocate'
            AND r.result_id=a.id) THEN a.created_at
          ELSE NULL END
        FROM billing_payment p WHERE p.id=a.payment_id AND a.effective_at IS NULL;
        ALTER TABLE billing_allocation ENABLE TRIGGER history_guard;
    """, migrations.RunSQL.noop)]
