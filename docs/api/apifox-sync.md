# Apifox 同步操作手册

## 目标

将 Django 生成的 OpenAPI 文档自动同步至 Apifox，作为接口协作与测试的统一入口。

## 后端文档端点

- `/api/v1/schema/`：OpenAPI Schema
- `/api/v1/docs/`：Swagger UI
- `/api/v1/redoc/`：ReDoc

## Apifox 配置步骤

1. 打开Apifox，点击导入项目
2. 导入方式：`OpenAPI/Swagger`
3. 选择URL导入
4. 配置在线链接：
   - `http://{env-domain}/api/v1/schema/`
   - 本地开发直接使用 `http://127.0.0.1:8000/api/v1/schema/`
5. 开启定时/发布后同步（可选，`项目设置-数据管理-绑定数据源`）

## 变更规范

- 先更新 Serializer/View 的 schema，再提交实现改动。
- PR 中必须说明：新增接口、变更字段、兼容性影响。
- 若存在不兼容改动，需在评审中说明并备案版本升级计划。
