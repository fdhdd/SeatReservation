from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='StudyRoom',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(help_text='自习室编码，如 A-101', max_length=64, unique=True)),
                ('name', models.CharField(help_text='自习室名称', max_length=128)),
                ('building', models.CharField(blank=True, default='', help_text='所属楼宇', max_length=128)),
                ('department', models.CharField(blank=True, default='', help_text='所属院系', max_length=128)),
                ('capacity', models.PositiveIntegerField(default=0, help_text='容量（座位数）')),
                ('open_time', models.TimeField(help_text='开放时间')),
                ('close_time', models.TimeField(help_text='关闭时间')),
                ('is_overnight', models.BooleanField(default=False, help_text='是否通宵开放')),
                ('is_active', models.BooleanField(default=True, help_text='是否启用')),
                ('description', models.TextField(blank=True, default='', help_text='备注描述')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': '自习室',
                'verbose_name_plural': '自习室',
                'db_table': 'resources_study_room',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='Seat',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('seat_no', models.CharField(help_text='座位编号，如 A101-01', max_length=64)),
                ('has_power', models.BooleanField(default=False, help_text='是否带电源插座')),
                ('is_window', models.BooleanField(default=False, help_text='是否靠窗')),
                ('is_active', models.BooleanField(default=True, help_text='是否启用')),
                ('remark', models.CharField(blank=True, default='', help_text='备注', max_length=255)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('room', models.ForeignKey(db_column='room_id', on_delete=models.deletion.CASCADE, related_name='seats', to='resources.studyroom')),
            ],
            options={
                'verbose_name': '座位',
                'verbose_name_plural': '座位',
                'db_table': 'resources_seat',
                'ordering': ['-created_at'],
                'unique_together': {('room', 'seat_no')},
            },
        ),
        migrations.AddIndex(
            model_name='studyroom',
            index=models.Index(fields=['code'], name='resources_s_code_38be17_idx'),
        ),
        migrations.AddIndex(
            model_name='studyroom',
            index=models.Index(fields=['name'], name='resources_s_name_880278_idx'),
        ),
        migrations.AddIndex(
            model_name='seat',
            index=models.Index(fields=['seat_no'], name='resources_s_seat_no_d97fc8_idx'),
        ),
        migrations.AddIndex(
            model_name='seat',
            index=models.Index(fields=['is_active'], name='resources_s_is_acti_cf1db8_idx'),
        ),
    ]