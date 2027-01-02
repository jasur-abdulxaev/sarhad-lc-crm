"""Data only: the gifts get their product's own photo (D99)."""
from django.db import migrations

from gamification.gifts import renew_photos


class Migration(migrations.Migration):

    dependencies = [('portal', '0015_mend_questions')]

    operations = [migrations.RunPython(lambda apps, _: renew_photos(apps.get_model('portal', 'RewardPhoto')), migrations.RunPython.noop, elidable=True)]
