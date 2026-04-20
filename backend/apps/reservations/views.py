from datetime import datetime, timedelta

from django.conf import settings
from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import GenericViewSet

from apps.checkin.models import CheckInRecord
from apps.notifications.models import Notification
from apps.rbac.permissions import check_permission
from apps.resources.models import Seat
from apps.resources.serializers import SeatSerializer
from apps.violations.models import ViolationRecord

from .models import Reservation
from .serializers import (
    AdminReservationQuerySerializer,
    AvailableSeatQuerySerializer,
    ReservationCreateSerializer,
    ReservationSerializer,
)


def api_response(data=None, message='ok', code=0, status_code=200):
    return Response({'code': code, 'message': message, 'data': data}, status=status_code)


def _get_conflicting_reservations(seat_id, reservation_date, start_time, end_time):
    return Reservation.objects.filter(
        seat_id=seat_id,
        reservation_date=reservation_date,
        status=Reservation.Status.CONFIRMED,
        start_time__lt=end_time,
        end_time__gt=start_time,
    )


def _reservation_start_datetime(reservation):
    return timezone.make_aware(datetime.combine(reservation.reservation_date, reservation.start_time))


def expire_overdue_reservations(now=None):
    now = now or timezone.now()
    overdue_reservations = Reservation.objects.select_related('user', 'seat').filter(
        status=Reservation.Status.CONFIRMED,
        checked_in_at__isnull=True,
    )

    for reservation in overdue_reservations:
        deadline = _reservation_start_datetime(reservation) + timedelta(
            minutes=settings.RESERVATION_CHECKIN_GRACE_MINUTES
        )
        if now <= deadline:
            continue

        reservation.status = Reservation.Status.CANCELLED
        reservation.cancel_reason = Reservation.CancelReason.CHECKIN_TIMEOUT
        reservation.cancelled_at = now
        reservation.save(update_fields=['status', 'cancel_reason', 'cancelled_at', 'updated_at'])

        ViolationRecord.objects.get_or_create(
            user=reservation.user,
            reservation=reservation,
            violation_type=ViolationRecord.ViolationType.CHECKIN_TIMEOUT,
            defaults={'description': '预约开始 15 分钟内未签到，系统自动取消预约并记录违约。'},
        )

        Notification.objects.get_or_create(
            user=reservation.user,
            reservation=reservation,
            notification_type=Notification.NotificationType.RESERVATION_TIMEOUT,
            defaults={
                'title': '预约已超时取消',
                'content': (
                    f'您在 {reservation.reservation_date} '
                    f'{reservation.start_time}-{reservation.end_time} 的预约因未在规定时间签到，'
                    f'已被系统自动取消。'
                ),
            },
        )


def _apply_admin_filters(queryset, params):
    validated = _validate_admin_filters(params)
    return _apply_validated_admin_filters(queryset, validated)


def _validate_admin_filters(params):
    serializer = AdminReservationQuerySerializer(data=params)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


def _apply_validated_admin_filters(queryset, validated):
    if 'room' in validated:
        queryset = queryset.filter(seat__room_id=validated['room'])
    if 'seat' in validated:
        queryset = queryset.filter(seat_id=validated['seat'])
    if 'status' in validated:
        queryset = queryset.filter(status=validated['status'])
    if 'checked_in' in validated:
        if validated['checked_in']:
            queryset = queryset.filter(checked_in_at__isnull=False)
        else:
            queryset = queryset.filter(checked_in_at__isnull=True)
    if 'date_from' in validated:
        queryset = queryset.filter(reservation_date__gte=validated['date_from'])
    if 'date_to' in validated:
        queryset = queryset.filter(reservation_date__lte=validated['date_to'])
    if 'user_keyword' in validated:
        queryset = queryset.filter(user__username__icontains=validated['user_keyword'])

    return queryset


def _build_turnover_overview(reservation_queryset, validated_filters):
    seat_queryset = Seat.objects.filter(is_active=True, room__is_active=True)
    if 'room' in validated_filters:
        seat_queryset = seat_queryset.filter(room_id=validated_filters['room'])
    if 'seat' in validated_filters:
        seat_queryset = seat_queryset.filter(id=validated_filters['seat'])

    total_active_seats = seat_queryset.count()
    occupied_seat_ids = reservation_queryset.exclude(status=Reservation.Status.CANCELLED).values_list(
        'seat_id',
        flat=True,
    )
    occupied_seats = seat_queryset.filter(id__in=occupied_seat_ids).distinct().count()
    idle_seats = max(total_active_seats - occupied_seats, 0)

    if total_active_seats == 0:
        occupancy_rate = 0.0
        idle_rate = 0.0
    else:
        occupancy_rate = round(occupied_seats / total_active_seats * 100, 2)
        idle_rate = round(idle_seats / total_active_seats * 100, 2)

    return {
        'total_active_seats': total_active_seats,
        'occupied_seats': occupied_seats,
        'idle_seats': idle_seats,
        'occupancy_rate': occupancy_rate,
        'idle_rate': idle_rate,
    }


class ReservationRulesAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=['预约管理'], summary='获取预约规则')
    @check_permission('reservation.view')
    def get(self, request):
        return api_response(
            data={
                'max_hours': settings.RESERVATION_MAX_HOURS,
                'checkin_early_minutes': settings.RESERVATION_CHECKIN_EARLY_MINUTES,
                'checkin_grace_minutes': settings.RESERVATION_CHECKIN_GRACE_MINUTES,
                'second_reminder_minutes': settings.RESERVATION_SECOND_REMINDER_MINUTES,
            },
            message='获取预约规则成功',
        )


class AvailableSeatAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=['预约管理'], summary='筛选可预约座位')
    @check_permission('reservation.view')
    def get(self, request):
        expire_overdue_reservations()
        serializer = AvailableSeatQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data

        queryset = Seat.objects.select_related('room').filter(
            is_active=True,
            room__is_active=True,
        )
        if 'room' in validated:
            queryset = queryset.filter(room_id=validated['room'])
        if 'has_power' in validated:
            queryset = queryset.filter(has_power=validated['has_power'])
        if 'is_window' in validated:
            queryset = queryset.filter(is_window=validated['is_window'])

        conflict_seat_ids = Reservation.objects.filter(
            reservation_date=validated['reservation_date'],
            status=Reservation.Status.CONFIRMED,
            start_time__lt=validated['end_time'],
            end_time__gt=validated['start_time'],
        ).values_list('seat_id', flat=True)

        available_seats = queryset.exclude(id__in=conflict_seat_ids).order_by('room_id', 'seat_no')
        return api_response(data=SeatSerializer(available_seats, many=True).data, message='获取可预约座位成功')


