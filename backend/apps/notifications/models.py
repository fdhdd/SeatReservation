from django.contrib.auth import get_user_model
from django.db import models


User = get_user_model()


class Notification(models.Model):
    class NotificationType(models.TextChoices):
        FIRST_CHECKIN_REMINDER = 'first_checkin_reminder', '签到提醒'
        SECOND_CHECKIN_REMINDER = 'second_checkin_reminder', '签到二次提醒'
        RESERVATION_TIMEOUT = 'reservation_timeout', '预约超时提醒'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    reservation = models.ForeignKey('reservations.Reservation', on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=64, choices=NotificationType.choices)
    title = models.CharField(max_length=100)
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications_notification'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user} - {self.title}'
