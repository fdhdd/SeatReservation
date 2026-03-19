from django.contrib.auth import authenticate
from rest_framework import serializers


class LoginSerializer(serializers.Serializer):
  username = serializers.CharField()
  password = serializers.CharField(write_only=True)

  def validate(self, attrs):
    user = authenticate(username=attrs['username'], password=attrs['password'])
    if not user:
      raise serializers.ValidationError('用户名或密码错误')
    attrs['user'] = user
    return attrs


class UserSerializer(serializers.Serializer):
  id = serializers.IntegerField()
  username = serializers.CharField()
  is_staff = serializers.BooleanField()
