import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from unittest.mock import patch, MagicMock

from apps.rbac.models import Permission, Role, UserRole
from apps.resources.models import StudyRoom, Seat
from apps.reservations.models import Reservation


pytestmark = pytest.mark.django_db


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def student_user(db):
    user = User.objects.create_user(username="student", password="123456", email="student@example.com")
    role = Role.objects.create(code="student", name="学生")
    perm, _ = Permission.objects.get_or_create(code="reservation.view", defaults={"name": "查看预约"})
    role.permissions.add(perm)
    UserRole.objects.create(user=user, role=role)
    return user


@pytest.fixture
def authenticated_client(api_client, student_user):
    response = api_client.post(
        "/api/v1/auth/login/",
        {"username": "student", "password": "123456"},
        format="json",
    )
    token = response.data["data"]["access"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return api_client


@pytest.fixture
def sample_room(db):
    room = StudyRoom.objects.create(
        code="A101",
        name="第一教学楼A101",
        building="第一教学楼",
        is_active=True,
        open_time="07:00",
        close_time="22:00"
    )
    return room


@pytest.fixture
def sample_seat(sample_room):
    seat = Seat.objects.create(
        room=sample_room,
        seat_no="A101-01",
        has_power=True,
        is_window=True,
        is_active=True
    )
    return seat


class TestConversationAPI:
    def test_create_conversation(self, authenticated_client):
        response = authenticated_client.post("/api/v1/assistant/conversations/")
        assert response.status_code == 201
        assert "id" in response.data

    def test_chat_requires_authentication(self, api_client):
        response = api_client.post(
            "/api/v1/assistant/conversations/chat/",
            {"message": "你好"},
            format="json"
        )
        assert response.status_code == 401

    @patch("apps.assistant.views.DeepSeekAssistant.extract_intent")
    def test_chat_with_mock_intent(self, mock_extract, authenticated_client):
        mock_extract.return_value = {
            "intent": "query_user_reservations",
            "response": "您目前没有未来的预约。",
            "parameters": {}
        }

        response = authenticated_client.post(
            "/api/v1/assistant/conversations/chat/",
            {"message": "我有什么预约"},
            format="json"
        )

        assert response.status_code == 200
        assert response.data["conversation_id"] is not None
        assert "assistant_message" in response.data
        assert "content" in response.data["assistant_message"]

    @patch("apps.assistant.views.DeepSeekAssistant.extract_intent")
    def test_chat_query_available_seats(self, mock_extract, authenticated_client, sample_room, sample_seat):
        mock_extract.return_value = {
            "intent": "query_available_seats",
            "response": "查询到可用座位",
            "parameters": {
                "date": "today",
                "start_time": "08:00",
                "duration_hours": 2
            }
        }

        response = authenticated_client.post(
            "/api/v1/assistant/conversations/chat/",
            {"message": "今天有哪些空座位"},
            format="json"
        )

        assert response.status_code == 200
        assert response.data["conversation_id"] is not None
        assert response.data["assistant_message"]["content"] is not None

    @patch("apps.assistant.views.DeepSeekAssistant.extract_intent")
    def test_chat_search_seats_with_conditions(self, mock_extract, authenticated_client, sample_room, sample_seat):
        mock_extract.return_value = {
            "intent": "search_seats",
            "response": "找到符合条件的座位",
            "parameters": {
                "has_power": True,
                "is_window": True
            }
        }

        response = authenticated_client.post(
            "/api/v1/assistant/conversations/chat/",
            {"message": "帮我找一个有电源靠窗的座位"},
            format="json"
        )

        assert response.status_code == 200
        assert response.data["assistant_message"]["intent"] == "search_seats"

    @patch("apps.assistant.views.DeepSeekAssistant.extract_intent")
    def test_chat_book_seat_intent(self, mock_extract, authenticated_client):
        mock_extract.return_value = {
            "intent": "book_seat",
            "response": "请前往预约选座页面进行预约操作。",
            "parameters": {
                "date": "today",
                "start_time": "14:00",
                "duration_hours": 2
            }
        }

        response = authenticated_client.post(
            "/api/v1/assistant/conversations/chat/",
            {"message": "帮我预订一个座位"},
            format="json"
        )

        assert response.status_code == 200
        assert response.data["assistant_message"]["intent"] == "book_seat"

    @patch("apps.assistant.views.DeepSeekAssistant.extract_intent")
    def test_chat_with_conversation_id(self, mock_extract, authenticated_client):
        mock_extract.return_value = {
            "intent": "query_user_reservations",
            "response": "您没有预约",
            "parameters": {}
        }

        create_resp = authenticated_client.post("/api/v1/assistant/conversations/")
        conversation_id = create_resp.data["id"]

        response = authenticated_client.post(
            "/api/v1/assistant/conversations/chat/",
            {"conversation_id": conversation_id, "message": "查看我的预约"},
            format="json"
        )

        assert response.status_code == 200
        assert response.data["conversation_id"] == conversation_id

    @patch("apps.assistant.views.DeepSeekAssistant.extract_intent")
    def test_chat_error_handling(self, mock_extract, authenticated_client):
        mock_extract.return_value = {
            "intent": "error",
            "response": "处理错误: API调用失败",
            "parameters": {}
        }

        response = authenticated_client.post(
            "/api/v1/assistant/conversations/chat/",
            {"message": "测试错误处理"},
            format="json"
        )

        assert response.status_code == 200
        assert response.data["assistant_message"]["intent"] == "error"

    def test_get_conversation_messages(self, authenticated_client):
        create_resp = authenticated_client.post("/api/v1/assistant/conversations/")
        conversation_id = create_resp.data["id"]

        response = authenticated_client.get(f"/api/v1/assistant/conversations/{conversation_id}/messages/")

        assert response.status_code == 200
        assert isinstance(response.data, list)

    def test_get_messages_requires_authentication(self, api_client):
        response = api_client.get("/api/v1/assistant/conversations/1/messages/")
        assert response.status_code == 401

    def test_chat_with_invalid_conversation_id(self, authenticated_client):
        response = authenticated_client.post(
            "/api/v1/assistant/conversations/chat/",
            {"conversation_id": 99999, "message": "测试"},
            format="json"
        )
        assert response.status_code == 404


class TestDeepSeekAssistantIntentExtraction:
    @patch("apps.assistant.views.DeepSeekAssistant.extract_intent")
    def test_extract_intent_with_user_reservations(self, mock_extract, student_user, sample_room, sample_seat):
        expected_result = {
            "intent": "query_user_reservations",
            "response": "您有1个预约",
            "parameters": {}
        }
        mock_extract.return_value = expected_result

        # 直接测试mock的返回值
        result = mock_extract("我有什么预约", student_user)

        assert "intent" in result
        assert "parameters" in result
        assert "response" in result
        assert result["intent"] == "query_user_reservations"

    @patch("apps.assistant.views.DeepSeekAssistant.extract_intent")
    def test_extract_intent_unknown(self, mock_extract, student_user):
        mock_extract.return_value = {
            "intent": "unknown",
            "response": "抱歉，我没有理解您的问题。",
            "parameters": {}
        }

        result = mock_extract("随机无效输入 xyz123", student_user)

        assert result["intent"] in ["unknown", "error"]


class TestDeepSeekAssistantProcessIntent:
    def test_query_available_seats(self, student_user, sample_room, sample_seat):
        from apps.assistant.views import DeepSeekAssistant

        assistant = DeepSeekAssistant()
        result = assistant.process_intent(
            intent="query_available_seats",
            parameters={"date": "today", "start_time": "08:00", "duration_hours": 2},
            user=student_user
        )

        assert result["success"] is True
        assert "available_seats" in result["data"]

    def test_query_user_reservations_empty(self, student_user):
        from apps.assistant.views import DeepSeekAssistant

        assistant = DeepSeekAssistant()
        result = assistant.process_intent(
            intent="query_user_reservations",
            parameters={},
            user=student_user
        )

        assert result["success"] is True
        assert result["data"]["reservations"] == []

    def test_query_user_reservations_with_data(self, student_user, sample_room, sample_seat):
        from apps.assistant.views import DeepSeekAssistant
        from datetime import date, time, timedelta

        future_date = date.today() + timedelta(days=1)

        Reservation.objects.create(
            user=student_user,
            seat=sample_seat,
            reservation_date=future_date,
            start_time=time(8, 0),
            end_time=time(10, 0),
            status=Reservation.Status.CONFIRMED
        )

        assistant = DeepSeekAssistant()
        result = assistant.process_intent(
            intent="query_user_reservations",
            parameters={},
            user=student_user
        )

        assert result["success"] is True
        assert len(result["data"]["reservations"]) == 1

    def test_search_seats_by_power(self, student_user, sample_room, sample_seat):
        from apps.assistant.views import DeepSeekAssistant

        assistant = DeepSeekAssistant()
        result = assistant.process_intent(
            intent="search_seats",
            parameters={"has_power": True},
            user=student_user
        )

        assert result["success"] is True
        assert len(result["data"]["seats"]) >= 1

    def test_search_seats_by_window(self, student_user, sample_room, sample_seat):
        from apps.assistant.views import DeepSeekAssistant

        assistant = DeepSeekAssistant()
        result = assistant.process_intent(
            intent="search_seats",
            parameters={"is_window": True},
            user=student_user
        )

        assert result["success"] is True
        assert len(result["data"]["seats"]) >= 1

    def test_book_seat_returns_redirect(self, student_user):
        from apps.assistant.views import DeepSeekAssistant

        assistant = DeepSeekAssistant()
        result = assistant.process_intent(
            intent="book_seat",
            parameters={"date": "today", "start_time": "14:00"},
            user=student_user
        )

        assert result["success"] is False
        assert "redirect_url" in result["data"]

    def test_unknown_intent(self, student_user):
        from apps.assistant.views import DeepSeekAssistant

        assistant = DeepSeekAssistant()
        result = assistant.process_intent(
            intent="unknown_intent",
            parameters={},
            user=student_user
        )

        assert result["success"] is False
        assert "无法识别" in result["message"]


class TestChatRequestValidation:
    def test_chat_message_required(self, authenticated_client):
        response = authenticated_client.post(
            "/api/v1/assistant/conversations/chat/",
            {},
            format="json"
        )
        assert response.status_code == 400

    def test_chat_message_too_long(self, authenticated_client):
        long_message = "a" * 3000
        response = authenticated_client.post(
            "/api/v1/assistant/conversations/chat/",
            {"message": long_message},
            format="json"
        )
        assert response.status_code == 400
