import os
import sys
from datetime import date, timedelta
from pathlib import Path
from uuid import uuid4

import django
import pytest
from django.utils import timezone

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.test')
django.setup()

from django.contrib.auth.models import User
from rest_framework.test import APIClient

from apps.rbac.models import Permission, Role, UserRole
from apps.resources.models import Seat, StudyRoom
from apps.reservations.models import Reservation
from apps.violations.models import ViolationRecord


pytestmark = pytest.mark.django_db


@pytest.fixture
def api_client():
    return APIClient()


def _create_user_with_permissions(username, permission_codes):
    suffix = uuid4().hex[:8]
    user = User.objects.create_user(username=f'{username}_{suffix}', password='123456')
    role = Role.objects.create(code=f'role_{username}_{suffix}', name=f'角色_{username}')
    permissions = []
    for code in permission_codes:
        permission, _ = Permission.objects.get_or_create(code=code, defaults={'name': code})
        permissions.append(permission)
    role.permissions.set(permissions)
    UserRole.objects.create(user=user, role=role)
    return user


@pytest.fixture
def operator_user():
    return _create_user_with_permissions('operator_case', ['reservation.manage'])


@pytest.fixture
def viewer_user():
    return _create_user_with_permissions('viewer_case', ['reservation.view'])


@pytest.fixture
def room_and_three_seats():
    suffix = uuid4().hex[:6]
    room = StudyRoom.objects.create(
        code=f'R-{suffix}',
        name='运营测试自习室',
        building='主楼',
        department='计算机学院',
        capacity=3,
        open_time='07:00',
        close_time='22:00',
        is_active=True,
    )
    seat_a = Seat.objects.create(room=room, seat_no=f'{room.code}-01', has_power=True, is_window=False, is_active=True)
    seat_b = Seat.objects.create(room=room, seat_no=f'{room.code}-02', has_power=False, is_window=True, is_active=True)
    seat_c = Seat.objects.create(room=room, seat_no=f'{room.code}-03', has_power=False, is_window=False, is_active=True)
    return room, seat_a, seat_b, seat_c


def _create_violation(user, seat, reservation_date, created_at=None):
    reservation = Reservation.objects.create(
        user=user,
        seat=seat,
        reservation_date=reservation_date,
        start_time='08:00',
        end_time='10:00',
        status=Reservation.Status.CANCELLED,
        cancelled_at=timezone.now(),
        cancel_reason=Reservation.CancelReason.CHECKIN_TIMEOUT,
    )
    violation = ViolationRecord.objects.create(
        user=user,
        reservation=reservation,
        violation_type=ViolationRecord.ViolationType.CHECKIN_TIMEOUT,
        description='签到超时，系统自动取消预约并记录违约。',
    )
    if created_at is not None:
        ViolationRecord.objects.filter(id=violation.id).update(created_at=created_at)
        violation.refresh_from_db()
    return violation


def test_reservation_stats_include_turnover_overview(api_client, operator_user, room_and_three_seats):
    api_client.force_authenticate(user=operator_user)
    room, seat_a, seat_b, seat_c = room_and_three_seats
    target_date = date.today() + timedelta(days=1)

    Reservation.objects.create(
        user=operator_user,
        seat=seat_a,
        reservation_date=target_date,
        start_time='08:00',
        end_time='10:00',
        status=Reservation.Status.CONFIRMED,
    )
    Reservation.objects.create(
        user=operator_user,
        seat=seat_b,
        reservation_date=target_date,
        start_time='10:00',
        end_time='12:00',
        status=Reservation.Status.COMPLETED,
        checked_in_at=timezone.now(),
    )
    Reservation.objects.create(
        user=operator_user,
        seat=seat_c,
        reservation_date=target_date,
        start_time='14:00',
        end_time='16:00',
        status=Reservation.Status.CANCELLED,
        cancelled_at=timezone.now(),
        cancel_reason=Reservation.CancelReason.USER_CANCELLED,
    )

    response = api_client.get('/api/v1/reservations/stats/', {'room': room.id})

    assert response.status_code == 200
    assert response.data['code'] == 0
    turnover = response.data['data']['turnover']
    assert turnover['total_active_seats'] == 3
    assert turnover['occupied_seats'] == 2
    assert turnover['idle_seats'] == 1
    assert turnover['occupancy_rate'] == pytest.approx(66.67, abs=0.01)
    assert turnover['idle_rate'] == pytest.approx(33.33, abs=0.01)


def test_operator_can_list_violating_users(api_client, operator_user, room_and_three_seats):
    api_client.force_authenticate(user=operator_user)
    _, seat_a, seat_b, seat_c = room_and_three_seats
    violator_a = _create_user_with_permissions('violator_a', ['reservation.view'])
    violator_b = _create_user_with_permissions('violator_b', ['reservation.view'])
    now = timezone.now()

    _create_violation(violator_a, seat_a, date.today() + timedelta(days=1), created_at=now - timedelta(days=2))
    _create_violation(violator_a, seat_b, date.today() + timedelta(days=2), created_at=now - timedelta(days=1))
    _create_violation(violator_b, seat_c, date.today() + timedelta(days=3), created_at=now - timedelta(hours=2))

    response = api_client.get('/api/v1/violations/users/')

    assert response.status_code == 200
    assert response.data['code'] == 0
    assert len(response.data['data']) == 2

    first_row = response.data['data'][0]
    assert first_row['user_id'] == violator_a.id
    assert first_row['username'] == violator_a.username
    assert first_row['violation_count'] == 2
    assert first_row['checkin_timeout_count'] == 2
    assert first_row['last_violation_type'] == ViolationRecord.ViolationType.CHECKIN_TIMEOUT
    assert first_row['is_active'] is True


def test_operator_can_freeze_and_unfreeze_violating_user(api_client, operator_user, room_and_three_seats):
    api_client.force_authenticate(user=operator_user)
    _, seat_a, _, _ = room_and_three_seats
    violator = _create_user_with_permissions('freeze_target', ['reservation.view'])
    _create_violation(violator, seat_a, date.today() + timedelta(days=1))

    freeze_response = api_client.post(f'/api/v1/violations/users/{violator.id}/freeze/')
    violator.refresh_from_db()

    assert freeze_response.status_code == 200
    assert freeze_response.data['code'] == 0
    assert freeze_response.data['data']['user_id'] == violator.id
    assert freeze_response.data['data']['is_active'] is False
    assert violator.is_active is False

    unfreeze_response = api_client.post(f'/api/v1/violations/users/{violator.id}/unfreeze/')
    violator.refresh_from_db()

    assert unfreeze_response.status_code == 200
    assert unfreeze_response.data['code'] == 0
    assert unfreeze_response.data['data']['user_id'] == violator.id
    assert unfreeze_response.data['data']['is_active'] is True
    assert violator.is_active is True


def test_viewer_cannot_manage_violating_users(api_client, viewer_user):
    api_client.force_authenticate(user=viewer_user)

    response = api_client.get('/api/v1/violations/users/')

    assert response.status_code == 403
    assert response.data['code'] == 1