class ReservationViewSet(GenericViewSet):
    queryset = Reservation.objects.select_related('seat', 'seat__room', 'user').all()
    serializer_class = ReservationSerializer
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=['预约管理'], summary='管理员查看预约列表')
    @check_permission('reservation.manage')
    def list(self, request, *args, **kwargs):
        expire_overdue_reservations()
        validated_filters = _validate_admin_filters(request.query_params)
        queryset = _apply_validated_admin_filters(self.get_queryset(), validated_filters).order_by(
            '-reservation_date', '-start_time', '-created_at'
        )
        return api_response(data=ReservationSerializer(queryset, many=True).data, message='获取预约列表成功')

    @extend_schema(tags=['预约管理'], summary='创建预约', request=ReservationCreateSerializer)
    @check_permission('reservation.view')
    def create(self, request, *args, **kwargs):
        expire_overdue_reservations()
        serializer = ReservationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data

        with transaction.atomic():
            seat = Seat.objects.select_related('room').select_for_update().filter(id=validated['seat'].id).first()
            if not seat:
                return api_response(code=1, message='座位不存在', status_code=status.HTTP_404_NOT_FOUND)
            if not seat.is_active or not seat.room.is_active:
                return api_response(code=1, message='座位或自习室已停用，无法预约', status_code=status.HTTP_400_BAD_REQUEST)

            has_conflict = _get_conflicting_reservations(
                seat.id,
                validated['reservation_date'],
                validated['start_time'],
                validated['end_time'],
            ).exists()
            if has_conflict:
                return api_response(code=1, message='该时间段座位已被预约', status_code=status.HTTP_400_BAD_REQUEST)

            reservation = Reservation.objects.create(
                user=request.user,
                seat=seat,
                reservation_date=validated['reservation_date'],
                start_time=validated['start_time'],
                end_time=validated['end_time'],
                status=Reservation.Status.CONFIRMED,
            )

        return Response(ReservationSerializer(reservation).data, status=status.HTTP_201_CREATED)

    @extend_schema(tags=['预约管理'], summary='查看我的预约')
    @action(detail=False, methods=['get'], url_path='my')
    @check_permission('reservation.view')
    def my(self, request):
        expire_overdue_reservations()
        queryset = self.get_queryset().filter(user=request.user)

        status_param = request.query_params.get('status')
        reservation_date = request.query_params.get('reservation_date')
        if status_param:
            queryset = queryset.filter(status=status_param)
        if reservation_date:
            queryset = queryset.filter(reservation_date=reservation_date)

        queryset = queryset.order_by('reservation_date', 'start_time', '-created_at')
        return api_response(data=ReservationSerializer(queryset, many=True).data, message='获取我的预约成功')

    @extend_schema(tags=['预约管理'], summary='管理员查看预约统计')
    @action(detail=False, methods=['get'], url_path='stats')
    @check_permission('reservation.manage')
    def stats(self, request):
        expire_overdue_reservations()
        validated_filters = _validate_admin_filters(request.query_params)
        queryset = _apply_validated_admin_filters(self.get_queryset(), validated_filters)
        status_counts = {
            item['status']: item['count']
            for item in queryset.values('status').annotate(count=Count('id'))
        }
        turnover = _build_turnover_overview(queryset, validated_filters)
        room_usage = list(
            queryset.values('seat__room__code', 'seat__room__name')
            .annotate(
                total=Count('id'),
                checked_in=Count('id', filter=Q(checked_in_at__isnull=False)),
                confirmed=Count('id', filter=Q(status=Reservation.Status.CONFIRMED)),
            )
            .order_by('-total', 'seat__room__code')[:10]
        )

        return api_response(
            data={
                'total': queryset.count(),
                'checked_in': queryset.filter(checked_in_at__isnull=False).count(),
                'pending_checkin': queryset.filter(
                    status=Reservation.Status.CONFIRMED,
                    checked_in_at__isnull=True,
                ).count(),
                'cancelled': queryset.filter(status=Reservation.Status.CANCELLED).count(),
                'completed': queryset.filter(status=Reservation.Status.COMPLETED).count(),
                'status_counts': status_counts,
                'turnover': turnover,
                'room_usage': [
                    {
                        'room_code': item['seat__room__code'],
                        'room_name': item['seat__room__name'],
                        'total': item['total'],
                        'checked_in': item['checked_in'],
                        'confirmed': item['confirmed'],
                    }
                    for item in room_usage
                ],
            },
            message='获取预约统计成功',
        )

    @extend_schema(tags=['预约管理'], summary='预约签到')
    @action(detail=True, methods=['post'], url_path='check-in')
    @check_permission('reservation.view')
    def check_in(self, request, pk=None):
        expire_overdue_reservations()
        reservation = self.get_queryset().filter(id=pk, user=request.user).first()
        if not reservation:
            return api_response(code=1, message='预约不存在', status_code=status.HTTP_404_NOT_FOUND)
        if reservation.status != Reservation.Status.CONFIRMED:
            return api_response(code=1, message='当前预约不可签到', status_code=status.HTTP_400_BAD_REQUEST)
        if reservation.checked_in_at:
            return api_response(code=1, message='该预约已签到', status_code=status.HTTP_400_BAD_REQUEST)

        now = timezone.now()
        start_dt = _reservation_start_datetime(reservation)
        window_start = start_dt - timedelta(minutes=settings.RESERVATION_CHECKIN_EARLY_MINUTES)
        deadline = start_dt + timedelta(minutes=settings.RESERVATION_CHECKIN_GRACE_MINUTES)
        if now < window_start:
            return api_response(code=1, message='未到可签到时间，暂不能签到', status_code=status.HTTP_400_BAD_REQUEST)
        if now > deadline:
            return api_response(code=1, message='签到已超时，预约已自动取消', status_code=status.HTTP_400_BAD_REQUEST)

        reservation.checked_in_at = now
        reservation.save(update_fields=['checked_in_at', 'updated_at'])
        CheckInRecord.objects.create(reservation=reservation, user=request.user, checked_in_at=now)
        return api_response(data=ReservationSerializer(reservation).data, message='签到成功')

    @extend_schema(tags=['预约管理'], summary='取消预约')
    @action(detail=True, methods=['post'], url_path='cancel')
    @check_permission('reservation.view')
    def cancel(self, request, pk=None):
        expire_overdue_reservations()
        reservation = self.get_queryset().filter(id=pk, user=request.user).first()
        if not reservation:
            return api_response(code=1, message='预约不存在', status_code=status.HTTP_404_NOT_FOUND)
        if reservation.status != Reservation.Status.CONFIRMED:
            return api_response(code=1, message='当前预约不可取消', status_code=status.HTTP_400_BAD_REQUEST)

        reservation.status = Reservation.Status.CANCELLED
        reservation.cancelled_at = timezone.now()
        reservation.cancel_reason = Reservation.CancelReason.USER_CANCELLED
        reservation.save(update_fields=['status', 'cancelled_at', 'cancel_reason', 'updated_at'])
        return api_response(data=ReservationSerializer(reservation).data, message='取消预约成功')
