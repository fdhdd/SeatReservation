from rest_framework import serializers
from .models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['id', 'role', 'content', 'intent', 'params', 'created_at']
        read_only_fields = ['id', 'created_at', 'intent', 'params']


class ConversationSerializer(serializers.ModelSerializer):
    messages = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = Conversation
        fields = ['id', 'user', 'messages', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class ChatRequestSerializer(serializers.Serializer):
    """聊天请求序列化器"""
    conversation_id = serializers.IntegerField(required=False, allow_null=True)
    message = serializers.CharField(max_length=2000)


class ChatResponseSerializer(serializers.Serializer):
    """聊天响应序列化器"""
    conversation_id = serializers.IntegerField()
    user_message = MessageSerializer()
    assistant_message = MessageSerializer()
    data = serializers.JSONField(required=False)  # 额外的结构化数据
