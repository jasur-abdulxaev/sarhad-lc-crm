"""Data only: the mended questions of the ready bank (D96)."""
from django.db import migrations

from portal.bank_fixes import mend


class Migration(migrations.Migration):

    dependencies = [('portal', '0014_staff_chat')]

    operations = [migrations.RunPython(lambda apps, _: mend(apps.get_model('portal', 'Question')), migrations.RunPython.noop, elidable=True)]
