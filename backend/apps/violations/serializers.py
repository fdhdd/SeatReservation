from rest_framework import serializers
from rest_framework.fields import empty


class OptionalBooleanQueryField(serializers.BooleanField):
    default_empty_html = empty


class ViolationUserQuerySerializer(serializers.Serializer):
    search = serializers.CharField(required=False, allow_blank=False)
    is_active = OptionalBooleanQueryField(required=False)


class ViolationUserSerializer(serializers.Serializer):
    user_id = serializers.IntegerField(source='id')
    username = serializers.CharField()
    email = serializers.EmailField(allow_blank=True)
    is_active = serializers.BooleanField()
    violation_count = serializers.IntegerField()
    checkin_timeout_count = serializers.IntegerField()
    last_violation_at = serializers.DateTimeField(allow_null=True)
    last_violation_type = serializers.CharField(allow_blank=True, allow_null=True)
    last_violation_description = serializers.CharField(allow_blank=True, allow_null=True)


class ViolationUserStatusSerializer(serializers.Serializer):
    user_id = serializers.IntegerField(source='id')
    username = serializers.CharField()
    is_active = serializers.BooleanField()
