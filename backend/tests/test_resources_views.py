import os
import sys
from pathlib import Path
from uuid import uuid4

import django
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.test')
django.setup()

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient

from apps.rbac.models import Permission, Role, UserRole
from apps.resources.models import StudyRoom, Seat


pytestmark = pytest.mark.django_db


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def manager_user():
    suffix = uuid4().hex[:8]
    username = f'resource_admin_{suffix}'
    role_code = f'resource_admin_{suffix}'
    user = User.objects.create_user(username=username, password='123456')
    role = Role.objects.create(code=role_code, name='资源管理员')
    room_perm, _ = Permission.objects.get_or_create(code='room.manage', defaults={'name': '自习室管理'})
    seat_perm, _ = Permission.objects.get_or_create(code='seat.manage', defaults={'name': '座位管理'})
    role.permissions.add(room_perm, seat_perm)
    UserRole.objects.create(user=user, role=role)
    return user


def _extract_list(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        if isinstance(payload.get('data'), list):
            return payload['data']
        if isinstance(payload.get('results'), list):
            return payload['results']
        if isinstance(payload.get('data'), dict) and isinstance(payload['data'].get('results'), list):
            return payload['data']['results']
    return []


def _unique_code(prefix='X'):
    return f"{prefix}-{uuid4().hex[:6]}"


@pytest.fixture
def no_permission_user():
    suffix = uuid4().hex[:8]
    username = f'plain_user_{suffix}'
    role_code = f'plain_role_{suffix}'
    user = User.objects.create_user(username=username, password='123456')
    role = Role.objects.create(code=role_code, name='普通用户')
    UserRole.objects.create(user=user, role=role)
    return user


def test_room_crud_and_list(api_client, manager_user):
    api_client.force_authenticate(user=manager_user)

    room_code = _unique_code('A')

    create_resp = api_client.post(
        '/api/v1/resources/rooms/',
        {
            'code': room_code,
            'name': f'一教 {room_code}',
            'building': '第一教学楼',
            'department': '计算机学院',
            'capacity': 80,
            'open_time': '07:00:00',
            'close_time': '22:00:00',
            'is_overnight': False,
            'is_active': True,
            'description': '普通自习室',
        },
        format='json',
    )

    assert create_resp.status_code == 201
    room_id = create_resp.data['id']

    list_resp = api_client.get('/api/v1/resources/rooms/', {'search': room_code})
    assert list_resp.status_code == 200
    assert len(_extract_list(list_resp.data)) == 1

    update_resp = api_client.put(
        f'/api/v1/resources/rooms/{room_id}/',
        {
            'code': room_code,
            'name': f'一教 {room_code}（更新）',
            'building': '第一教学楼',
            'department': '计算机学院',
            'capacity': 100,
            'open_time': '07:00:00',
            'close_time': '23:00:00',
            'is_overnight': False,
            'is_active': True,
            'description': '扩容后',
        },
        format='json',
    )
    assert update_resp.status_code == 200
    assert update_resp.data['name'] == f'一教 {room_code}（更新）'

    retrieve_resp = api_client.get(f'/api/v1/resources/rooms/{room_id}/')
    assert retrieve_resp.status_code == 200
    assert retrieve_resp.data['code'] == room_code

    patch_resp = api_client.patch(
        f'/api/v1/resources/rooms/{room_id}/',
        {'is_active': False, 'description': '临时关闭'},
        format='json',
    )
    assert patch_resp.status_code == 200
    assert patch_resp.data['is_active'] is False
    assert patch_resp.data['description'] == '临时关闭'

    delete_resp = api_client.delete(f'/api/v1/resources/rooms/{room_id}/')
    assert delete_resp.status_code == 204

    not_found_resp = api_client.get(f'/api/v1/resources/rooms/{room_id}/')
    assert not_found_resp.status_code == 404


def test_import_room_csv(api_client, manager_user):
    api_client.force_authenticate(user=manager_user)

    room_code = _unique_code('B')

    csv_content = (
        'code,name,building,department,capacity,open_time,close_time,is_overnight,is_active,description\n'
        f'{room_code},二教{room_code},第二教学楼,软件学院,60,08:00,21:00,false,true,白天开放\n'
        ',无效行,第二教学楼,软件学院,60,08:00,21:00,false,true,缺少编码\n'
    )
    upload = SimpleUploadedFile('rooms.csv', csv_content.encode('utf-8'), content_type='text/csv')

    resp = api_client.post('/api/v1/resources/rooms/import_csv/', {'file': upload}, format='multipart')
    assert resp.status_code == 200
    assert resp.data['code'] == 0
    assert resp.data['data']['created'] == 1
    assert resp.data['data']['failed'] == 1
    assert StudyRoom.objects.filter(code=room_code).exists()


def test_room_import_csv_requires_authentication(api_client):
    csv_content = 'code,name\nA-001,测试\n'
    upload = SimpleUploadedFile('rooms.csv', csv_content.encode('utf-8'), content_type='text/csv')
    resp = api_client.post('/api/v1/resources/rooms/import_csv/', {'file': upload}, format='multipart')
    assert resp.status_code == 401


def test_room_api_requires_permission(api_client, no_permission_user):
    api_client.force_authenticate(user=no_permission_user)
    resp = api_client.get('/api/v1/resources/rooms/')
    assert resp.status_code == 403


def test_import_seat_csv(api_client, manager_user):
    api_client.force_authenticate(user=manager_user)
    room_code = _unique_code('C')
    seat_no = f"{room_code}-01"
    room = StudyRoom.objects.create(
        code=room_code,
        name=f'三教{room_code}',
        building='第三教学楼',
        department='电子学院',
        capacity=40,
        open_time='07:00',
        close_time='22:00',
    )

    csv_content = (
        'room_code,seat_no,has_power,is_window,is_active,remark\n'
        f'{room_code},{seat_no},true,true,true,靠窗有电源\n'
    )
    upload = SimpleUploadedFile('seats.csv', csv_content.encode('utf-8'), content_type='text/csv')

    resp = api_client.post('/api/v1/resources/seats/import_csv/', {'file': upload}, format='multipart')
    assert resp.status_code == 200
    assert resp.data['code'] == 0
    assert resp.data['data']['created'] == 1

    seat = Seat.objects.get(room=room, seat_no=seat_no)
    assert seat.has_power is True
    assert seat.is_window is True


def test_seat_crud_retrieve_patch_delete(api_client, manager_user):
    api_client.force_authenticate(user=manager_user)

    room_code = _unique_code('D')
    room = StudyRoom.objects.create(
        code=room_code,
        name=f'四教{room_code}',
        building='第四教学楼',
        department='自动化学院',
        capacity=100,
        open_time='07:00',
        close_time='22:00',
    )
    seat_no = f'{room_code}-11'

    create_resp = api_client.post(
        '/api/v1/resources/seats/',
        {
            'room': room.id,
            'seat_no': seat_no,
            'has_power': True,
            'is_window': False,
            'is_active': True,
            'remark': '新建座位',
        },
        format='json',
    )
    assert create_resp.status_code == 201
    seat_id = create_resp.data['id']

    list_resp = api_client.get('/api/v1/resources/seats/', {'search': seat_no, 'room': room.id})
    assert list_resp.status_code == 200
    assert len(_extract_list(list_resp.data)) == 1

    retrieve_resp = api_client.get(f'/api/v1/resources/seats/{seat_id}/')
    assert retrieve_resp.status_code == 200
    assert retrieve_resp.data['seat_no'] == seat_no

    put_resp = api_client.put(
        f'/api/v1/resources/seats/{seat_id}/',
        {
            'room': room.id,
            'seat_no': seat_no,
            'has_power': False,
            'is_window': True,
            'is_active': True,
            'remark': '全量更新',
        },
        format='json',
    )
    assert put_resp.status_code == 200
    assert put_resp.data['has_power'] is False
    assert put_resp.data['is_window'] is True

    patch_resp = api_client.patch(
        f'/api/v1/resources/seats/{seat_id}/',
        {'is_active': False, 'remark': '停用'},
        format='json',
    )
    assert patch_resp.status_code == 200
    assert patch_resp.data['is_active'] is False
    assert patch_resp.data['remark'] == '停用'

    delete_resp = api_client.delete(f'/api/v1/resources/seats/{seat_id}/')
    assert delete_resp.status_code == 204

    not_found_resp = api_client.get(f'/api/v1/resources/seats/{seat_id}/')
    assert not_found_resp.status_code == 404


def test_seat_import_csv_with_invalid_room_row(api_client, manager_user):
    api_client.force_authenticate(user=manager_user)

    room_code = _unique_code('E')
    seat_no = f'{room_code}-01'
    StudyRoom.objects.create(
        code=room_code,
        name=f'五教{room_code}',
        building='第五教学楼',
        department='数学学院',
        capacity=80,
        open_time='07:00',
        close_time='22:00',
    )

    csv_content = (
        'room_code,seat_no,has_power,is_window,is_active,remark\n'
        f'{room_code},{seat_no},true,true,true,有效\n'
        f'NOT-EXIST,{seat_no}-X,true,false,true,无效房间\n'
    )
    upload = SimpleUploadedFile('seats.csv', csv_content.encode('utf-8'), content_type='text/csv')

    resp = api_client.post('/api/v1/resources/seats/import_csv/', {'file': upload}, format='multipart')
    assert resp.status_code == 200
    assert resp.data['code'] == 0
    assert resp.data['data']['created'] == 1
    assert resp.data['data']['failed'] == 1


def test_seat_api_requires_permission(api_client, no_permission_user):
    api_client.force_authenticate(user=no_permission_user)
    resp = api_client.get('/api/v1/resources/seats/')
    assert resp.status_code == 403


if __name__ == '__main__':
    raise SystemExit(pytest.main([__file__]))