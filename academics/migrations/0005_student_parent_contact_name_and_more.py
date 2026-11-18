import academics.contacts
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('academics', '0004_lessonsession_billing_superseded')]
    operations = [
        migrations.AddField(
            model_name='student', name='parent_contact_name',
            field=models.CharField(default='', max_length=180, validators=[academics.contacts.validate_contact_name],
                                   verbose_name='Kontakt egasining ism-familiyasi'),
        ),
        migrations.AlterField(
            model_name='student', name='parent_contact',
            field=models.CharField(max_length=120, validators=[academics.contacts.validate_contact_phone],
                                   verbose_name='Ota yoki onaning telefon raqami'),
        ),
    ]
