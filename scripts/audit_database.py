"""Read-only environment/date/schema/ledger audit; never prints personal records."""
import json
import os
from datetime import timedelta
from django.conf import settings
from django.db import connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.db.models import Count, Min, Max
from django.utils import timezone
from academics.lessons import tashkent_today
from academics.models import LessonSession, LessonSchedule, SessionRoster, Student
from billing.management.commands.verify_integrity import inspect

with transaction.atomic():
    with connection.cursor() as cursor:
        cursor.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
        cursor.execute("SELECT current_database(), version(), current_timestamp, current_setting('TimeZone')")
        database, version, database_time, db_timezone = cursor.fetchone()
        cursor.execute('SELECT rolsuper, rolcreatedb, rolcreaterole FROM pg_roles WHERE rolname = current_user')
        role = cursor.fetchone()
        cursor.execute("SELECT count(*) FROM pg_constraint WHERE connamespace='public'::regnamespace AND NOT convalidated")
        unvalidated = cursor.fetchone()[0]
        cursor.execute("SELECT tgname FROM pg_trigger WHERE NOT tgisinternal AND tgrelid IN (SELECT oid FROM pg_class WHERE relnamespace='public'::regnamespace) AND tgenabled='D'")
        disabled_triggers = [row[0] for row in cursor.fetchall()]
        cursor.execute("SELECT current_setting('fsync'), current_setting('full_page_writes'), current_setting('archive_mode')")
        durability = cursor.fetchone()
    executor = MigrationExecutor(connection)
    pending = [f'{migration.app_label}.{migration.name}' for migration, _ in executor.migration_plan(executor.loader.graph.leaf_nodes())]
    today = tashkent_today()
    dates = list(LessonSession.objects.filter(local_date__range=(today-timedelta(days=2), today+timedelta(days=2)))
        .order_by('local_date').values('local_date').annotate(total=Count('pk')))
    schedule_errors = 0
    for lesson in LessonSession.objects.filter(schedule__isnull=False).select_related('schedule'):
        rule = lesson.schedule
        if not (rule.start_date <= lesson.local_date <= rule.end_date and lesson.local_date.weekday() == rule.weekday):
            schedule_errors += 1
    invalid_marks = SessionRoster.objects.exclude(mark__in=SessionRoster.Mark.values).count()
    integrity = inspect()
    report = dict(database=database, mode=os.environ.get('SARHAD_ISOLATED_DB_KIND', 'local-source'),
        debug=settings.DEBUG, timezone=settings.TIME_ZONE, use_tz=settings.USE_TZ,
        app_now=timezone.localtime().isoformat(), server_today=today.isoformat(),
        database_now=database_time.isoformat(), database_timezone=db_timezone, postgres_version=version.split(' on ')[0],
        runtime_role=dict(superuser=role[0],createdb=role[1],createrole=role[2]),
        durability=dict(fsync=durability[0],full_page_writes=durability[1],archive_mode=durability[2]),
        pending_migrations=pending, unvalidated_constraints=unvalidated, disabled_custom_triggers=disabled_triggers,
        lesson_range=LessonSession.objects.aggregate(first=Min('local_date'),last=Max('local_date'),total=Count('pk')),
        days_near_today=dates, schedule_rows=LessonSchedule.objects.count(), schedule_date_mismatches=schedule_errors,
        invalid_attendance_marks=invalid_marks,
        incomplete_parent_contacts=Student.objects.filter(parent_contact='').count(),
        integrity=integrity['integrity'], tables={key:row['rows'] for key,row in integrity['tables'].items()})
print(json.dumps(report, default=str, sort_keys=True))
