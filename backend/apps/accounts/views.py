from django.contrib.auth.models import User
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken, TokenError, AccessToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.rbac.models import UserRole
from apps.accounts.models import LogoutToken
from .serializers import LoginSerializer

try:
    from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken
except ImportError:
    OutstandingToken = None
    BlacklistedToken = None


def api_response(data=None, message='ok', code=0, status=200):
    return Response({'code': code, 'message': message, 'data': data}, status=status)


class LoginAPIView(APIView):
    """用户登录接口 - FR-001 账号密码登录"""
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['认证与账户'],
        summary='用户登录',
        description='通过用户名和密码进行登录，返回 access_token 和 refresh_token',
        request=LoginSerializer,
        responses={200: dict}
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            errors = serializer.errors
            message = (
                errors.get('non_field_errors', [None])[0]
                or errors.get('username', [None])[0]
                or errors.get('password', [None])[0]
                or '登录失败'
            )
            return api_response(message=str(message), code=1, status=status.HTTP_400_BAD_REQUEST)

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


class LogoutAPIView(APIView):
    """用户登出接口 - FR-003 用户登出"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['认证与账户'],
        summary='用户登出',
        description='用户登出，刷新令牌和访问令牌加入黑名单',
        responses={200: dict}
    )
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                # 黑名单化 refresh_token
                token = RefreshToken(refresh_token)
                token.blacklist()
            
            # 同时黑名单化当前的 access_token
            # 从请求中获取当前的 access_token 的 jti
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            if auth_header.startswith('Bearer '):
                try:
                    token_str = auth_header[7:]  # 去掉 'Bearer ' 前缀
                    access_token = AccessToken(token_str)
                    jti = access_token.get('jti')
                    
                    if jti:
                        # 记录到自定义 LogoutToken 表
                        LogoutToken.objects.get_or_create(
                            jti=jti,
                            defaults={'user': request.user}
                        )
                        
                        # 同时尝试添加到 SimpleJWT 黑名单（后兼容性）
                        if OutstandingToken is not None and BlacklistedToken is not None:
                            try:
                                outstanding_token, _ = OutstandingToken.objects.get_or_create(
                                    jti=jti,
                                    defaults={
                                        'token': token_str,
                                        'user': request.user
                                    }
                                )
                                BlacklistedToken.objects.get_or_create(token=outstanding_token)
                            except Exception:
                                pass  # SimpleJWT 黑名单失败不影响登出
                except (TokenError, Exception):
                    # 如果获取或黑名单化 access_token 失败，不影响登出
                    pass
            
            return api_response(message='登出成功')
        except Exception as e:
            return api_response(message=f'登出失败: {str(e)}', code=1, status=400)


class MeAPIView(APIView):
    """获取当前用户信息接口"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['认证与账户'],
        summary='获取当前用户信息',
        description='获取当前登录用户的基本信息和权限',
        responses={200: dict}
    )
    def get(self, request):
        user: User = request.user
        
        # 获取用户角色和权限
        user_role = UserRole.objects.filter(user=user).first()
        permissions = []
        role = None
        
        if user_role:
            role = {
                'id': user_role.role.id,
                'code': user_role.role.code,
                'name': user_role.role.name,
            }
            permissions = [
                {'code': p.code, 'name': p.name}
                for p in user_role.role.permissions.all()
            ]
        
        return api_response(
            data={
                'id': user.id,
                'username': user.username,
                'is_staff': user.is_staff,
                'role': role,
                'permissions': permissions,
            },
            message='获取用户信息成功'
        )


class RefreshTokenAPIView(TokenRefreshView):
    """刷新令牌接口 - FR-002 JWT 鉴权与 Refresh Token 续期"""
    
    @extend_schema(
        tags=['认证与账户'],
        summary='刷新访问令牌',
        description='使用 refresh_token 获取新的 access_token',
        responses={200: dict}
    )
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            return api_response(data=response.data, message='令牌刷新成功')
        return response


