# API 文档规范（Swagger -> Apifox）

## 目标

- 后端 Swagger/OpenAPI 作为唯一 API 契约源。
- Apifox 通过在线 URL 拉取，不手工维护两份接口定义。
- 按 `dev` / `test` / `prod` 环境分组管理。
- API 版本一期统一 `v1`。

## Swagger 地址约定

- 开发环境：`https://{dev-domain}/api/v1/schema/`
- 测试环境：`https://{test-domain}/api/v1/schema/`
- 生产环境：`https://{prod-domain}/api/v1/schema/`

## Apifox 同步策略

1. 在 Apifox 中创建项目：`SeatReservation-Backend`。
2. 创建三套环境：`dev`、`test`、`prod`。
3. 为每个环境配置在线 OpenAPI URL。
4. 每次后端发布后自动触发同步（由流水线完成）。

## 变更治理

- 所有 API 变更先更新 OpenAPI，再改实现。
- 非兼容变更需升级版本（本阶段不启用 v2，仅评审备案）。
- 错误码、分页、时间格式统一：
  - 时间：ISO-8601（UTC 或带时区）
  - 分页：`page`、`page_size`、`total`
  - 统一响应体：`code`、`message`、`data`

## 一期优先 API 主题

- 认证与令牌续期
- 用户与角色关系管理
- 角色权限管理（RBAC）
- 院系/自习室/座位及属性管理
- 座位可用性查询
- 预约创建/取消/查询
- 签到与超时释放
- 违约记录
- 提醒设置与提醒记录
- 智能问答查询接口
- 审计日志查询
