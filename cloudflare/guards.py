"""SQLite triggers and indexes that match the PostgreSQL history guards, exclusion constraints and weekday check.

They are rebuilt after every migrate: SQLite silently drops triggers when a table is remade.
"""
from django.apps import apps

APPEND_ONLY = {
    'billing': ('invoice', 'payment', 'allocation', 'refund', 'allocationreversal', 'invoiceadjustment', 'idempotencyrecord'),
    'gamification': ('coinentry', 'redemption', 'coinrequest'),
    'reporting': ('payrollsource', 'payrollline', 'cashentry', 'reportsnapshot'),
}
TODAY = "date('now', '+5 hours')"  # Asia/Tashkent has no daylight saving time.
PREFIX = 'sarhad_guard_'


def _trigger(name, event, table, message, when=''):
    when = f' WHEN {when}' if when else ''
    return (f'CREATE TRIGGER "{PREFIX}{name}" BEFORE {event} ON "{table}" FOR EACH ROW{when} '
            f"BEGIN SELECT RAISE(ABORT, '{message}'); END")


def _unchanged(model, allowed):
    return ' AND '.join(f'NEW."{f.column}" IS OLD."{f.column}"' for f in model._meta.concrete_fields if f.name not in allowed)


def _overlap(constraint, model):
    table, column = model._meta.db_table, lambda name: model._meta.get_field(name).column
    start, end = column(constraint.start), column(constraint.end)
    parts = [f'x."{model._meta.pk.column}" IS NOT NEW."{model._meta.pk.column}"']
    parts += [f'x."{column(name)}" = NEW."{column(name)}"' for name in constraint.same]
    parts += [f'(NEW."{end}" IS NULL OR x."{start}" <= NEW."{end}")', f'(x."{end}" IS NULL OR x."{end}" >= NEW."{start}")']
    active = ''
    if constraint.condition:
        if constraint.condition.children != [('is_active', True)]:
            raise ValueError(f'{constraint.name}: only is_active=True is supported')
        parts.append('x."is_active"')
        active = 'NEW."is_active" AND '
    return table, f'{active}EXISTS (SELECT 1 FROM "{table}" x WHERE {" AND ".join(parts)})'


def statements():
    from .compat import NoOverlap
    out = []
    for app, names in APPEND_ONLY.items():
        for name in names:
            table = apps.get_model(app, name)._meta.db_table
            for event in ('UPDATE', 'DELETE'):
                out.append(_trigger(f'history_{table}_{event.lower()}', event, table, 'History is append-only; use a correction or reversal'))
    for name in ('billingterms', 'enrollmentfreeze'):
        model = apps.get_model('billing', name)
        table, message = model._meta.db_table, 'Billing policy history cannot be overwritten'
        allowed = ('OLD."is_active" AND NOT NEW."is_active" AND NEW."version" = OLD."version" + 1 AND '
                   + _unchanged(model, {'is_active', 'version', 'updated_at'}))
        out += [_trigger(f'policy_{table}_update', 'UPDATE', table, message, f'({allowed}) IS NOT 1'),
                _trigger(f'policy_{table}_delete', 'DELETE', table, message)]
    model = apps.get_model('reporting', 'salaryagreement')
    table, message = model._meta.db_table, 'Salary history cannot be overwritten'
    allowed = (f'NEW."end_date" IS NOT NULL AND NEW."end_date" >= {TODAY} '
               'AND (OLD."end_date" IS NULL OR NEW."end_date" <= OLD."end_date") AND NEW."version" = OLD."version" + 1 AND '
               + _unchanged(model, {'end_date', 'version', 'updated_at'}))
    out += [_trigger(f'salary_{table}_update', 'UPDATE', table, message, f'({allowed}) IS NOT 1'),
            _trigger(f'salary_{table}_delete', 'DELETE', table, message)]
    for model in apps.get_models():
        for constraint in model._meta.constraints:
            if isinstance(constraint, NoOverlap):
                table, clash = _overlap(constraint, model)
                for event in ('INSERT', 'UPDATE'):
                    out.append(_trigger(f'{constraint.name}_{event.lower()}', event, table, f'overlap: {constraint.name}', clash))
            elif getattr(constraint, 'nulls_distinct', None) is False:
                # SQLite treats NULLs as different in a unique index, so compare them as an empty value.
                fields = [model._meta.get_field(name) for name in constraint.fields]
                columns = ', '.join(f'''ifnull("{f.column}", '')''' if f.null else f'"{f.column}"' for f in fields)
                out.append(f'CREATE UNIQUE INDEX "{PREFIX}{constraint.name}" ON "{model._meta.db_table}" ({columns})')
    table = apps.get_model('academics', 'group')._meta.db_table
    wrong = ("json_type(NEW.\"planned_weekdays\") IS NOT 'array' OR json_array_length(NEW.\"planned_weekdays\") > 7 OR EXISTS "
             "(SELECT 1 FROM json_each(NEW.\"planned_weekdays\") d WHERE d.type <> 'integer' OR d.value NOT BETWEEN 0 AND 6)")
    for event in ('INSERT', 'UPDATE'):
        out.append(_trigger(f'weekdays_{event.lower()}', event, table, 'group_valid_planned_weekdays', wrong))
    return out


def drop(connection):
    with connection.cursor() as cursor:
        cursor.execute(f"SELECT name FROM sqlite_master WHERE type = 'trigger' AND name GLOB '{PREFIX}*'")
        for (name,) in cursor.fetchall():
            cursor.execute(f'DROP TRIGGER "{name}"')
        cursor.execute(f"SELECT name FROM sqlite_master WHERE type = 'index' AND name GLOB '{PREFIX}*'")
        for (name,) in cursor.fetchall():
            cursor.execute(f'DROP INDEX "{name}"')


def install(connection):
    from django.db import transaction
    with transaction.atomic(using=connection.alias):
        drop(connection)
        with connection.cursor() as cursor:
            for sql in statements():
                cursor.execute(sql)


def install_after_migrate(sender, using, plan=(), **kwargs):
    from django.db import connections
    connection = connections[using]
    tables = set(connection.introspection.table_names())
    needed = {apps.get_model(app, name)._meta.db_table for app, names in APPEND_ONLY.items() for name in names}
    if needed <= tables:
        install(connection)
