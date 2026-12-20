"""Summarize SQL and EXPLAIN for the dedicated synthetic benchmark database.

Run with manage.py shell -c on the isolated bench profile.
"""

import json
from collections import Counter

from django.conf import settings
from django.db import connection
from django.test import Client, override_settings
from django.test.utils import CaptureQueriesContext

from accounts.models import User
from academics.lessons import tashkent_today
from billing.models import Allocation, Invoice
from gamification.models import CoinEntry


def summarize_plan(queryset):
    data = json.loads(queryset.explain(format='json', analyze=True, buffers=True))[0]
    plan = data['Plan']
    pending = [plan]
    nodes = Counter()
    indexes = set()
    while pending:
        node = pending.pop()
        nodes[node['Node Type']] += 1
        if index := node.get('Index Name'):
            indexes.add(index)
        pending.extend(node.get('Plans', []))
    return {'time_ms': data['Execution Time'], 'rows': plan['Actual Rows'],
            'nodes': dict(nodes), 'indexes': sorted(indexes)}


def profile():
    if settings.RUNTIME_ENVIRONMENT != 'bench' or '_bench_' not in settings.DATABASES['default']['NAME']:
        raise RuntimeError('Synthetic benchmark database required')
    month = tashkent_today().replace(day=1)
    award = CoinEntry.objects.order_by('pk').first()
    actor = User.objects.get(username='bench-admin', role=User.Role.ADMIN)
    with override_settings(ALLOWED_HOSTS=['testserver']):
        client = Client()
        client.force_login(actor)
        session = client.session
        session['account_version'] = actor.session_version
        session.save()
        totals = {}
        for route in ('/center/students/', '/billing/', '/reports/'):
            with CaptureQueriesContext(connection) as queries:
                response = client.get(route, secure=True)
            if response.status_code != 200:
                raise RuntimeError('Synthetic route query capture failed')
            totals[route] = len(queries)
    plans = {
        'current_invoice': Invoice.objects.filter(billing_month=month),
        'allocation_by_invoice': Allocation.objects.filter(invoice=Allocation.objects.order_by('pk').first().invoice_id),
        'coin_wallet_entries': CoinEntry.objects.filter(wallet_id=award.wallet_id),
    }
    print(json.dumps({'route_queries': totals, 'plans': {label: summarize_plan(query) for label, query in plans.items()}}))


profile()
