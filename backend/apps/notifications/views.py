from datetime import datetime, timedelta

from django.conf import settings
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from apps.rbac.permissions import check_permission
from apps.reservations.models import Reservation
from apps.reservations.views import expire_overdue_reservations

from .models import Notification
from .serializers import NotificationSerializer


def api_response(data=None, message='ok', code=0, status_code=200):
    return Response({'code': code, 'message': message, 'data': data}, status=status_code)


def _reservation_start_datetime(reservation):
    return timezone.make_aware(datetime.combine(reservation.reservation_date, reservation.start_time))


def generate_pending_notifications(user, now=None):
    now = now or timezone.now()
    reservations = Reservation.objects.select_related('seat', 'seat__room').filter(
        user=user,
        status=Reservation.Status.CONFIRMED,
        checked_in_at__isnull=True,
    )

    for reservation in reservations:
        start_dt = _reservation_start_datetime(reservation)
        first_reminder_at = start_dt - timedelta(minutes=settings.RESERVATION_CHECKIN_EARLY_MINUTES)
        second_reminder_at = start_dt + timedelta(minutes=settings.RESERVATION_SECOND_REMINDER_MINUTES)

        if now >= first_reminder_at:
            Notification.objects.get_or_create(
                user=user,
                reservation=reservation,
                notification_type=Notification.NotificationType.FIRST_CHECKIN_REMINDER,
                defaults={
                    'title': '预约即将开始',
                    'content': (
                        f'您的预约将在 {settings.RESERVATION_CHECKIN_EARLY_MINUTES} 分钟内开始，'
                        f'请尽快前往 {reservation.seat.room.name} 的 {reservation.seat.seat_no} 并签到。'
                    ),
                },
            )

        if now >= second_reminder_at:
            Notification.objects.get_or_create(
                user=user,
                reservation=reservation,
                notification_type=Notification.NotificationType.SECOND_CHECKIN_REMINDER,
                defaults={
                    'title': '请尽快签到',
                    'content': (
                        f'您的预约已开始 {settings.RESERVATION_SECOND_REMINDER_MINUTES} 分钟，'
                        f'若已到达座位请尽快签到。当前座位：'
                        f'{reservation.seat.room.name} {reservation.seat.seat_no}。'
                    ),
                },
            )


class NotificationViewSet(GenericViewSet):
    queryset = Notification.objects.select_related('reservation', 'reservation__seat', 'reservation__seat__room', 'user').all()
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=['通知中心'], summary='收件箱')
    @check_permission('reservation.view')
    def list(self, request, *args, **kwargs):
        expire_overdue_reservations()
        generate_pending_notifications(request.user)
        queryset = self.get_queryset().filter(user=request.user).order_by('-created_at')

        unread_only = request.query_params.get('unread_only')
        if unread_only in {'true', '1'}:
            queryset = queryset.filter(is_read=False)

        return api_response(data=NotificationSerializer(queryset, many=True).data, message='获取收件箱成功')

    @extend_schema(tags=['通知中心'], summary='标记已读')
    @action(detail=True, methods=['post'], url_path='read')
    @check_permission('reservation.view')
    def read(self, request, pk=None):
        notification = self.get_queryset().filter(id=pk, user=request.user).first()
        if not notification:
            return api_response(code=1, message='通知不存在', status_code=status.HTTP_404_NOT_FOUND)
        if not notification.is_read:
            notification.is_read = True
            notification.save(update_fields=['is_read'])
        return api_response(data=NotificationSerializer(notification).data, message='标记已读成功')
