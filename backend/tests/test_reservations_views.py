import os
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from unittest.mock import patch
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
from apps.notifications.models import Notification
from apps.resources.models import Seat, StudyRoom
from apps.reservations.models import Reservation
from apps.violations.models import ViolationRecord


pytestmark = pytest.mark.django_db


@pytest.fixture
def api_client():
    return APIClient()


def _create_user_with_permission(username, permission_codes):
    suffix = uuid4().hex[:8]
    unique_username = f'{username}_{suffix}'
    user = User.objects.create_user(username=unique_username, password='123456')
    role = Role.objects.create(code=f'role_{username}_{suffix}', name=f'角色_{username}')
    permissions = []
    for code in permission_codes:
        perm, _ = Permission.objects.get_or_create(code=code, defaults={'name': code})
        permissions.append(perm)
    role.permissions.set(permissions)
    UserRole.objects.create(user=user, role=role)
    return user


@pytest.fixture
def student_user():
    return _create_user_with_permission('student_case', ['reservation.view'])


@pytest.fixture
def another_user():
    return _create_user_with_permission('student_other', ['reservation.view'])


@pytest.fixture
def admin_user():
    return _create_user_with_permission('admin_case', ['reservation.manage'])


@pytest.fixture
def room_and_seats():
    suffix = uuid4().hex[:6]
    room = StudyRoom.objects.create(
        code=f'R-{suffix}',
        name='测试自习室',
        building='主楼',
        department='计算机学院',
        capacity=2,
        open_time='07:00',
        close_time='22:00',
        is_active=True,
    )
    seat_a = Seat.objects.create(room=room, seat_no=f'{room.code}-01', has_power=True, is_window=False, is_active=True)
    seat_b = Seat.objects.create(room=room, seat_no=f'{room.code}-02', has_power=False, is_window=True, is_active=True)
    return room, seat_a, seat_b


def test_available_seats_excludes_conflicting_reservations(api_client, student_user, room_and_seats):
    api_client.force_authenticate(user=student_user)
    room, seat_a, seat_b = room_and_seats
    reservation_date = date.today() + timedelta(days=1)
    Reservation.objects.create(
        user=student_user,
        seat=seat_a,
        reservation_date=reservation_date,
        start_time='09:00',
        end_time='11:00',
    )

    response = api_client.get(
        '/api/v1/reservations/available-seats/',
        {
            'reservation_date': reservation_date.isoformat(),
            'start_time': '10:00',
            'end_time': '12:00',
            'room': room.id,
        },
    )

    assert response.status_code == 200
    assert response.data['code'] == 0
    returned_ids = {item['id'] for item in response.data['data']}
    assert seat_a.id not in returned_ids
    assert seat_b.id in returned_ids


def test_create_reservation_succeeds(api_client, student_user, room_and_seats):
    api_client.force_authenticate(user=student_user)
    _, seat_a, _ = room_and_seats
    reservation_date = date.today() + timedelta(days=1)

    response = api_client.post(
        '/api/v1/reservations/',
        {
            'seat': seat_a.id,
            'reservation_date': reservation_date.isoformat(),
            'start_time': '08:00',
            'end_time': '10:00',
        },
        format='json',
    )

    assert response.status_code == 201
    assert response.data['seat'] == seat_a.id
    assert response.data['status'] == Reservation.Status.CONFIRMED
    assert Reservation.objects.filter(user=student_user, seat=seat_a).exists()


def test_create_reservation_rejects_non_hour_duration(api_client, student_user, room_and_seats):
    api_client.force_authenticate(user=student_user)
    _, seat_a, _ = room_and_seats
    reservation_date = date.today() + timedelta(days=1)

    response = api_client.post(
        '/api/v1/reservations/',
        {
            'seat': seat_a.id,
            'reservation_date': reservation_date.isoformat(),
            'start_time': '08:30',
            'end_time': '10:00',
        },
        format='json',
    )

    assert response.status_code == 400
    assert '预约时间必须按整点小时选择' in str(response.data)


