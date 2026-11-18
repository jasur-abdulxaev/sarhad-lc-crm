from django.db import migrations

APPEND_ONLY = ('invoice', 'payment', 'allocation', 'refund', 'allocationreversal', 'invoiceadjustment', 'idempotencyrecord')
VERSIONED = ('billingterms', 'enrollmentfreeze')
FORWARD = """
CREATE FUNCTION billing_history_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'Billing history is append-only; use a correction or reversal' USING ERRCODE = '23514';
END;
$$;
CREATE FUNCTION billing_policy_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP = 'UPDATE' THEN
    IF OLD.is_active AND NOT NEW.is_active AND NEW.version = OLD.version + 1
       AND (to_jsonb(NEW) - ARRAY['is_active','version','updated_at']) =
           (to_jsonb(OLD) - ARRAY['is_active','version','updated_at']) THEN
      RETURN NEW;
    END IF;
  END IF;
  RAISE EXCEPTION 'Billing policy history cannot be overwritten' USING ERRCODE = '23514';
END;
$$;
"""
for table in APPEND_ONLY:
    FORWARD += f'CREATE TRIGGER history_guard BEFORE UPDATE OR DELETE ON billing_{table} FOR EACH ROW EXECUTE FUNCTION billing_history_guard();\n'
for table in VERSIONED:
    FORWARD += f'CREATE TRIGGER policy_guard BEFORE UPDATE OR DELETE ON billing_{table} FOR EACH ROW EXECUTE FUNCTION billing_policy_guard();\n'
REVERSE = ''.join(f'DROP TRIGGER history_guard ON billing_{table};\n' for table in APPEND_ONLY)
REVERSE += ''.join(f'DROP TRIGGER policy_guard ON billing_{table};\n' for table in VERSIONED)
REVERSE += 'DROP FUNCTION billing_history_guard(); DROP FUNCTION billing_policy_guard();'


class Migration(migrations.Migration):
    dependencies = [('billing', '0004_remove_enrollmentfreeze_freeze_no_overlap_and_more')]
    operations = [migrations.RunSQL(FORWARD, REVERSE)]
