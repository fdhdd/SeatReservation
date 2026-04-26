import json
import os
import sys
import urllib.error
import urllib.request


def _env(name: str, default: str = "") -> str:
    value = os.getenv(name, default).strip()
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def main() -> int:
    base_url = os.getenv("ASSISTANT_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
    username = _env("ASSISTANT_USERNAME", "student")
    password = _env("ASSISTANT_PASSWORD", "123456")

    login_url = f"{base_url}/api/v1/auth/login/"
    chat_url = f"{base_url}/api/v1/assistant/conversations/chat/"

    try:
        login_req = urllib.request.Request(
            login_url,
            data=json.dumps({"username": username, "password": password}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(login_req, timeout=10) as login_resp:
            login_status = login_resp.getcode()
            login_body = login_resp.read().decode("utf-8")

        print(f"LOGIN STATUS: {login_status}")
        if login_status != 200:
            print(login_body)
            return 1

        login_data = json.loads(login_body)
        token = login_data.get("data", {}).get("access")
        if not token:
            print("No access token in login response")
            print(json.dumps(login_data, ensure_ascii=False, indent=2))
            return 1

        chat_req = urllib.request.Request(
            chat_url,
            data=json.dumps({"message": "你好"}).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}",
            },
            method="POST",
        )

        with urllib.request.urlopen(chat_req, timeout=60) as chat_resp:
            chat_status = chat_resp.getcode()
            chat_body = chat_resp.read().decode("utf-8")

        print(f"CHAT STATUS: {chat_status}")
        try:
            print(json.dumps(json.loads(chat_body), ensure_ascii=False, indent=2))
        except ValueError:
            print(chat_body)
            return 1

        return 0 if chat_status == 200 else 1

    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        print(f"HTTP ERROR: {exc.code}", file=sys.stderr)
        if body:
            print(body, file=sys.stderr)
        return 1

    except urllib.error.URLError as exc:
        print(f"NETWORK ERROR: {exc}", file=sys.stderr)
        return 1

    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