def test_create_reservation_rejects_duration_over_limit(api_client, student_user, room_and_seats):
    api_client.force_authenticate(user=student_user)
    _, seat_a, _ = room_and_seats
    reservation_date = date.today() + timedelta(days=1)

    response = api_client.post(
        '/api/v1/reservations/',
        {
            'seat': seat_a.id,
            'reservation_date': reservation_date.isoformat(),
            'start_time': '08:00',
            'end_time': '13:00',
        },
        format='json',
    )

    assert response.status_code == 400
    assert '单次预约最多 4 小时' in str(response.data)


def test_create_reservation_rejects_conflict(api_client, student_user, another_user, room_and_seats):
    api_client.force_authenticate(user=another_user)
    _, seat_a, _ = room_and_seats
    reservation_date = date.today() + timedelta(days=1)
    Reservation.objects.create(
        user=student_user,
        seat=seat_a,
        reservation_date=reservation_date,
        start_time='13:00',
        end_time='15:00',
    )

    response = api_client.post(
        '/api/v1/reservations/',
        {
            'seat': seat_a.id,
            'reservation_date': reservation_date.isoformat(),
            'start_time': '14:00',
            'end_time': '16:00',
        },
        format='json',
    )

    assert response.status_code == 400
    assert response.data['code'] == 1
    assert response.data['message'] == '该时间段座位已被预约'


def test_my_reservations_returns_only_current_user_records(api_client, student_user, another_user, room_and_seats):
    api_client.force_authenticate(user=student_user)
    _, seat_a, seat_b = room_and_seats
    reservation_date = date.today() + timedelta(days=1)
    Reservation.objects.create(
        user=student_user,
        seat=seat_a,
        reservation_date=reservation_date,
        start_time='09:00',
        end_time='10:00',
    )
    Reservation.objects.create(
        user=another_user,
        seat=seat_b,
        reservation_date=reservation_date,
        start_time='10:00',
        end_time='11:00',
    )

    response = api_client.get('/api/v1/reservations/my/')

    assert response.status_code == 200
    assert response.data['code'] == 0
    assert len(response.data['data']) == 1
    assert response.data['data'][0]['seat'] == seat_a.id


def test_cancel_reservation_updates_status(api_client, student_user, room_and_seats):
    api_client.force_authenticate(user=student_user)
    _, seat_a, _ = room_and_seats
    reservation = Reservation.objects.create(
        user=student_user,
        seat=seat_a,
        reservation_date=date.today() + timedelta(days=1),
        start_time='18:00',
        end_time='20:00',
    )

    response = api_client.post(f'/api/v1/reservations/{reservation.id}/cancel/')

    assert response.status_code == 200
    assert response.data['code'] == 0
    reservation.refresh_from_db()
    assert reservation.status == Reservation.Status.CANCELLED
    assert reservation.cancel_reason == Reservation.CancelReason.USER_CANCELLED
    assert reservation.cancelled_at is not None


def test_check_in_succeeds_within_grace_period(api_client, student_user, room_and_seats):
    api_client.force_authenticate(user=student_user)
    _, seat_a, _ = room_and_seats
    reservation = Reservation.objects.create(
        user=student_user,
        seat=seat_a,
        reservation_date=date.today(),
        start_time='09:00',
        end_time='11:00',
    )
    checkin_time = timezone.make_aware(datetime.combine(date.today(), datetime.strptime('09:10', '%H:%M').time()))

    with patch('apps.reservations.views.timezone.now', return_value=checkin_time):
        response = api_client.post(f'/api/v1/reservations/{reservation.id}/check-in/')

    assert response.status_code == 200
    reservation.refresh_from_db()
    assert reservation.checked_in_at is not None


