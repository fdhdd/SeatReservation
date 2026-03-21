"""权限控制工具和装饰器"""

from functools import wraps

from rest_framework.permissions import BasePermission
from rest_framework.response import Response
from rest_framework import status

from apps.rbac.models import UserRole


class HasPermission(BasePermission):
    """权限检查类 - 用于检查用户是否有指定权限"""
    
    def __init__(self, permission_code):
        self.permission_code = permission_code
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # 超级管理员拥有所有权限
        if request.user.is_superuser or request.user.is_staff:
            return True
        
        # 获取用户角色权限
        user_role = UserRole.objects.filter(user=request.user).first()
        if not user_role:
            return False
        
        # 检查是否拥有权限
        return user_role.role.permissions.filter(code=self.permission_code).exists()


class PermissionRequired:
    """权限检查装饰器 - 用于视图函数"""
    
    def __init__(self, permission_code):
        self.permission_code = permission_code
    
    def __call__(self, view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # 检查用户是否已认证
            if not request.user or not request.user.is_authenticated:
                return Response(
                    {'code': 1, 'message': '用户未认证', 'data': None},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            # 超级管理员拥有所有权限
            if request.user.is_superuser or request.user.is_staff:
                return view_func(request, *args, **kwargs)
            
            # 获取用户角色权限
            user_role = UserRole.objects.filter(user=request.user).first()
            if not user_role:
                return Response(
                    {'code': 1, 'message': '用户没有分配角色', 'data': None},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # 检查是否拥有权限
            if not user_role.role.permissions.filter(code=self.permission_code).exists():
                return Response(
                    {'code': 1, 'message': f'缺少权限: {self.permission_code}', 'data': None},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            return view_func(request, *args, **kwargs)
        
        return wrapper


class RBACCheckMiddleware:
    """RBAC 权限检查中间件 - 用于在请求级别进行权限检查"""
    
    def __init__(self, get_response):
        self.get_response = get_response
        # 不需要权限检查的路径白名单
        self.whitelist_paths = [
            '/api/v1/auth/login',
            '/api/v1/auth/refresh',
            '/api/v1/docs',
            '/api/v1/redoc',
            '/api/v1/schema',
            '/admin/',
        ]
    
    def __call__(self, request):
        # 检查是否在白名单中
        if self._is_whitelisted(request.path):
            return self.get_response(request)
        
        # 如果用户未认证，放行给 DRF 的认证系统处理
        if not request.user or not request.user.is_authenticated:
            return self.get_response(request)
        
        # 这里可以添加全局的权限检查逻辑
        response = self.get_response(request)
        return response
    
    def _is_whitelisted(self, path):
        """检查路径是否在白名单中"""
        for whitelist_path in self.whitelist_paths:
            if path.startswith(whitelist_path):
                return True
        return False


def check_permission(permission_code):
    """检查权限的工具函数"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(self, request, *args, **kwargs):
            # 检查用户是否已认证
            if not request.user or not request.user.is_authenticated:
                return Response(
                    {'code': 1, 'message': '用户未认证', 'data': None},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            # 超级管理员拥有所有权限
            if request.user.is_superuser or request.user.is_staff:
                return view_func(self, request, *args, **kwargs)
            
            # 获取用户角色权限
            user_role = UserRole.objects.filter(user=request.user).first()
            if not user_role:
                return Response(
                    {'code': 1, 'message': '用户没有分配角色', 'data': None},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # 检查是否拥有权限
            if not user_role.role.permissions.filter(code=permission_code).exists():
                return Response(
                    {'code': 1, 'message': f'缺少权限: {permission_code}', 'data': None},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            return view_func(self, request, *args, **kwargs)
        
        return wrapper
    
    return decorator
