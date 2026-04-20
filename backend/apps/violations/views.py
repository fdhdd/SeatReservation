from django.contrib.auth import get_user_model
from django.db.models import Count, Max, OuterRef, Q, Subquery
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response

from apps.rbac.permissions import check_permission

from .models import ViolationRecord
from .serializers import (
    ViolationUserQuerySerializer,
    ViolationUserSerializer,
    ViolationUserStatusSerializer,
)


User = get_user_model()


def api_response(data=None, message='ok', code=0, status_code=200):
    return Response({'code': code, 'message': message, 'data': data}, status=status_code)


def _violating_users_queryset():
    latest_violation = ViolationRecord.objects.filter(user=OuterRef('pk')).order_by('-created_at')
    return User.objects.filter(violation_records__isnull=False).annotate(
        violation_count=Count('violation_records'),
        checkin_timeout_count=Count(
            'violation_records',
            filter=Q(violation_records__violation_type=ViolationRecord.ViolationType.CHECKIN_TIMEOUT),
        ),
        last_violation_at=Max('violation_records__created_at'),
        last_violation_type=Subquery(latest_violation.values('violation_type')[:1]),
        last_violation_description=Subquery(latest_violation.values('description')[:1]),
    ).order_by('-violation_count', '-last_violation_at', 'id')


def _get_violating_user(user_id):
    return User.objects.filter(id=user_id, violation_records__isnull=False).first()


class ViolationUserListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=['违约管理'], summary='查看违约用户列表')
    @check_permission('reservation.manage')
    def get(self, request):
        serializer = ViolationUserQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data

        queryset = _violating_users_queryset()
        search = validated.get('search')
        if search:
            queryset = queryset.filter(Q(username__icontains=search) | Q(email__icontains=search))
        if 'is_active' in validated:
            queryset = queryset.filter(is_active=validated['is_active'])

        data = ViolationUserSerializer(queryset, many=True).data
        return api_response(data=data, message='获取违约用户列表成功')


class ViolationUserFreezeAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=['违约管理'], summary='冻结违约用户')
    @check_permission('reservation.manage')
    def post(self, request, user_id):
        user = _get_violating_user(user_id)
        if not user:
            return api_response(code=1, message='违约用户不存在', status_code=404)

        user.is_active = False
        user.save(update_fields=['is_active'])
        return api_response(data=ViolationUserStatusSerializer(user).data, message='冻结违约用户成功')


class ViolationUserUnfreezeAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=['违约管理'], summary='解冻违约用户')
    @check_permission('reservation.manage')
    def post(self, request, user_id):
        user = _get_violating_user(user_id)
        if not user:
            return api_response(code=1, message='违约用户不存在', status_code=404)

        user.is_active = True
        user.save(update_fields=['is_active'])
        return api_response(data=ViolationUserStatusSerializer(user).data, message='解冻违约用户成功')
