from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('reservations', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='reservation',
            name='cancel_reason',
            field=models.CharField(blank=True, choices=[('user_cancelled', '用户取消'), ('checkin_timeout', '签到超时自动取消')], default='', max_length=32),
        ),
        migrations.AddField(
            model_name='reservation',
            name='checked_in_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
