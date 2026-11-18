from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = 'Sarhad role modelida bootstrap_owner ishlatiladi.'

    def handle(self, *args, **options):
        raise CommandError('Sarhad superadmini uchun bootstrap_owner buyrug‘idan foydalaning.')
