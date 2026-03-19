# SeatReservation

自习座位预约系统（课程实践项目）

## 技术栈

- 前端：Vue 3 + Vite + Element Plus + Vue Router + Pinia + Axios
- 后端：Django + Django REST Framework + JWT + Swagger(OpenAPI)
- 数据库：MySQL
- DevOps：Docker + CodeArts Scrum + CI/CD（前后端双流水线）

## 项目结构

```text
SeatReservation/
├─ frontend/                # 前端工程（学生端/管理端Web）
├─ backend/                 # 后端工程（Django API）
├─ docs/                    # 项目文档
│  ├─ requirements/         # 课程要求与DevOps要求
│  ├─ api/                  # OpenAPI与接口规范
│  ├─ testcases/            # 测试用例与覆盖率记录
│  └─ reviews/              # 阶段Review材料
└─ deploy/                  # Docker与CodeArts流水线配置
```

## 开发约定（第一版）

- API 文档以 Swagger/OpenAPI 为单一事实源，并同步到 Apifox。
- Apifox 使用在线拉取 Swagger URL，按 dev/test/prod 环境分组。
- API 版本策略：一期统一 v1。
- 分支模型：`main`（发布）、`develop`（集成）、`feature/*`（故事开发）。
- 合并要求：PR + 评审 + 测试通过 + 覆盖率门禁通过。

## 当前里程碑范围（MVP）

- 管理端 RBAC 与资源档案管理
- 学生端 Web 预约主链路（搜索/预约/签到/取消）
- 违约记录与提醒机制
- 智能问答（一期接入 LLM，优先查询类）
- 双流水线 CI/CD 与测试环境自动部署

## 快速开始（完成初始化后）

统一参考跨平台环境配置文档：

- `docs/environment-setup.md`

该文档覆盖 macOS、Windows、Linux 的本地开发环境初始化（前端 + 后端 + MySQL 依赖 + 常见问题）。

## 文档入口

- 用户故事：`docs/用户故事.md`
- 课程要求：`docs/requirements/实践项目要求(周一班).md`
- DevOps 要求：`docs/requirements/devops.md`
- API 规范：`docs/api/README.md`
- 环境配置：`docs/environment-setup.md`

