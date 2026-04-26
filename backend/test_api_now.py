import requests
import json

API_URL = "http://127.0.0.1:8000/api/v1/auth/login/"
USERNAME = "student"
PASSWORD = "123456"

try:
    login_resp = requests.post(API_URL, json={"username": USERNAME, "password": PASSWORD}, timeout=10)
    result = {"login_status": login_resp.status_code}

    if login_resp.status_code == 200:
        login_data = login_resp.json()
        token = login_data.get('data', {}).get('access')
        result["token"] = token[:20] + "..." if token else "None"

        if token:
            chat_resp = requests.post(
                "http://127.0.0.1:8000/api/v1/assistant/conversations/chat/",
                json={"message": "你好"},
                headers={"Authorization": f"Bearer {token}"},
                timeout=60
            )
            result["chat_status"] = chat_resp.status_code
            result["chat_response"] = chat_resp.json()
        else:
            result["error"] = "No token"
    else:
        result["login_error"] = login_resp.text

    with open("test_api_result.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("Test completed, result saved to test_api_result.json")
except Exception as e:
    with open("test_api_result.json", "w", encoding="utf-8") as f:
        json.dump({"error": str(e)}, f, ensure_ascii=False, indent=2)
    print(f"Error: {e}")