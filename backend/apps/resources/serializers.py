from rest_framework import serializers

from .models import StudyRoom, Seat


class StudyRoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudyRoom
        fields = [
            'id',
            'code',
            'name',
            'building',
            'department',
            'capacity',
            'open_time',
            'close_time',
            'is_overnight',
            'is_active',
            'description',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']


class SeatSerializer(serializers.ModelSerializer):
    room_code = serializers.CharField(source='room.code', read_only=True)
    room_name = serializers.CharField(source='room.name', read_only=True)

    class Meta:
        model = Seat
        fields = [
            'id',
            'room',
            'room_code',
            'room_name',
            'seat_no',
            'has_power',
            'is_window',
            'is_active',
            'remark',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']