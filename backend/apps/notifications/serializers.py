from rest_framework import serializers

from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    notification_type_display = serializers.CharField(source='get_notification_type_display', read_only=True)
    reservation_id = serializers.IntegerField(source='reservation.id', read_only=True)
    seat_no = serializers.CharField(source='reservation.seat.seat_no', read_only=True)
    room_code = serializers.CharField(source='reservation.seat.room.code', read_only=True)
    room_name = serializers.CharField(source='reservation.seat.room.name', read_only=True)

    class Meta:
        model = Notification
        fields = [
            'id',
            'reservation_id',
            'notification_type',
            'notification_type_display',
            'title',
            'content',
            'is_read',
            'created_at',
            'seat_no',
            'room_code',
            'room_name',
        ]
        read_only_fields = fields
