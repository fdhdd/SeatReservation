# Backend

## 技术栈

- Django 6
- Django REST Framework
- JWT (`djangorestframework-simplejwt`)
- Swagger/OpenAPI (`drf-spectacular`)
- MySQL

完整跨平台环境配置请参考：`../docs/environment-setup.md`。

## 运行步骤

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```

## OpenAPI/Swagger

- Schema: `/api/v1/schema/`
- Swagger UI: `/api/v1/docs/`
- ReDoc: `/api/v1/redoc/`

以上地址将作为 Apifox 的在线拉取入口。

## 测试文件规范

- 自动化测试统一放在 `tests/` 下，由 pytest 收集执行。
- 手工调试脚本统一放在 `tests/manual/` 下，避免污染 backend 根目录。
- 手工脚本文件名不要使用 `test_` 前缀，避免被 pytest 误收集。
