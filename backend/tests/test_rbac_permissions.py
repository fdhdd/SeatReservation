import pytest
from django.contrib.auth.models import AnonymousUser, User
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory

from apps.rbac.models import Permission, Role, UserRole
from apps.rbac.permissions import (
    HasPermission,
    PermissionRequired,
    RBACCheckMiddleware,
    check_permission,
)


pytestmark = pytest.mark.django_db


@pytest.fixture
def request_factory():
    return APIRequestFactory()


def _build_request_with_user(factory, user=None):
    request = factory.get("/api/v1/rbac/users/")
    request.user = user or AnonymousUser()
    return request


def _create_user_with_permission(username, permission_code):
    user = User.objects.create_user(username=username, password="123456")
    role = Role.objects.create(code=f"role_{username}", name=f"角色_{username}")
    permission = Permission.objects.create(code=permission_code, name=permission_code)
    role.permissions.add(permission)
    UserRole.objects.create(user=user, role=role)
    return user


def test_has_permission_returns_false_for_unauthenticated_user(request_factory):
    permission_checker = HasPermission("reservation.view")
    request = _build_request_with_user(request_factory)

    assert permission_checker.has_permission(request, view=None) is False


def test_has_permission_returns_true_for_staff_user(request_factory):
    permission_checker = HasPermission("reservation.view")
    staff_user = User.objects.create_user(username="staff", password="123456", is_staff=True)
    request = _build_request_with_user(request_factory, user=staff_user)

    assert permission_checker.has_permission(request, view=None) is True


def test_has_permission_checks_user_role_permissions(request_factory):
    permission_checker = HasPermission("reservation.view")
    user = _create_user_with_permission("leo", "reservation.view")
    request = _build_request_with_user(request_factory, user=user)

    assert permission_checker.has_permission(request, view=None) is True


def test_has_permission_returns_false_when_permission_missing(request_factory):
    permission_checker = HasPermission("reservation.manage")
    user = _create_user_with_permission("mia", "reservation.view")
    request = _build_request_with_user(request_factory, user=user)

    assert permission_checker.has_permission(request, view=None) is False


def test_permission_required_returns_401_for_unauthenticated_user(request_factory):
    @PermissionRequired("reservation.view")
    def protected_view(request):
        return Response({"ok": True})

    response = protected_view(_build_request_with_user(request_factory))

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.data["message"] == "用户未认证"


def test_permission_required_allows_user_with_permission(request_factory):
    @PermissionRequired("reservation.view")
    def protected_view(request):
        return Response({"ok": True})

    user = _create_user_with_permission("nick", "reservation.view")
    response = protected_view(_build_request_with_user(request_factory, user=user))

    assert response.status_code == 200
    assert response.data["ok"] is True


def test_check_permission_decorator_returns_403_for_missing_role(request_factory):
    class DummyView:
        @check_permission("reservation.view")
        def get(self, request):
            return Response({"ok": True})

    user = User.objects.create_user(username="rose", password="123456")
    request = _build_request_with_user(request_factory, user=user)

    response = DummyView().get(request)
    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.data["message"] == "用户没有分配角色"


def test_check_permission_decorator_allows_authorized_user(request_factory):
    class DummyView:
        @check_permission("reservation.view")
        def get(self, request):
            return Response({"ok": True})

    user = _create_user_with_permission("kate", "reservation.view")
    request = _build_request_with_user(request_factory, user=user)

    response = DummyView().get(request)
    assert response.status_code == 200
    assert response.data["ok"] is True


def test_rbac_middleware_whitelist_path_matching():
    middleware = RBACCheckMiddleware(lambda req: Response({"ok": True}))

    assert middleware._is_whitelisted("/api/v1/auth/login/") is True
    assert middleware._is_whitelisted("/api/v1/docs/") is True
    assert middleware._is_whitelisted("/api/v1/rbac/users/") is False