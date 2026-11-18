from django.db import migrations

FORWARD = """
CREATE FUNCTION coin_history_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 RAISE EXCEPTION 'Coin history is append-only; use reversal' USING ERRCODE = '23514';
END;
$$;
"""
TABLES = ('coinentry', 'redemption', 'coinrequest')
for table in TABLES:
    FORWARD += f'CREATE TRIGGER coin_history BEFORE UPDATE OR DELETE ON gamification_{table} FOR EACH ROW EXECUTE FUNCTION coin_history_guard();\n'
REVERSE = ''.join(f'DROP TRIGGER coin_history ON gamification_{table};\n' for table in TABLES)
REVERSE += 'DROP FUNCTION coin_history_guard();'


class Migration(migrations.Migration):
    dependencies = [('gamification', '0001_initial')]
    operations = [migrations.RunSQL(FORWARD, REVERSE)]
