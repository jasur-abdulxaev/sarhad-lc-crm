from django.db import migrations

TABLES = ('payrollsource', 'payrollline', 'cashentry', 'reportsnapshot')
FORWARD = """
CREATE FUNCTION reporting_history_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 RAISE EXCEPTION 'Reporting financial history is append-only' USING ERRCODE = '23514';
END;
$$;
CREATE FUNCTION salary_history_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP = 'UPDATE' THEN
  IF NEW.end_date IS NOT NULL AND NEW.end_date >= (CURRENT_TIMESTAMP AT TIME ZONE 'Asia/Tashkent')::date
   AND (OLD.end_date IS NULL OR NEW.end_date <= OLD.end_date) AND NEW.version=OLD.version+1
   AND (to_jsonb(NEW) - ARRAY['end_date','version','updated_at']) =
       (to_jsonb(OLD) - ARRAY['end_date','version','updated_at']) THEN RETURN NEW;
  END IF;
 END IF;
 RAISE EXCEPTION 'Salary history cannot be overwritten' USING ERRCODE = '23514';
END;
$$;
"""
for table in TABLES:
    FORWARD += f'CREATE TRIGGER reporting_history BEFORE UPDATE OR DELETE ON reporting_{table} FOR EACH ROW EXECUTE FUNCTION reporting_history_guard();\n'
FORWARD += 'CREATE TRIGGER salary_history BEFORE UPDATE OR DELETE ON reporting_salaryagreement FOR EACH ROW EXECUTE FUNCTION salary_history_guard();'
REVERSE = ''.join(f'DROP TRIGGER reporting_history ON reporting_{table};\n' for table in TABLES)
REVERSE += 'DROP TRIGGER salary_history ON reporting_salaryagreement; DROP FUNCTION salary_history_guard(); DROP FUNCTION reporting_history_guard();'


class Migration(migrations.Migration):
    dependencies = [('reporting', '0002_alter_cashentry_reversal_of')]
    operations = [migrations.RunSQL(FORWARD, REVERSE)]
