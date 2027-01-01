"""Nightly copy of every record to D1, separate from the Durable Object's own 30-day history.

D1 is a second, readable place for the data. Nothing on the site reads from it.
"""
import json
from datetime import date, datetime, time, timedelta

from django.apps import apps
from django.core import serializers
from django.db import transaction

from .compat import repeatable_read

APPS = ('accounts', 'academics', 'billing', 'gamification', 'portal', 'reporting')
PART_BYTES = 1_000_000  # a D1 row holds at most 2 MB
KEEP_DAYS = 30


def exact(value):
    # Django's own JSON export cuts microseconds, which would change history timestamps.
    return value.isoformat() if isinstance(value, (datetime, date, time)) else str(value)


def export_rows():
    """Every record at one moment, one JSON text each."""
    with transaction.atomic():
        repeatable_read(read_only=True)
        for app in APPS:
            for model in apps.get_app_config(app).get_models():
                for row in serializers.serialize('python', model._base_manager.order_by('pk')):
                    yield json.dumps(row, ensure_ascii=False, default=exact)


def parts(rows, limit=PART_BYTES):
    """Join rows into JSON arrays no larger than the limit, unless one row alone is larger."""
    batch, size = [], 0
    for row in rows:
        length = len(row.encode()) + 1
        if batch and size + length > limit:
            yield '[' + ','.join(batch) + ']'
            batch, size = [], 0
        batch.append(row)
        size += length
    if batch:
        yield '[' + ','.join(batch) + ']'


async def save(database, day, texts):
    """Write one day's copy; it counts only once its 'complete' row exists."""
    await database.prepare('CREATE TABLE IF NOT EXISTS backup (day TEXT, part INTEGER, body TEXT, PRIMARY KEY (day, part))').run()
    await database.prepare('CREATE TABLE IF NOT EXISTS complete (day TEXT PRIMARY KEY, parts INTEGER)').run()
    await database.prepare('DELETE FROM complete WHERE day = ?').bind(day.isoformat()).run()
    await database.prepare('DELETE FROM backup WHERE day = ?').bind(day.isoformat()).run()
    for number, text in enumerate(texts):
        await database.prepare('INSERT INTO backup VALUES (?, ?, ?)').bind(day.isoformat(), number, text).run()
    await database.prepare('INSERT INTO complete VALUES (?, ?)').bind(day.isoformat(), len(texts)).run()
    oldest = (day - timedelta(days=KEEP_DAYS)).isoformat()
    for table in ('complete', 'backup'):
        await database.prepare(f'DELETE FROM {table} WHERE day < ?').bind(oldest).run()


async def is_done(database, day):
    return bool(await database.prepare('SELECT parts FROM complete WHERE day = ?').bind(day.isoformat()).first())


async def read(database, day):
    """The records of one complete day, ready for transfer.load()."""
    done = await database.prepare('SELECT parts FROM complete WHERE day = ?').bind(day.isoformat()).first()
    if not done:
        raise ValueError('Bu kun uchun to‘liq zaxira yo‘q.')
    records = []
    for number in range(done.parts):
        row = await database.prepare('SELECT body FROM backup WHERE day = ? AND part = ?').bind(day.isoformat(), number).first()
        records += json.loads(row.body)
    return records
