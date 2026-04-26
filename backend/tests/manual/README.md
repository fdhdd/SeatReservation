# Manual API Debug Scripts

This folder stores ad-hoc API debug scripts that are not part of the automated pytest suite.

Rules:
- Do not place these scripts in the backend root directory.
- Script filenames must not start with `test_` to avoid pytest collection.
- Use environment variables for credentials and API keys.

Example:

```powershell
set ASSISTANT_BASE_URL=http://127.0.0.1:8000
set ASSISTANT_USERNAME=student
set ASSISTANT_PASSWORD=123456
python tests/manual/assistant_api_manual.py
```