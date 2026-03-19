# Apifox 同步操作手册

## 目标

将 Django 生成的 OpenAPI 文档自动同步至 Apifox，作为接口协作与测试的统一入口。

## 后端文档端点

- `/api/v1/schema/`：OpenAPI Schema
- `/api/v1/docs/`：Swagger UI
- `/api/v1/redoc/`：ReDoc

## Apifox 配置步骤

1. 新建项目：`SeatReservation-Backend`
2. 导入方式：`OpenAPI/Swagger 在线链接`
3. 环境分组：`dev`、`test`、`prod`
4. 配置在线链接（每个环境一条）：
   - `https://{env-domain}/api/v1/schema/`
5. 开启定时/发布后同步（推荐）

## 变更规范

- 先更新 Serializer/View 的 schema，再提交实现改动。
- PR 中必须说明：新增接口、变更字段、兼容性影响。
- 若存在不兼容改动，需在评审中说明并备案版本升级计划。
