from django.contrib.auth import get_user_model
from django.db import models
from django.db.models import F, Q

from apps.resources.models import Seat


User = get_user_model()


class Reservation(models.Model):
    class Status(models.TextChoices):
        CONFIRMED = 'confirmed', '已预约'
        CANCELLED = 'cancelled', '已取消'
        COMPLETED = 'completed', '已完成'

    class CancelReason(models.TextChoices):
        USER_CANCELLED = 'user_cancelled', '用户取消'
        CHECKIN_TIMEOUT = 'checkin_timeout', '签到超时自动取消'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reservations')
    seat = models.ForeignKey(Seat, on_delete=models.CASCADE, related_name='reservations')
    reservation_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.CONFIRMED)
    checked_in_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancel_reason = models.CharField(max_length=32, choices=CancelReason.choices, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'reservations_reservation'
        ordering = ['reservation_date', 'start_time', '-created_at']
        indexes = [
            models.Index(fields=['reservation_date'], name='reservation_date_idx'),
            models.Index(fields=['user', 'reservation_date'], name='reservation_user_date_idx'),
            models.Index(fields=['seat', 'reservation_date', 'start_time', 'end_time'], name='reservation_seat_time_idx'),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(end_time__gt=F('start_time')),
                name='reservation_end_time_gt_start_time',
            ),
        ]

    def __str__(self):
        return f'{self.user} - {self.seat} - {self.reservation_date} {self.start_time}-{self.end_time}'