def test_my_reservations_auto_cancels_overdue_and_records_violation(api_client, student_user, room_and_seats):
    api_client.force_authenticate(user=student_user)
    _, seat_a, _ = room_and_seats
    reservation = Reservation.objects.create(
        user=student_user,
        seat=seat_a,
        reservation_date=date.today(),
        start_time='09:00',
        end_time='11:00',
    )
    overdue_time = timezone.make_aware(datetime.combine(date.today(), datetime.strptime('09:16', '%H:%M').time()))

    with patch('apps.reservations.views.timezone.now', return_value=overdue_time):
        response = api_client.get('/api/v1/reservations/my/')

    assert response.status_code == 200
    reservation.refresh_from_db()
    assert reservation.status == Reservation.Status.CANCELLED
    assert reservation.cancel_reason == Reservation.CancelReason.CHECKIN_TIMEOUT
    assert ViolationRecord.objects.filter(reservation=reservation).count() == 1
    assert Notification.objects.filter(reservation=reservation).count() == 1


def test_notifications_inbox_generates_pre_start_reminders(api_client, student_user, room_and_seats):
    api_client.force_authenticate(user=student_user)
    _, seat_a, _ = room_and_seats
    reservation = Reservation.objects.create(
        user=student_user,
        seat=seat_a,
        reservation_date=date.today(),
        start_time='10:00',
        end_time='12:00',
    )
    reminder_time = timezone.make_aware(datetime.combine(date.today(), datetime.strptime('10:10', '%H:%M').time()))

    with patch('apps.notifications.views.timezone.now', return_value=reminder_time):
        with patch('apps.reservations.views.timezone.now', return_value=reminder_time):
            response = api_client.get('/api/v1/notifications/')

    assert response.status_code == 200
    assert response.data['code'] == 0
    types = {item['notification_type'] for item in response.data['data'] if item['reservation_id'] == reservation.id}
    assert 'first_checkin_reminder' in types
    assert 'second_checkin_reminder' in types


def test_notifications_inbox_does_not_generate_second_reminder_before_start_plus_ten(api_client, student_user, room_and_seats):
    api_client.force_authenticate(user=student_user)
    _, seat_a, _ = room_and_seats
    reservation = Reservation.objects.create(
        user=student_user,
        seat=seat_a,
        reservation_date=date.today(),
        start_time='10:00',
        end_time='12:00',
    )
    reminder_time = timezone.make_aware(datetime.combine(date.today(), datetime.strptime('09:50', '%H:%M').time()))

    with patch('apps.notifications.views.timezone.now', return_value=reminder_time):
        with patch('apps.reservations.views.timezone.now', return_value=reminder_time):
            response = api_client.get('/api/v1/notifications/')

    assert response.status_code == 200
    types = [item['notification_type'] for item in response.data['data'] if item['reservation_id'] == reservation.id]
    assert 'first_checkin_reminder' in types
    assert 'second_checkin_reminder' not in types


def test_admin_reservation_list_and_stats(api_client, admin_user, student_user, another_user, room_and_seats):
    api_client.force_authenticate(user=admin_user)
    room, seat_a, seat_b = room_and_seats
    today = date.today()
    Reservation.objects.create(
        user=student_user,
        seat=seat_a,
        reservation_date=today + timedelta(days=1),
        start_time='08:00',
        end_time='10:00',
        checked_in_at=timezone.make_aware(datetime.combine(today, datetime.strptime('08:05', '%H:%M').time())),
    )
    Reservation.objects.create(
        user=another_user,
        seat=seat_b,
        reservation_date=today + timedelta(days=1),
        start_time='10:00',
        end_time='12:00',
        status=Reservation.Status.CANCELLED,
        cancelled_at=timezone.now(),
        cancel_reason=Reservation.CancelReason.USER_CANCELLED,
    )

    list_response = api_client.get('/api/v1/reservations/', {'room': room.id})
    stats_response = api_client.get('/api/v1/reservations/stats/', {'room': room.id})

    assert list_response.status_code == 200
    assert list_response.data['code'] == 0
    assert len(list_response.data['data']) == 2
    assert all(item['room'] == room.id for item in list_response.data['data'])

    assert stats_response.status_code == 200
    assert stats_response.data['code'] == 0
    assert stats_response.data['data']['total'] == 2
    assert stats_response.data['data']['checked_in'] == 1
    assert stats_response.data['data']['cancelled'] == 1
    assert stats_response.data['data']['room_usage'][0]['room_code'] == room.code
