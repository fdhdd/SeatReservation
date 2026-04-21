import requests
import json

API_KEY = "sk-94876237e69746ce976390ca5865dd09"
BASE_URL = "https://api.deepseek.com/v1"
MODEL = "deepseek-chat"

def test_deepseek_api():
    url = f"{BASE_URL}/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": "测试 DeepSeek API 调用"}
        ],
        "temperature": 0.7,
        "max_tokens": 100
    }
    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=15)
        print('STATUS_CODE:', resp.status_code)
        try:
            print(json.dumps(resp.json(), ensure_ascii=False, indent=2))
        except Exception:
            print(resp.text)
    except Exception as e:
        print('ERROR:', str(e))

if __name__ == '__main__':
    test_deepseek_api()
