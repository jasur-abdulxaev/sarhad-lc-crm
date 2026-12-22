"""The few model and lock pieces that differ between PostgreSQL and SQLite (Durable Object).

PostgreSQL keeps its exact definitions, so its migrations do not change. On SQLite the same
rules are enforced by the triggers in cloudflare/guards.py.
"""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import connection, models
from django.db.models import F, Q

POSTGRES = settings.DATABASES['default']['ENGINE'].endswith('postgresql')


def advisory_lock(key):
    """Serialize writers. One Durable Object runs one request at a time, so SQLite needs no lock."""
    if POSTGRES:
        with connection.cursor() as cursor:
            cursor.execute('SELECT pg_advisory_xact_lock(%s)', [key])


def repeatable_read(*, read_only=False, snapshot=None):
    """Start a stable read. SQLite transactions are already serializable."""
    if POSTGRES:
        with connection.cursor() as cursor:
            cursor.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ' + (', READ ONLY' if read_only else ''))
            if snapshot:
                cursor.execute(f"SET TRANSACTION SNAPSHOT '{snapshot}'")


def numbered(rows, field, prefix):
    """Rows whose field is the prefix followed only by digits."""
    if POSTGRES:
        return rows.filter(**{field + '__regex': f'^{prefix}[0-9]+$'})
    from django.db.models import BooleanField, Func, Value
    glob = {'function': 'glob', 'output_field': BooleanField()}  # glob(pattern, text)
    return rows.filter(Func(Value(prefix + '[0-9]*'), F(field), **glob)).exclude(
        Func(Value(prefix + '*[^0-9]*'), F(field), **glob))


if POSTGRES:
    from django.contrib.postgres.constraints import ExclusionConstraint
    from django.contrib.postgres.fields import ArrayField, DateRangeField, RangeOperators
    from django.core.validators import MaxValueValidator
    from django.db.models import Func, Value

    def no_overlap(name, same, start, end, condition=None):
        span = Func(F(start), F(end), Value('[]'), function='DATERANGE', output_field=DateRangeField())
        return ExclusionConstraint(name=name, condition=condition, expressions=[
            *((field, RangeOperators.EQUAL) for field in same), (span, RangeOperators.OVERLAPS)])

    def weekdays_field():
        return ArrayField(models.PositiveSmallIntegerField(validators=[MaxValueValidator(6)]),
                          size=7, default=list, blank=True)

    def weekdays_constraints(name):
        return [models.CheckConstraint(condition=Q(planned_weekdays__contained_by=list(range(7))), name=name)]
else:
    class NoOverlap(models.BaseConstraint):
        """Same rule as the PostgreSQL exclusion constraint; the database side is a trigger."""

        def __init__(self, *, name, same, start, end, condition=None):
            super().__init__(name=name)
            self.same, self.start, self.end, self.condition = tuple(same), start, end, condition

        def constraint_sql(self, model, schema_editor):
            return None

        create_sql = remove_sql = constraint_sql

        def validate(self, model, instance, exclude=None, using='default'):
            if exclude and {*self.same, self.start, self.end} & set(exclude):
                return
            start, end = getattr(instance, self.start), getattr(instance, self.end)
            if start is None:
                return
            if self.condition and not self.condition.check(
                    {f.name: getattr(instance, f.attname) for f in model._meta.concrete_fields}, using):
                return
            rows = model._default_manager.using(using).exclude(pk=instance.pk).filter(
                **{field: getattr(instance, model._meta.get_field(field).attname) for field in self.same}).filter(
                Q(**{self.end + '__isnull': True}) | Q(**{self.end + '__gte': start}))
            if end is not None:
                rows = rows.filter(**{self.start + '__lte': end})
            if self.condition:
                rows = rows.filter(self.condition)
            if rows.exists():
                raise ValidationError(self.get_violation_error_message(), code=self.violation_error_code)

        def deconstruct(self):
            path, args, kwargs = super().deconstruct()
            kwargs.update(same=self.same, start=self.start, end=self.end)
            if self.condition:
                kwargs['condition'] = self.condition
            return path, args, kwargs

        def __eq__(self, other):
            return isinstance(other, NoOverlap) and self.deconstruct() == other.deconstruct()

        __hash__ = models.BaseConstraint.__hash__

    def no_overlap(name, same, start, end, condition=None):
        return NoOverlap(name=name, same=same, start=start, end=end, condition=condition)

    def validate_weekdays(value):
        if not isinstance(value, list) or len(value) > 7 or any(type(day) is not int or day not in range(7) for day in value):
            raise ValidationError('Hafta kunlari noto‘g‘ri.')

    def weekdays_field():
        return models.JSONField(default=list, blank=True, validators=[validate_weekdays])

    def weekdays_constraints(name):
        return []
