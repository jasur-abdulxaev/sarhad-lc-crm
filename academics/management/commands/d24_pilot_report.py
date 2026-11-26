"""Report aggregate D24 pilot evidence from an isolated PostgreSQL database."""

import json
from collections import defaultdict
from datetime import date, datetime, timedelta
from uuid import UUID
from zoneinfo import ZoneInfo

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.db.models import Count, F, Q, Sum
from django.utils import timezone

from academics.models import AuditEvent, Enrollment, Group, LessonSession, SessionRoster
from gamification.models import CoinWallet


TASHKENT = ZoneInfo('Asia/Tashkent')
MARKED = set(SessionRoster.Mark.values) - {SessionRoster.Mark.UNMARKED}


def attendance(group, day, now):
    lessons = LessonSession.objects.filter(group=group, local_date=day).exclude(status='cancelled')
    if day == now.date():
        lessons = lessons.filter(ends_at__lte=now.time())
    lessons = lessons.order_by()
    rosters = defaultdict(dict)
    for session, student, mark in SessionRoster.objects.filter(session__in=lessons).values_list(
        'session_id', 'student_id', 'mark',
    ):
        rosters[session][str(student)] = mark

    start = datetime.combine(day, datetime.min.time(), tzinfo=TASHKENT)
    same_day = defaultdict(dict)
    for session, changes in AuditEvent.objects.filter(
        action='attendance.saved', entity='lessonsession', entity_id__in=lessons.values('pk'),
        created_at__gte=start, created_at__lt=start + timedelta(days=1),
    ).order_by('created_at', 'pk').values_list('entity_id', 'changes'):
        same_day[session].update(changes.get('after', {}))

    coverage = {'ended_lessons': 0, 'empty_rosters': 0, 'roster_rows': 0, 'marked_now': 0,
                'marked_by_day_end': 0, 'complete_now': 0, 'complete_by_day_end': 0}
    for lesson in lessons.values_list('pk', flat=True):
        marks = rosters[lesson]
        today_marks = same_day[lesson]
        total = len(marks)
        current = sum(mark in MARKED for mark in marks.values())
        on_day = sum(today_marks.get(student) in MARKED for student in marks)
        coverage['ended_lessons'] += 1
        coverage['empty_rosters'] += total == 0
        coverage['roster_rows'] += total
        coverage['marked_now'] += current
        coverage['marked_by_day_end'] += on_day
        coverage['complete_now'] += total > 0 and current == total
        coverage['complete_by_day_end'] += total > 0 and on_day == total
    return coverage


def wallet_counts(group, day):
    enrolled = Enrollment.objects.filter(group=group, join_date__lte=day).filter(
        Q(leave_date__isnull=True) | Q(leave_date__gte=day),
    ).order_by().values('student_id')
    wallets = CoinWallet.objects.filter(student_id__in=enrolled).order_by().annotate(
        ledger=Sum('entries__amount', default=0),
    )
    return wallets.aggregate(wallets_checked=Count('pk'), wallet_mismatches=Count(
        'pk', filter=~Q(balance=F('ledger')),
    ))


class Command(BaseCommand):
    help = 'Read-only attendance coverage and wallet counts for one isolated D24 pilot group and date.'
    requires_system_checks = []

    def add_arguments(self, parser):
        parser.add_argument('--group', required=True, type=UUID)
        parser.add_argument('--date', required=True, type=date.fromisoformat)

    def handle(self, *args, **options):
        if settings.RUNTIME_ENVIRONMENT not in ('training', 'bench') or connection.vendor != 'postgresql':
            raise CommandError('An isolated training or benchmark PostgreSQL database is required.')
        now = timezone.localtime(timezone.now(), TASHKENT)
        day = options['date']
        if day > now.date():
            raise CommandError('The report date must be today or earlier in Asia/Tashkent.')
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
            group = Group.objects.filter(pk=options['group']).first()
            if group is None:
                raise CommandError('The selected group is missing.')
            report = {'date': day.isoformat(), 'attendance': attendance(group, day, now), 'coin': wallet_counts(group, day)}
        self.stdout.write(json.dumps(report, sort_keys=True))
