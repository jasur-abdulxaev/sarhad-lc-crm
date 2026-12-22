"""Move data from PostgreSQL: `manage.py export_data FILE`, then load() here."""
import json

from django.apps import apps
from django.core import serializers
from django.db import transaction

from accounts.models import User

SKIP = {'accounts.loginthrottle'}  # short-lived login counters


def load(records):
    """Load an export_data file into an empty database, all or nothing. Returns rows per table."""
    if User.objects.exists():
        raise ValueError('Baza bo‘sh emas: ko‘chirish faqat yangi bazaga qilinadi.')
    wanted = [dict(record, fields=dict(record['fields'])) for record in records if record['model'] not in SKIP]
    for record in wanted:
        if record['model'] == 'academics.group':
            days = record['fields']['planned_weekdays']  # PostgreSQL arrays are exported as text
            record['fields']['planned_weekdays'] = [int(day) for day in (json.loads(days) if isinstance(days, str) else days)]
    counts = {}
    with transaction.atomic():
        for item in serializers.deserialize('python', wanted):
            item.save(force_insert=True)
            label = item.object._meta.label_lower
            counts[label] = counts.get(label, 0) + 1
        for label, count in counts.items():
            if apps.get_model(label)._default_manager.count() != count:
                raise ValueError(f'{label}: yozuvlar soni mos emas.')
    return counts
