import requests
import json
import sys

API_URL = "http://127.0.0.1:8000/api/v1/auth/login/"
USERNAME = "student"
PASSWORD = "123456"

def test_assistant():
    # 登录获取token
    login_resp = requests.post(API_URL, json={"username": USERNAME, "password": PASSWORD}, timeout=10)
    print('LOGIN STATUS:', login_resp.status_code, file=sys.stderr)
    if login_resp.status_code != 200:
        print('LOGIN FAILED:', login_resp.text, file=sys.stderr)
        return

    login_data = login_resp.json()
    print('LOGIN RESPONSE:', json.dumps(login_data, ensure_ascii=False, indent=2), file=sys.stderr)

    # 获取token - 检查响应结构
    token = login_data.get('data', {}).get('access')
    if not token:
        print('No token found in response', file=sys.stderr)
        return

    print('TOKEN:', token[:20] + '...', file=sys.stderr)
    print('Calling assistant API...', file=sys.stderr)
    sys.stderr.flush()

    # 调用智能助手，设置较长超时
    try:
        chat_resp = requests.post(
            "http://127.0.0.1:8000/api/v1/assistant/conversations/chat/",
            json={"message": "你好"},
            headers={"Authorization": f"Bearer {token}"},
            timeout=60
        )
        print('CHAT STATUS:', chat_resp.status_code, file=sys.stderr)
        response_data = chat_resp.json()
        print('CHAT RESPONSE:', json.dumps(response_data, ensure_ascii=False, indent=2), file=sys.stderr)
    except requests.exceptions.Timeout:
        print('TIMEOUT: Request timed out', file=sys.stderr)
    except Exception as e:
        print('ERROR:', str(e), file=sys.stderr)

if __name__ == '__main__':
    test_assistant()
    print('Done', file=sys.stderr)