from django.contrib.auth.models import User
from django.db.models import Q
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Permission, Role, UserRole
from .serializers import PermissionSerializer, RoleSerializer, UserRoleSerializer, AdminUserSerializer


def api_response(data=None, message='ok', code=0, status_code=200):
    return Response({'code': code, 'message': message, 'data': data}, status=status_code)


class PermissionViewSet(viewsets.ModelViewSet):
    """权限管理 API"""
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['code', 'name']
    search_fields = ['code', 'name']
    ordering_fields = ['id', 'created_at']
    ordering = ['-created_at']

    @extend_schema(
        tags=['权限与角色管理'],
        summary='获取权限列表',
        description='获取所有权限列表，支持搜索和过滤'
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(
        tags=['权限与角色管理'],
        summary='创建权限',
        description='创建新的权限'
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @extend_schema(
        tags=['权限与角色管理'],
        summary='更新权限',
        description='更新权限信息'
    )
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @extend_schema(
        tags=['权限与角色管理'],
        summary='部分更新权限',
        description='部分更新权限信息'
    )
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    @extend_schema(
        tags=['权限与角色管理'],
        summary='获取权限详情',
        description='根据权限 ID 获取权限详情'
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @extend_schema(
        tags=['权限与角色管理'],
        summary='删除权限',
        description='删除权限'
    )
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


class RoleViewSet(viewsets.ModelViewSet):
    """角色管理 API"""
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['code', 'name']
    search_fields = ['code', 'name']
    ordering_fields = ['id', 'created_at']
    ordering = ['-created_at']

    @extend_schema(
        tags=['权限与角色管理'],
        summary='获取角色列表',
        description='获取所有角色列表，支持搜索和过滤'
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(
        tags=['权限与角色管理'],
        summary='创建角色',
        description='创建新的角色，可同时绑定权限'
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @extend_schema(
        tags=['权限与角色管理'],
        summary='更新角色',
        description='更新角色信息和权限绑定'
    )
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @extend_schema(
        tags=['权限与角色管理'],
        summary='部分更新角色',
        description='部分更新角色信息和权限绑定'
    )
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    @extend_schema(
        tags=['权限与角色管理'],
        summary='获取角色详情',
        description='根据角色 ID 获取角色详情'
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @extend_schema(
        tags=['权限与角色管理'],
        summary='删除角色',
        description='删除角色'
    )
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

    @extend_schema(
        tags=['权限与角色管理'],
        summary='获取角色权限列表',
        description='获取指定角色已绑定的权限列表'
    )
    @action(detail=True, methods=['get'])
    def permissions(self, request, pk=None):
        """获取角色的权限列表"""
        role = self.get_object()
        permissions = role.permissions.all()
        serializer = PermissionSerializer(permissions, many=True)
        return api_response(data=serializer.data, message='获取角色权限成功')

    @extend_schema(
        tags=['权限与角色管理'],
        summary='绑定角色权限',
        description='为指定角色批量绑定权限'
    )
    @action(detail=True, methods=['post'])
    def bind_permissions(self, request, pk=None):
        """绑定权限到角色"""
        role = self.get_object()
        permission_ids = request.data.get('permission_ids', [])
        
        try:
            role.permissions.set(permission_ids)
            permissions = role.permissions.all()
            serializer = PermissionSerializer(permissions, many=True)
            return api_response(
                data=serializer.data,
                message='角色权限绑定成功',
                status_code=status.HTTP_200_OK
            )
        except Exception as e:
            return api_response(
                message=f'权限绑定失败: {str(e)}',
                code=1,
                status_code=status.HTTP_400_BAD_REQUEST
            )


class UserRoleViewSet(viewsets.ModelViewSet):
    """用户角色管理 API"""
    queryset = UserRole.objects.all()
    serializer_class = UserRoleSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['user', 'role']
    search_fields = ['user__username']
    ordering_fields = ['id', 'created_at']
    ordering = ['-created_at']

    @extend_schema(
        tags=['权限与角色管理'],
        summary='获取用户角色列表',
        description='获取用户角色分配信息'
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(
        tags=['权限与角色管理'],
        summary='分配用户角色',
        description='给用户分配角色'
    )
    def create(self, request, *args, **kwargs):
        # 如果用户已有角色，则先删除旧的
        user_id = request.data.get('user')
        if user_id:
            UserRole.objects.filter(user_id=user_id).delete()
        
        return super().create(request, *args, **kwargs)

    @extend_schema(
        tags=['权限与角色管理'],
        summary='修改用户角色',
        description='修改用户的角色'
    )
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @extend_schema(
        tags=['权限与角色管理'],
        summary='部分修改用户角色',
        description='部分修改用户的角色分配关系'
    )
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    @extend_schema(
        tags=['权限与角色管理'],
        summary='获取用户角色详情',
        description='根据记录 ID 获取用户角色分配详情'
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @extend_schema(
        tags=['权限与角色管理'],
        summary='删除用户角色',
        description='删除用户的角色分配'
    )
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


class UserViewSet(viewsets.ModelViewSet):
    """用户管理 API"""
    queryset = User.objects.all().order_by('-date_joined')
    serializer_class = AdminUserSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ['username', 'email']
    ordering_fields = ['id', 'date_joined', 'username']
    ordering = ['-date_joined']

    @extend_schema(
        tags=['权限与角色管理'],
        summary='获取用户列表',
        description='管理员获取用户列表'
    )
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        keyword = request.query_params.get('search')
        if keyword:
            queryset = queryset.filter(Q(username__icontains=keyword) | Q(email__icontains=keyword))
        serializer = self.get_serializer(queryset, many=True)
        return api_response(data=serializer.data, message='获取用户列表成功')

    @extend_schema(
        tags=['权限与角色管理'],
        summary='创建用户',
        description='管理员创建用户并可分配角色'
    )
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return api_response(data=self.get_serializer(user).data, message='创建用户成功', status_code=201)

    @extend_schema(
        tags=['权限与角色管理'],
        summary='更新用户',
        description='管理员更新用户信息、密码和角色'
    )
    def update(self, request, *args, **kwargs):
        user = self.get_object()
        serializer = self.get_serializer(user, data=request.data, partial=False)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return api_response(data=serializer.data, message='更新用户成功')

    @extend_schema(
        tags=['权限与角色管理'],
        summary='部分更新用户',
        description='管理员部分更新用户信息、密码和角色'
    )
    def partial_update(self, request, *args, **kwargs):
        user = self.get_object()
        serializer = self.get_serializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return api_response(data=serializer.data, message='更新用户成功')

    @extend_schema(
        tags=['权限与角色管理'],
        summary='获取用户详情',
        description='管理员根据用户 ID 获取用户详情'
    )
    def retrieve(self, request, *args, **kwargs):
        user = self.get_object()
        return api_response(data=self.get_serializer(user).data, message='获取用户详情成功')

    @extend_schema(
        tags=['权限与角色管理'],
        summary='删除用户',
        description='管理员删除用户'
    )
    def destroy(self, request, *args, **kwargs):
        user = self.get_object()
        UserRole.objects.filter(user=user).delete()
        user.delete()
        return api_response(message='删除用户成功')

    @extend_schema(
        tags=['权限与角色管理'],
        summary='重置用户密码',
        description='管理员重置指定用户的登录密码'
    )
    @action(detail=True, methods=['post'])
    def reset_password(self, request, pk=None):
        """重置用户密码"""
        user = self.get_object()
        new_password = request.data.get('password', '123456')
        user.set_password(new_password)
        user.save()
        return api_response(message='密码重置成功')
