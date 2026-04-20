from django.contrib.auth import authenticate, get_user_model
from rest_framework import serializers


User = get_user_model()


class LoginSerializer(serializers.Serializer):
  username = serializers.CharField()
  password = serializers.CharField(write_only=True)

  def validate(self, attrs):
    user_by_name = User.objects.filter(username=attrs['username']).first()
    if user_by_name and not getattr(user_by_name, 'is_active', True):
      raise serializers.ValidationError('该账号已被冻结，请联系管理员')

    user = authenticate(username=attrs['username'], password=attrs['password'])
    if not user:
      raise serializers.ValidationError('用户名或密码错误')
    attrs['user'] = user
    return attrs


class UserSerializer(serializers.Serializer):
  id = serializers.IntegerField()
  username = serializers.CharField()
  is_staff = serializers.BooleanField()
