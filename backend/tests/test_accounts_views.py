import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.rbac.models import Permission, Role, UserRole


pytestmark = pytest.mark.django_db


@pytest.fixture
def api_client():
    return APIClient()


def _create_user_with_permissions(username, permission_codes):
    user = User.objects.create_user(username=username, password="123456")
    role = Role.objects.create(code=f"role_{username}", name=f"角色_{username}")

    for code in permission_codes:
        perm, _ = Permission.objects.get_or_create(code=code, defaults={"name": code})
        role.permissions.add(perm)

    UserRole.objects.create(user=user, role=role)
    return user


def test_login_success_returns_tokens_and_user_info(api_client):
    User.objects.create_user(username="alice", password="123456")

    response = api_client.post(
        "/api/v1/auth/login/",
        {"username": "alice", "password": "123456"},
        format="json",
    )

    assert response.status_code == 200
    assert response.data["code"] == 0
    assert response.data["message"] == "登录成功"
    assert "access" in response.data["data"]
    assert "refresh" in response.data["data"]
    assert response.data["data"]["user"]["username"] == "alice"


def test_login_returns_clear_message_for_frozen_user(api_client):
    user = User.objects.create_user(username="frozen_user", password="123456")
    user.is_active = False
    user.save(update_fields=["is_active"])

    response = api_client.post(
        "/api/v1/auth/login/",
        {"username": "frozen_user", "password": "123456"},
        format="json",
    )

    assert response.status_code == 400
    assert response.data["code"] == 1
    assert response.data["message"] == "该账号已被冻结，请联系管理员"


def test_me_returns_role_and_permissions(api_client):
    user = _create_user_with_permissions("bob", ["reservation.view", "audit.view"])
    api_client.force_authenticate(user=user)

    response = api_client.get("/api/v1/auth/me/")

    assert response.status_code == 200
    assert response.data["code"] == 0
    assert response.data["data"]["username"] == "bob"
    assert response.data["data"]["role"]["code"] == "role_bob"

    permission_codes = {item["code"] for item in response.data["data"]["permissions"]}
    assert permission_codes == {"reservation.view", "audit.view"}


def test_permissions_returns_current_user_permission_codes(api_client):
    user = _create_user_with_permissions("carol", ["reservation.view", "reservation.manage"])
    api_client.force_authenticate(user=user)

    response = api_client.get("/api/v1/auth/permissions/")

    assert response.status_code == 200
    assert response.data["code"] == 0
    assert set(response.data["data"]["permissions"]) == {"reservation.view", "reservation.manage"}


def test_menu_for_staff_returns_all_top_level_menus(api_client):
    staff_user = User.objects.create_user(username="admin", password="123456", is_staff=True)
    api_client.force_authenticate(user=staff_user)

    response = api_client.get("/api/v1/auth/menu/")

    assert response.status_code == 200
    assert response.data["code"] == 0
    menus = response.data["data"]["menus"]
    assert len(menus) == 4


def test_menu_for_normal_user_filters_by_permissions(api_client):
    user = _create_user_with_permissions("dave", ["reservation.view"])
    api_client.force_authenticate(user=user)

    response = api_client.get("/api/v1/auth/menu/")

    assert response.status_code == 200
    assert response.data["code"] == 0
    menus = response.data["data"]["menus"]
    assert len(menus) == 1
    assert menus[0]["path"] == "/reservations"

    children_permissions = {child["permission"] for child in menus[0]["children"]}
    assert children_permissions == {"reservation.view"}


def test_logout_with_refresh_token_succeeds(api_client):
    user = User.objects.create_user(username="eva", password="123456")
    api_client.force_authenticate(user=user)

    refresh = RefreshToken.for_user(user)
    response = api_client.post("/api/v1/auth/logout/", {"refresh": str(refresh)}, format="json")

    assert response.status_code == 200
    assert response.data["code"] == 0
    assert response.data["message"] == "登出成功"
