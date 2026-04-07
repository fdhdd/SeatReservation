# 测试驱动开发（TDD）指南

## 1. 目标

本文档用于约定本项目后端在敏捷迭代中的测试驱动开发方式，确保：

- 需求实现可验证、可回归。
- 重构不破坏既有行为。
- 缺陷可被测试快速定位并防止复发。

## 2. 测试分层策略

优先级从高到低：

1. 单元测试（主力）
2. 集成测试（关键链路）
3. 端到端流程（少量）

## 5. 本项目测试目录约定

### 后端

- 测试根目录：backend/tests
- 文件命名：test_\*.py
- pytest 配置：backend/pytest.ini

### 集成

- 测试根目录：integration_test
- 文件命名：test_\*.sh, test_\*ps1
- 可选，也可以直接手动测试

测试文件命名建议按模块拆分：

- test_accounts_*.py：认证相关
- test_rbac_*.py：角色权限相关
- test_resources_*.py：资源档案相关
- test_reservations_*.py：预约主链路相关

## 6. 用例设计规则

每个用例应满足：

- 只验证一个清晰行为。
- 测试名表达 Given-When-Then 语义。
- 同时覆盖成功路径与失败路径。
- 对权限和边界值进行显式断言。

## 7. 开发与运行命令

在 backend 目录执行，且必须使用项目虚拟环境：

```bash
source .venv/bin/activate
python -m pytest -q
python -m pytest tests/test_accounts_views.py -q
python -m pytest tests/test_rbac_permissions.py -q
```

覆盖率检查：

```bash
python -m pytest --maxfail=1 --disable-warnings
```

## 8. 敏捷迭代落地要求

每个 Story/任务在开发时需要同时提交：

1. 业务代码。
2. 对应测试代码。
3. 自测结果（本地 pytest 通过）。

PR 门禁建议：

- 所有测试必须通过。
- 新增关键逻辑必须有新增测试。
- 修复线上问题必须包含回归测试。
