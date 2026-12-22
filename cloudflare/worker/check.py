"""Local check only, never deployed: runs the real app code inside workerd and reports as JSON."""
import json
import time
import traceback

from index import Default as SiteDefault
from index import SarhadObject as SiteObject
from workers import Response


class SarhadObject(SiteObject):
    async def fetch(self, request):
        if '/__check__' not in request.url:
            return await super().fetch(request)
        async with self.lock:
            report, begin = {}, time.time()
            try:
                self.start()
                report['start_seconds'] = round(time.time() - begin, 2)
                for name in [n for n in dir(self) if n.startswith('check_')]:
                    begin = time.time()
                    try:
                        report[name] = getattr(self, name)()
                    except Exception as exc:
                        report[name] = 'FAIL ' + ''.join(traceback.format_exception(exc))[-1500:]
                    report[name + '_seconds'] = round(time.time() - begin, 2)
            except Exception as exc:
                report['start'] = 'FAIL ' + ''.join(traceback.format_exception(exc))[-2500:]
            return Response(json.dumps(report, indent=1, default=str))

    def check_a_password(self):
        from accounts.models import User
        if not User.objects.filter(username='local-admin').exists():
            user = User(username='local-admin', role='ADMIN', must_change_password=False, first_name='Doniyor')
            user.set_password('Local-check-2026')
            user.save()
        return User.objects.get(username='local-admin').check_password('Local-check-2026')

    def check_b_nested_rollback(self):
        from academics.models import Course
        from django.db import transaction
        Course.objects.filter(name__startswith='zz').delete()
        with transaction.atomic():
            Course.objects.create(name='zz outer')
            try:
                with transaction.atomic():
                    Course.objects.create(name='zz inner')
                    raise ValueError
            except ValueError:
                pass
        try:
            with transaction.atomic():
                Course.objects.create(name='zz lost')
                raise ValueError
        except ValueError:
            pass
        names = list(Course.objects.filter(name__startswith='zz').values_list('name', flat=True))
        assert names == ['zz outer'], names
        return Course.objects.filter(name='zz outer').update(is_active=False)

    def check_c_history_guard(self):
        from accounts.models import User
        from django.db import IntegrityError, connection, transaction
        from gamification.models import CoinCategory
        out = []
        with connection.cursor() as cursor:
            cursor.execute("SELECT count(*) FROM sqlite_master WHERE type='trigger'")
            out.append(cursor.fetchone()[0])
        CoinCategory.objects.get_or_create(name='zz')
        try:
            with transaction.atomic():
                CoinCategory.objects.create(name='zz')
            out.append('duplicate allowed')
        except IntegrityError:
            out.append('duplicate refused')
        out.append(User.objects.filter(pk__in=list(range(150))).count())
        return out


class Default(SiteDefault):
    pass
