from django.contrib.auth.models import User
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import LoginSerializer


def api_response(data=None, message='ok', code=0, status=200):
  return Response({'code': code, 'message': message, 'data': data}, status=status)


class LoginAPIView(APIView):
  permission_classes = [AllowAny]

  @extend_schema(request=LoginSerializer, responses={200: dict})
  def post(self, request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.validated_data['user']
    refresh = RefreshToken.for_user(user)

    return api_response(
      data={
        'access': str(refresh.access_token),
        'refresh': str(refresh),
        'user': {'id': user.id, 'username': user.username, 'is_staff': user.is_staff},
      },
      message='登录成功',
    )


class MeAPIView(APIView):
  @extend_schema(responses={200: dict})
  def get(self, request):
    user: User = request.user
    return api_response(data={'id': user.id, 'username': user.username, 'is_staff': user.is_staff})
