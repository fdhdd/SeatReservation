import pytest
from django.contrib.auth.models import User

from apps.rbac.models import Permission, Role, RolePermission, UserRole


pytestmark = pytest.mark.django_db


def test_role_get_permissions_returns_permission_codes():
    role = Role.objects.create(code="teacher", name="教师")
    perm1 = Permission.objects.create(code="reservation.view", name="查看预约")
    perm2 = Permission.objects.create(code="checkin.manage", name="签到管理")
    role.permissions.add(perm1, perm2)

    assert set(role.get_permissions()) == {"reservation.view", "checkin.manage"}


def test_user_role_get_permissions_uses_role_permissions():
    user = User.objects.create_user(username="tom", password="123456")
    role = Role.objects.create(code="student", name="学生")
    perm = Permission.objects.create(code="reservation.view", name="查看预约")
    role.permissions.add(perm)
    user_role = UserRole.objects.create(user=user, role=role)

    assert set(user_role.get_permissions()) == {"reservation.view"}


def test_model_str_methods_are_readable():
    user = User.objects.create_user(username="jerry", password="123456")
    role = Role.objects.create(code="admin", name="管理员")
    perm = Permission.objects.create(code="user.manage", name="用户管理")
    role_permission = RolePermission.objects.create(role=role, permission=perm)
    user_role = UserRole.objects.create(user=user, role=role)

    assert str(perm) == "user.manage - 用户管理"
    assert str(role) == "admin - 管理员"
    assert str(role_permission) == "admin -> user.manage"
    assert str(user_role) == "jerry -> admin"