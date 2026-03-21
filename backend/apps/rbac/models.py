from django.contrib.auth.models import User
from django.db import models


class Permission(models.Model):
    """权限模型"""
    code = models.CharField(max_length=100, unique=True, help_text='权限码，如 user.view')
    name = models.CharField(max_length=100, help_text='权限名称，如 查看用户')
    description = models.TextField(blank=True, null=True, help_text='权限描述')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'rbac_permission'
        verbose_name = '权限'
        verbose_name_plural = '权限'
        indexes = [
            models.Index(fields=['code']),
        ]

    def __str__(self):
        return f'{self.code} - {self.name}'


class Role(models.Model):
    """角色模型"""
    code = models.CharField(max_length=100, unique=True, help_text='角色码，如 admin')
    name = models.CharField(max_length=100, help_text='角色名称，如 管理员')
    description = models.TextField(blank=True, null=True, help_text='角色描述')
    permissions = models.ManyToManyField(Permission, through='RolePermission', help_text='角色权限')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'rbac_role'
        verbose_name = '角色'
        verbose_name_plural = '角色'
        indexes = [
            models.Index(fields=['code']),
        ]

    def __str__(self):
        return f'{self.code} - {self.name}'

    def get_permissions(self):
        """获取该角色的所有权限码"""
        return self.permissions.values_list('code', flat=True)


class RolePermission(models.Model):
    """角色-权限关系表"""
    role = models.ForeignKey(Role, on_delete=models.CASCADE, db_column='role_id')
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, db_column='permission_id')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'rbac_role_permission'
        unique_together = [['role', 'permission']]
        verbose_name = '角色权限'
        verbose_name_plural = '角色权限'

    def __str__(self):
        return f'{self.role.code} -> {self.permission.code}'


class UserRole(models.Model):
    """用户-角色关系表"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, db_column='user_id')
    role = models.ForeignKey(Role, on_delete=models.CASCADE, db_column='role_id')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'rbac_user_role'
        verbose_name = '用户角色'
        verbose_name_plural = '用户角色'

    def __str__(self):
        return f'{self.user.username} -> {self.role.code}'

    def get_permissions(self):
        """获取用户所有权限码"""
        return self.role.get_permissions()
