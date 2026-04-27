# SeatReservation

自习座位预约系统

## 技术栈

- 前端：Vue 3 + Vite + Element Plus + Vue Router + Pinia + Axios
- 后端：Django + Django REST Framework + JWT + Swagger(OpenAPI)
- 数据库：MySQL
- DevOps：Docker Compose + CodeArts Scrum + CI/CD（一键构建与部署）

## 项目结构

```text
SeatReservation/
├─ frontend/                # 前端工程（学生端/管理端Web）
├─ backend/                 # 后端工程（Django API）
├─ docs/                    # 项目文档
│  ├─ requirements/         # 课程要求
│  └─ api/                  # Apifox与接口规范
└─ deploy/                  # Docker与CodeArts流水线配置
```

## 开发约定（第一版）

- API 文档以 Swagger/OpenAPI 为单一源，并同步到 Apifox。
- Apifox 使用在线拉取 Swagger URL，按 dev/test/prod 环境分组。
- API 版本策略：一期统一 v1。
- 分支模型：`master`（发布）、`develop`（集成）、`feature/*`（故事开发）。
- 合并要求：PR + 评审 + 测试通过。

## 快速开始

本项目本地开发优先使用 Docker Compose 一键启动：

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

访问地址：

- 前端：`http://127.0.0.1:5173/`
- 后端 API：`http://127.0.0.1:5173/api/v1/`
- OpenAPI schema：`http://127.0.0.1:5173/api/v1/schema/`

完整环境配置和可选的前后端分开启动方式见：`docs/environment-setup.md`。

## 文档入口

- 用户故事：`docs/user-story.md`
- 课程要求：`docs/course/实践项目要求(周一班).md`
- DevOps 要求：`docs/course/devops.md`
- Apifox同步：`docs/api/apifox-sync.md`
- 环境配置：`docs/environment-setup.md`
