from django.contrib.auth import get_user_model
from django.db import models


User = get_user_model()


class CheckInRecord(models.Model):
    reservation = models.ForeignKey('reservations.Reservation', on_delete=models.CASCADE, related_name='checkin_records')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='checkin_records')
    checked_in_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'checkin_record'
        ordering = ['-checked_in_at']

    def __str__(self):
        return f'{self.user} checked in at {self.checked_in_at}'
