"""Audit a reversal of an unused student-only import batch."""

import json
from uuid import UUID

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.models import User
from academics.models import AuditEvent, Enrollment, Student
from academics.services import _actor, archive_record
from billing.models import Payment
from gamification.models import CoinWallet

from .import_students import lock_batch


@transaction.atomic
def reverse_batch(*, actor, batch, reason, apply):
    actor = _actor(actor)
    lock_batch(batch)
    marker = AuditEvent.objects.filter(action='student.import.batch', entity_id=batch).first()
    if marker is None:
        raise CommandError('Import batch topilmadi.')
    previous = AuditEvent.objects.filter(action='student.import.reversed', entity_id=batch).first()
    if previous:
        return {'batch_id': str(batch), 'already_reversed': True, 'archived': previous.changes['archived']}
    lineage = AuditEvent.objects.filter(action='student.import.created', changes__batch_id=str(batch))
    versions = {event.entity_id: event.changes['created_version'] for event in lineage}
    students = list(Student.objects.select_for_update().filter(pk__in=versions).order_by('pk'))
    if len(students) != len(versions) or len(students) != marker.changes['new']:
        raise CommandError('Batch lineage soni mos emas.')
    if (any(student.version != versions[student.pk] for student in students)
            or Enrollment.objects.filter(student_id__in=versions).exists()
            or Payment.objects.filter(student_id__in=versions).exists()
            or CoinWallet.objects.filter(student_id__in=versions).exists()):
        raise CommandError('Batchdagi yozuv ishlatilgan. Qo‘lda auditli tuzatish rejasini tasdiqlang.')
    pending = [student for student in students if student.status != Student.Status.ARCHIVED]
    if apply:
        for student in pending:
            archive_record(actor=actor, model=Student, pk=student.pk, expected_version=student.version, reason=reason)
        AuditEvent.objects.create(actor=actor, action='student.import.reversed', entity='student-import',
            entity_id=batch, changes={'archived': len(pending)}, reason=reason)
    return {'mode': 'apply' if apply else 'preview', 'batch_id': str(batch), 'archived': len(pending)}


class Command(BaseCommand):
    help = 'Confirm or preview an append-only reversal of unused student import records.'

    def add_arguments(self, parser):
        parser.add_argument('--batch', type=UUID, required=True)
        parser.add_argument('--actor', required=True)
        parser.add_argument('--reason', required=True)
        parser.add_argument('--apply', action='store_true')

    def handle(self, *args, **options):
        actor = User.objects.filter(username=options['actor'], is_active=True,
                                    role__in=[User.Role.ADMIN, User.Role.SUPERADMIN]).first()
        reason = options['reason'].strip()
        if actor is None or not reason or len(reason) > 300:
            raise CommandError('Faol boshqaruv xodimi va sabab kerak.')
        result = reverse_batch(actor=actor, batch=options['batch'], reason=reason, apply=options['apply'])
        self.stdout.write(json.dumps(result))
