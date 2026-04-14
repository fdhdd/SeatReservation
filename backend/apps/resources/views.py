import csv
from datetime import datetime
from io import StringIO

from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.rbac.permissions import check_permission
from .models import StudyRoom, Seat
from .serializers import StudyRoomSerializer, SeatSerializer


def api_response(data=None, message='ok', code=0, status_code=200):
    return Response({'code': code, 'message': message, 'data': data}, status=status_code)


def _safe_bool(value, default=False):
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    normalized = str(value).strip().lower()
    if normalized in {'1', 'true', 'yes', 'y', 'on', '是'}:
        return True
    if normalized in {'0', 'false', 'no', 'n', 'off', '否'}:
        return False
    return default


def _safe_int(value, default=0):
    if value in (None, ''):
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _safe_time(value, default):
    if not value:
        return default
    try:
        return datetime.strptime(str(value).strip(), '%H:%M').time()
    except ValueError:
        return default


def _read_csv_rows(uploaded_file):
    raw = uploaded_file.read()
    for encoding in ('utf-8-sig', 'utf-8', 'gbk'):
        try:
            text = raw.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError('CSV 文件编码不支持，请使用 UTF-8 或 GBK')

    reader = csv.DictReader(StringIO(text))
    if not reader.fieldnames:
        raise ValueError('CSV 文件缺少表头')
    return list(reader)


class StudyRoomViewSet(viewsets.ModelViewSet):
    queryset = StudyRoom.objects.all().order_by('-created_at')
    serializer_class = StudyRoomSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['is_active', 'is_overnight', 'department']
    search_fields = ['code', 'name', 'building', 'department']
    ordering_fields = ['id', 'created_at', 'updated_at', 'capacity']
    ordering = ['-created_at']

    @extend_schema(tags=['资源管理'], summary='获取自习室列表')
    @check_permission('room.manage')
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(tags=['资源管理'], summary='创建自习室')
    @check_permission('room.manage')
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @extend_schema(tags=['资源管理'], summary='更新自习室')
    @check_permission('room.manage')
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @extend_schema(tags=['资源管理'], summary='部分更新自习室')
    @check_permission('room.manage')
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    @extend_schema(tags=['资源管理'], summary='获取自习室详情')
    @check_permission('room.manage')
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @extend_schema(tags=['资源管理'], summary='删除自习室')
    @check_permission('room.manage')
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

    @extend_schema(tags=['资源管理'], summary='通过 CSV 导入自习室')
    @action(detail=False, methods=['post'])
    @check_permission('room.manage')
    def import_csv(self, request):
        uploaded_file = request.FILES.get('file')
        if not uploaded_file:
            return api_response(code=1, message='请上传 CSV 文件', status_code=status.HTTP_400_BAD_REQUEST)

        try:
            rows = _read_csv_rows(uploaded_file)
        except ValueError as exc:
            return api_response(code=1, message=str(exc), status_code=status.HTTP_400_BAD_REQUEST)

        created_count = 0
        updated_count = 0
        failed_rows = []

        for index, row in enumerate(rows, start=2):
            code = (row.get('code') or row.get('编码') or '').strip()
            name = (row.get('name') or row.get('名称') or '').strip()

            if not code or not name:
                failed_rows.append({'row': index, 'reason': 'code/name 不能为空'})
                continue

            defaults = {
                'name': name,
                'building': (row.get('building') or row.get('楼宇') or '').strip(),
                'department': (row.get('department') or row.get('院系') or '').strip(),
                'capacity': _safe_int(row.get('capacity') or row.get('容量'), 0),
                'open_time': _safe_time(row.get('open_time') or row.get('开放时间'), datetime.strptime('07:00', '%H:%M').time()),
                'close_time': _safe_time(row.get('close_time') or row.get('关闭时间'), datetime.strptime('22:00', '%H:%M').time()),
                'is_overnight': _safe_bool(row.get('is_overnight') or row.get('是否通宵'), False),
                'is_active': _safe_bool(row.get('is_active') or row.get('是否启用'), True),
                'description': (row.get('description') or row.get('备注') or '').strip(),
            }

            _, created = StudyRoom.objects.update_or_create(code=code, defaults=defaults)
            if created:
                created_count += 1
            else:
                updated_count += 1

        return api_response(
            data={
                'created': created_count,
                'updated': updated_count,
                'failed': len(failed_rows),
                'failed_rows': failed_rows,
            },
            message='自习室导入完成',
        )


class SeatViewSet(viewsets.ModelViewSet):
    queryset = Seat.objects.select_related('room').all().order_by('-created_at')
    serializer_class = SeatSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['is_active', 'has_power', 'is_window', 'room']
    search_fields = ['seat_no', 'room__code', 'room__name']
    ordering_fields = ['id', 'created_at', 'updated_at', 'seat_no']
    ordering = ['-created_at']

    @extend_schema(tags=['资源管理'], summary='获取座位列表')
    @check_permission('seat.manage')
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(tags=['资源管理'], summary='创建座位')
    @check_permission('seat.manage')
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @extend_schema(tags=['资源管理'], summary='更新座位')
    @check_permission('seat.manage')
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @extend_schema(tags=['资源管理'], summary='部分更新座位')
    @check_permission('seat.manage')
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    @extend_schema(tags=['资源管理'], summary='获取座位详情')
    @check_permission('seat.manage')
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @extend_schema(tags=['资源管理'], summary='删除座位')
    @check_permission('seat.manage')
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

    @extend_schema(tags=['资源管理'], summary='通过 CSV 导入座位')
    @action(detail=False, methods=['post'])
    @check_permission('seat.manage')
    def import_csv(self, request):
        uploaded_file = request.FILES.get('file')
        if not uploaded_file:
            return api_response(code=1, message='请上传 CSV 文件', status_code=status.HTTP_400_BAD_REQUEST)

        try:
            rows = _read_csv_rows(uploaded_file)
        except ValueError as exc:
            return api_response(code=1, message=str(exc), status_code=status.HTTP_400_BAD_REQUEST)

        created_count = 0
        updated_count = 0
        failed_rows = []

        for index, row in enumerate(rows, start=2):
            room_code = (row.get('room_code') or row.get('自习室编码') or '').strip()
            seat_no = (row.get('seat_no') or row.get('座位编号') or '').strip()

            if not room_code or not seat_no:
                failed_rows.append({'row': index, 'reason': 'room_code/seat_no 不能为空'})
                continue

            room = StudyRoom.objects.filter(code=room_code).first()
            if not room:
                failed_rows.append({'row': index, 'reason': f'自习室不存在: {room_code}'})
                continue

            defaults = {
                'has_power': _safe_bool(row.get('has_power') or row.get('有无电源'), False),
                'is_window': _safe_bool(row.get('is_window') or row.get('是否靠窗'), False),
                'is_active': _safe_bool(row.get('is_active') or row.get('是否启用'), True),
                'remark': (row.get('remark') or row.get('备注') or '').strip(),
            }

            _, created = Seat.objects.update_or_create(room=room, seat_no=seat_no, defaults=defaults)
            if created:
                created_count += 1
            else:
                updated_count += 1

        return api_response(
            data={
                'created': created_count,
                'updated': updated_count,
                'failed': len(failed_rows),
                'failed_rows': failed_rows,
            },
            message='座位导入完成',
        )