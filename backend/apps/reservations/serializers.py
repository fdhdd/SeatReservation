from datetime import date, datetime, timedelta

from django.conf import settings
from django.utils import timezone
from rest_framework import serializers
from rest_framework.fields import empty

from .models import Reservation


class OptionalBooleanQueryField(serializers.BooleanField):
    default_empty_html = empty


class AvailableSeatQuerySerializer(serializers.Serializer):
    reservation_date = serializers.DateField()
    start_time = serializers.TimeField()
    end_time = serializers.TimeField()
    room = serializers.IntegerField(required=False)
    has_power = OptionalBooleanQueryField(required=False)
    is_window = OptionalBooleanQueryField(required=False)

    def validate(self, attrs):
        _validate_reservation_time_range(attrs['start_time'], attrs['end_time'])
        if attrs['reservation_date'] < date.today():
            raise serializers.ValidationError('不能查询过去日期的预约座位')
        return attrs


class ReservationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = ['seat', 'reservation_date', 'start_time', 'end_time']

    def validate(self, attrs):
        _validate_reservation_time_range(attrs['start_time'], attrs['end_time'])
        if attrs['reservation_date'] < date.today():
            raise serializers.ValidationError('不能预约过去日期')
        return attrs


class ReservationSerializer(serializers.ModelSerializer):
    user = serializers.IntegerField(source='user.id', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    seat_no = serializers.CharField(source='seat.seat_no', read_only=True)
    room = serializers.IntegerField(source='seat.room.id', read_only=True)
    room_code = serializers.CharField(source='seat.room.code', read_only=True)
    room_name = serializers.CharField(source='seat.room.name', read_only=True)
    has_power = serializers.BooleanField(source='seat.has_power', read_only=True)
    is_window = serializers.BooleanField(source='seat.is_window', read_only=True)
    cancel_reason_display = serializers.SerializerMethodField()
    checkin_window_start = serializers.SerializerMethodField()
    checkin_deadline = serializers.SerializerMethodField()
    can_check_in = serializers.SerializerMethodField()

    class Meta:
        model = Reservation
        fields = [
            'id',
            'user',
            'username',
            'seat',
            'seat_no',
            'room',
            'room_code',
            'room_name',
            'has_power',
            'is_window',
            'reservation_date',
            'start_time',
            'end_time',
            'status',
            'checked_in_at',
            'cancelled_at',
            'cancel_reason',
            'cancel_reason_display',
            'checkin_window_start',
            'checkin_deadline',
            'can_check_in',
            'created_at',
            'updated_at',
        ]
        read_only_fields = fields

    def get_cancel_reason_display(self, obj):
        return obj.get_cancel_reason_display() if obj.cancel_reason else ''

    def get_checkin_deadline(self, obj):
        start_dt = timezone.make_aware(datetime.combine(obj.reservation_date, obj.start_time))
        return (start_dt + timedelta(minutes=settings.RESERVATION_CHECKIN_GRACE_MINUTES)).isoformat()

    def get_checkin_window_start(self, obj):
        start_dt = timezone.make_aware(datetime.combine(obj.reservation_date, obj.start_time))
        return (start_dt - timedelta(minutes=settings.RESERVATION_CHECKIN_EARLY_MINUTES)).isoformat()

    def get_can_check_in(self, obj):
        if obj.status != Reservation.Status.CONFIRMED or obj.checked_in_at:
            return False
        now = timezone.now()
        start_dt = timezone.make_aware(datetime.combine(obj.reservation_date, obj.start_time))
        window_start = start_dt - timedelta(minutes=settings.RESERVATION_CHECKIN_EARLY_MINUTES)
        deadline = start_dt + timedelta(minutes=settings.RESERVATION_CHECKIN_GRACE_MINUTES)
        return window_start <= now <= deadline


class AdminReservationQuerySerializer(serializers.Serializer):
    room = serializers.IntegerField(required=False)
    seat = serializers.IntegerField(required=False)
    status = serializers.ChoiceField(required=False, choices=Reservation.Status.choices)
    checked_in = OptionalBooleanQueryField(required=False)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
    user_keyword = serializers.CharField(required=False, allow_blank=False)

    def validate(self, attrs):
        date_from = attrs.get('date_from')
        date_to = attrs.get('date_to')
        if date_from and date_to and date_from > date_to:
            raise serializers.ValidationError('开始日期不能晚于结束日期')
        return attrs


def _validate_reservation_time_range(start_time, end_time):
    if end_time <= start_time:
        raise serializers.ValidationError('结束时间必须晚于开始时间')

    if start_time.minute != 0 or start_time.second != 0 or end_time.minute != 0 or end_time.second != 0:
        raise serializers.ValidationError('预约时间必须按整点小时选择')

    duration_seconds = (
        datetime.combine(date.today(), end_time) - datetime.combine(date.today(), start_time)
    ).total_seconds()
    duration_hours = duration_seconds / 3600
    if int(duration_hours) != duration_hours:
        raise serializers.ValidationError('预约时长必须为整小时')
    if duration_hours > settings.RESERVATION_MAX_HOURS:
        raise serializers.ValidationError(f'单次预约最多 {settings.RESERVATION_MAX_HOURS} 小时')
