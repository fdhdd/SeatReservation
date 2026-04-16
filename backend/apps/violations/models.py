from django.contrib.auth import get_user_model
from django.db import models


User = get_user_model()


class ViolationRecord(models.Model):
    class ViolationType(models.TextChoices):
        CHECKIN_TIMEOUT = 'checkin_timeout', '签到超时'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='violation_records')
    reservation = models.ForeignKey('reservations.Reservation', on_delete=models.CASCADE, related_name='violation_records')
    violation_type = models.CharField(max_length=64, choices=ViolationType.choices)
    description = models.CharField(max_length=255, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'violations_record'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user} - {self.violation_type}'
