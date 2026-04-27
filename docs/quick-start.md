# 快速启动指南

## 推荐启动方式：Docker Compose

首次启动：

```bash
cd deploy/docker
cp .env.local.example .env
docker compose up -d --build
```

Windows PowerShell：

```powershell
cd deploy/docker
Copy-Item .env.local.example .env
docker compose up -d --build
```

后续启动：

```bash
cd deploy/docker
docker compose up -d
```

访问地址：

- 前端：http://127.0.0.1:5173/
- 后端 API：http://127.0.0.1:5173/api/v1/
- OpenAPI schema：http://127.0.0.1:5173/api/v1/schema/

查看状态：

```bash
docker compose ps
```

停止服务：

```bash
docker compose down
```

## 测试账号

默认账号：

| 用户名  | 密码   | 角色   |
| ------- | ------ | ------ |
| admin   | 123456 | 管理员 |
| teacher | 123456 | 教师   |
| student | 123456 | 学生   |

批量样例账号在后端执行 `rbac_setup --with-sample` 后生成。Docker 启动脚本会自动执行数据库迁移和 RBAC 初始化。

## 可选：前后端分开启动

仅在需要前端热更新或后端断点调试时使用。

### 后端

```bash
cd backend
source .venv/bin/activate
python manage.py migrate
python manage.py rbac_setup --with-sample --users 10 --password 123456 --prefix biz
python manage.py runserver
```

后端地址：http://localhost:8000

### 前端

```bash
cd frontend
npm install
npm run dev
```

前端地址：http://localhost:5173

## API 测试说明

Docker Compose 启动后，可直接使用 Apifox 访问：

```text
http://127.0.0.1:5173/api/v1/schema/
```

前后端分开启动时，后端 schema 地址为：

```text
http://localhost:8000/api/v1/schema/
```

## 前端验证路径

1. 使用 `admin / 123456` 登录前端。
2. 进入以下页面验证操作：
   - `/admin/users`
   - `/admin/roles`
   - `/admin/permissions`
3. 验证新增、编辑、删除、权限绑定、重置密码等功能。
