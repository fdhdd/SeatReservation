import json
from datetime import date
from django.db import models
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view

from openai import OpenAI
from httpx import Timeout

from apps.rbac.permissions import check_permission
from apps.reservations.models import Reservation
from apps.resources.models import Seat, StudyRoom

from .models import Conversation, Message
from .serializers import (
    ChatRequestSerializer,
    ChatResponseSerializer,
    ConversationSerializer,
    MessageSerializer,
)


# DeepSeek API配置
DEEPSEEK_API_KEY = "sk-94876237e69746ce976390ca5865dd09"
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
DEEPSEEK_MODEL = "deepseek-chat"


class DeepSeekAssistant:
    """DeepSeek助手封装"""

    def __init__(self, api_key=None, base_url=None, model=None):
        self.api_key = api_key or DEEPSEEK_API_KEY
        self.base_url = base_url or DEEPSEEK_BASE_URL
        self.model = model or DEEPSEEK_MODEL
        timeout = Timeout(30.0, connect=10.0)
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=timeout
        )
    
    def extract_intent(self, user_message, user):
        """使用Qwen提取用户意图和参数"""
        
        # 获取用户的预约和座位信息用于上下文
        today = date.today()
        user_reservations = Reservation.objects.filter(
            user=user,
            reservation_date__gte=today
        ).select_related('seat__room').order_by('reservation_date', 'start_time')
        
        reservations_info = []
        for res in user_reservations[:5]:  # 最近5条
            reservations_info.append({
                'date': res.reservation_date.isoformat(),
                'time': f"{res.start_time}-{res.end_time}",
                'room': res.seat.room.name,
                'seat': res.seat.seat_no,
                'status': res.status,
            })
        
        # 构建Prompt
        prompt = f"""
你是一个座位预约系统的智能助手。用户想要完成以下操作之一：
1. 查询今天/明天/指定日期是否有空座位
2. 查找特定条件的座位（如靠窗、有电源等）
3. 查看用户已经预订的座位
4. 预订座位

用户的消息是："{user_message}"

用户的基本信息：
- 用户名：{user.username}
- 已有预约：
{json.dumps(reservations_info, ensure_ascii=False, indent=2)}

请分析用户的意图，并返回JSON格式的结果。返回的JSON必须包含以下字段：
{{
    "intent": "query_available_seats|query_user_reservations|book_seat|search_seats",
    "parameters": {{
        "date": "YYYY-MM-DD或today/tomorrow",
        "start_time": "HH:MM（整点）",
        "duration_hours": "预约时长（小时）",
        "has_power": true/false/null,
        "is_window": true/false/null,
        "room_code_or_name": "自习室编码或名称",
        "keywords": "搜索关键词"
    }},
    "response": "根据分析对用户的自然语言回复"
}}

请只返回JSON，不要添加其他文本。"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ],
                temperature=0.7,
                max_tokens=1000,
                timeout=30
            )
            
            if response.choices:
                result_text = response.choices[0].message.content
                # 尝试解析JSON
                try:
                    result = json.loads(result_text)
                    return result
                except json.JSONDecodeError:
                    # 如果不是有效JSON，尝试提取JSON部分
                    import re
                    json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
                    if json_match:
                        result = json.loads(json_match.group())
                        return result
                    return {
                        'intent': 'unknown',
                        'response': result_text,
                        'parameters': {}
                    }
            else:
                return {
                    'intent': 'error',
                    'response': 'API无响应',
                    'parameters': {}
                }
        except Exception as e:
            return {
                'intent': 'error',
                'response': f'处理错误: {str(e)}',
                'parameters': {}
            }
    
    def process_intent(self, intent, parameters, user):
        """根据意图和参数执行相应的操作"""
        
        if intent == 'query_available_seats':
            return self._query_available_seats(parameters, user)
        elif intent == 'query_user_reservations':
            return self._query_user_reservations(user)
        elif intent == 'book_seat':
            return self._book_seat(parameters, user)
        elif intent == 'search_seats':
            return self._search_seats(parameters, user)
        else:
            return {
                'success': False,
                'message': '无法识别的意图',
                'data': None
            }
    
    def _query_available_seats(self, parameters, user):
        """查询可用座位"""
        try:
            date_str = parameters.get('date', 'today')
            if date_str == 'today':
                query_date = date.today()
            elif date_str == 'tomorrow':
                from datetime import timedelta
                query_date = date.today() + timedelta(days=1)
            else:
                query_date = date.fromisoformat(date_str)
            
            start_time_str = parameters.get('start_time') or '08:00'
            duration = parameters.get('duration_hours') or 2
            
            # 查询可用座位
            from datetime import datetime, time
            start_time = datetime.strptime(start_time_str, '%H:%M').time()
            from datetime import timedelta as td
            end_time = (datetime.combine(date.today(), start_time) + td(hours=duration)).time()
            
            # 获取当天该时间段没有预约的座位
            booked_seats = Reservation.objects.filter(
                reservation_date=query_date,
                status=Reservation.Status.CONFIRMED,
                start_time__lt=end_time,
                end_time__gt=start_time,
            ).values_list('seat_id', flat=True)
            
            available_seats = Seat.objects.filter(
                is_active=True
            ).exclude(
                id__in=booked_seats
            ).select_related('room')[:10]
            
            seats_info = []
            for seat in available_seats:
                seats_info.append({
                    'seat_no': seat.seat_no,
                    'room': seat.room.name,
                    'room_code': seat.room.code,
                    'has_power': seat.has_power,
                    'is_window': seat.is_window,
                })
            
            message = f"{query_date}日 {start_time_str} 开始，可预约{duration}小时的座位共 {len(seats_info)} 个："
            if seats_info:
                message += '\n' + '\n'.join([
                    f"- {s['room']}({s['room_code']}) {s['seat_no']}{'(有电源)' if s['has_power'] else ''}{'(靠窗)' if s['is_window'] else ''}"
                    for s in seats_info
                ])
            
            return {
                'success': True,
                'message': message,
                'data': {
                    'available_seats': seats_info,
                    'total': len(seats_info),
                    'date': str(query_date),
                    'time': start_time_str,
                    'duration': duration,
                }
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'查询失败: {str(e)}',
                'data': None
            }
    
    def _query_user_reservations(self, user):
        """查询用户的预约"""
        try:
            today = date.today()
            reservations = Reservation.objects.filter(
                user=user,
                reservation_date__gte=today
            ).select_related('seat__room').order_by('reservation_date', 'start_time')
            
            if not reservations:
                return {
                    'success': True,
                    'message': '您目前没有未来的预约。',
                    'data': {'reservations': []}
                }
            
            reservations_info = []
            for res in reservations:
                reservations_info.append({
                    'date': res.reservation_date.isoformat(),
                    'time': f"{res.start_time.strftime('%H:%M')}-{res.end_time.strftime('%H:%M')}",
                    'room': res.seat.room.name,
                    'seat': res.seat.seat_no,
                    'status': res.get_status_display(),
                    'checked_in': res.checked_in_at is not None,
                })
            
            message = f"您有 {len(reservations_info)} 个预约：\n"
            message += '\n'.join([
                f"- {r['date']} {r['time']} {r['room']} {r['seat']} ({r['status']})"
                for r in reservations_info
            ])
            
            return {
                'success': True,
                'message': message,
                'data': {'reservations': reservations_info}
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'查询失败: {str(e)}',
                'data': None
            }
    
    def _search_seats(self, parameters, user):
        """搜索座位"""
        try:
            has_power = parameters.get('has_power')
            is_window = parameters.get('is_window')
            keywords = parameters.get('keywords', '')
            
            seats_query = Seat.objects.filter(is_active=True).select_related('room')
            
            if has_power is not None:
                seats_query = seats_query.filter(has_power=has_power)
            if is_window is not None:
                seats_query = seats_query.filter(is_window=is_window)
            if keywords:
                seats_query = seats_query.filter(
                    models.Q(room__name__icontains=keywords) |
                    models.Q(room__code__icontains=keywords) |
                    models.Q(seat_no__icontains=keywords)
                )
            
            seats = seats_query[:10]
            
            seats_info = []
            for seat in seats:
                seats_info.append({
                    'seat_no': seat.seat_no,
                    'room': seat.room.name,
                    'room_code': seat.room.code,
                    'has_power': seat.has_power,
                    'is_window': seat.is_window,
                })
            
            conditions = []
            if has_power:
                conditions.append('有电源')
            if is_window:
                conditions.append('靠窗')
            
            message = f"符合条件({', '.join(conditions) or '不限'})的座位共 {len(seats_info)} 个："
            if seats_info:
                message += '\n' + '\n'.join([
                    f"- {s['room']}({s['room_code']}) {s['seat_no']}"
                    for s in seats_info
                ])
            
            return {
                'success': True,
                'message': message,
                'data': {
                    'seats': seats_info,
                    'total': len(seats_info),
                }
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'搜索失败: {str(e)}',
                'data': None
            }
    
    def _book_seat(self, parameters, user):
        """预订座位 - 返回预订链接而非直接预订"""
        return {
            'success': False,
            'message': '请前往"预约选座"页面进行预约操作。',
            'data': {
                'redirect_url': '/reservations/select',
                'parameters': parameters,
            }
        }


@extend_schema_view(
    list=extend_schema(tags=['助手'], summary='获取对话列表'),
    retrieve=extend_schema(tags=['助手'], summary='获取对话详情'),
    update=extend_schema(tags=['助手'], summary='更新对话'),
    partial_update=extend_schema(tags=['助手'], summary='部分更新对话'),
    destroy=extend_schema(tags=['助手'], summary='删除对话'),
)
class ConversationViewSet(viewsets.ModelViewSet):
    queryset = Conversation.objects.all()
    serializer_class = ConversationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """只返回当前用户的对话"""
        return Conversation.objects.filter(user=self.request.user)

    @extend_schema(
        tags=['助手'],
        summary='创建新对话',
        request=None,
        responses=ConversationSerializer,
    )
    def create(self, request, *args, **kwargs):
        """创建新对话"""
        conversation = Conversation.objects.create(user=request.user)
        serializer = self.get_serializer(conversation)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @extend_schema(
        tags=['助手'],
        summary='发送聊天消息',
        request=ChatRequestSerializer,
        responses=ChatResponseSerializer,
    )
    @action(detail=False, methods=['post'])
    def chat(self, request):
        """处理聊天请求"""
        serializer = ChatRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user_message_text = serializer.validated_data['message']
        conversation_id = serializer.validated_data.get('conversation_id')

        # 获取或创建对话
        if conversation_id:
            try:
                conversation = Conversation.objects.get(
                    id=conversation_id,
                    user=request.user
                )
            except Conversation.DoesNotExist:
                return Response(
                    {'detail': '对话不存在'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            conversation = Conversation.objects.create(user=request.user)

        # 保存用户消息
        user_msg = Message.objects.create(
            conversation=conversation,
            role=Message.ROLE_USER,
            content=user_message_text,
        )

        # 使用DeepSeek提取意图
        assistant = DeepSeekAssistant()
        intent_result = assistant.extract_intent(user_message_text, request.user)

        intent = intent_result.get('intent', 'unknown')
        parameters = intent_result.get('parameters', {})
        initial_response = intent_result.get('response', '')

        # 根据意图处理
        if intent != 'error':
            action_result = assistant.process_intent(intent, parameters, request.user)
            assistant_message_text = action_result.get('message', initial_response)
            data = action_result.get('data')
        else:
            assistant_message_text = initial_response
            data = None

        # 保存助手消息
        assistant_msg = Message.objects.create(
            conversation=conversation,
            role=Message.ROLE_ASSISTANT,
            content=assistant_message_text,
            intent=intent,
            params=parameters,
        )

        # 序列化响应
        response_serializer = ChatResponseSerializer({
            'conversation_id': conversation.id,
            'user_message': user_msg,
            'assistant_message': assistant_msg,
            'data': data,
        })

        return Response(response_serializer.data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=['助手'],
        summary='获取对话历史',
    )
    @action(detail='pk', methods=['get'])
    def messages(self, request, pk=None):
        """获取对话的消息历史"""
        try:
            conversation = Conversation.objects.get(
                id=pk,
                user=request.user
            )
        except Conversation.DoesNotExist:
            return Response(
                {'detail': '对话不存在'},
                status=status.HTTP_404_NOT_FOUND
            )

        messages = conversation.messages.all()
        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data)


def api_response(data=None, message='ok', code=0, status_code=200):
    return Response({'code': code, 'message': message, 'data': data}, status=status_code)


# 修复 Q 对象导入
from django.db.models import Q