class MenuAPIView(APIView):
    """动态菜单接口 - FR-008 菜单动态展示与路由权限控制"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['认证与账户'],
        summary='获取动态菜单',
        description='根据用户权限返回可显示的菜单列表',
        responses={200: dict}
    )
    def get(self, request):
        """根据用户权限返回菜单列表"""
        user = request.user
        
        # 获取用户权限
        user_role = UserRole.objects.filter(user=user).first()
        permissions = set()
        
        if user_role:
            permissions = set(user_role.role.permissions.values_list('code', flat=True))
        
        # 超级管理员显示所有菜单
        if user.is_superuser or user.is_staff:
            menus = self._get_all_menus()
        else:
            menus = self._filter_menus_by_permissions(permissions)
        
        return api_response(
            data={'menus': menus},
            message='获取菜单成功'
        )

    @staticmethod
    def _get_all_menus():
        """获取所有菜单"""
        return [
            {
                'id': 1,
                'label': '系统管理',
                'icon': 'setting',
                'path': '/admin',
                'permission': 'system.manage',
                'children': [
                    {'id': 11, 'label': '用户管理', 'path': '/admin/users', 'permission': 'user.manage'},
                    {'id': 12, 'label': '角色管理', 'path': '/admin/roles', 'permission': 'role.manage'},
                    {'id': 13, 'label': '权限管理', 'path': '/admin/permissions', 'permission': 'permission.manage'},
                ]
            },
            {
                'id': 2,
                'label': '资源管理',
                'icon': 'document',
                'path': '/resources',
                'permission': 'resource.manage',
                'children': [
                    {'id': 21, 'label': '院系管理', 'path': '/resources/departments', 'permission': 'department.manage'},
                    {'id': 22, 'label': '自习室管理', 'path': '/resources/rooms', 'permission': 'room.manage'},
                    {'id': 23, 'label': '座位管理', 'path': '/resources/seats', 'permission': 'seat.manage'},
                ]
            },
            {
                'id': 3,
                'label': '预约管理',
                'icon': 'calendar',
                'path': '/reservations',
                'permission': 'reservation.view',
                'children': [
                    {'id': 31, 'label': '我的预约', 'path': '/reservations/my', 'permission': 'reservation.view'},
                    {'id': 32, 'label': '预约列表', 'path': '/reservations/list', 'permission': 'reservation.manage'},
                ]
            },
            {
                'id': 4,
                'label': '审计日志',
                'icon': 'document-copy',
                'path': '/audit',
                'permission': 'audit.view',
                'children': [
                    {'id': 41, 'label': '登录日志', 'path': '/audit/login', 'permission': 'audit.login'},
                    {'id': 42, 'label': '操作日志', 'path': '/audit/operations', 'permission': 'audit.operations'},
                ]
            },
        ]

    @staticmethod
    def _filter_menus_by_permissions(permissions):
        """根据权限过滤菜单"""
        all_menus = MenuAPIView._get_all_menus()
        filtered_menus = []
        
        for menu in all_menus:
            if menu['permission'] in permissions:
                # 过滤子菜单
                if 'children' in menu:
                    filtered_children = [
                        child for child in menu['children']
                        if child.get('permission') in permissions
                    ]
                    menu['children'] = filtered_children
                
                filtered_menus.append(menu)
        
        return filtered_menus


class PermissionsAPIView(APIView):
    """获取当前用户权限接口"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['认证与账户'],
        summary='获取用户权限列表',
        description='获取当前登录用户的所有权限码',
        responses={200: dict}
    )
    def get(self, request):
        """获取用户的所有权限"""
        user = request.user
        
        # 获取用户权限
        user_role = UserRole.objects.filter(user=user).first()
        permissions = []
        
        if user_role:
            permissions = list(user_role.role.permissions.values_list('code', flat=True))
        
        return api_response(
            data={'permissions': permissions},
            message='获取权限成功'
        )
