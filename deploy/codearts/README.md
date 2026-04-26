# CodeArts 双流水线说明

## 重要说明（CodeArts 路径要求）

CodeArts 流水线文件统一放在仓库内 `.codearts/workflow/` 下：

- 后端流水线：`.codearts/workflow/codearts-pipeline.yml`
- 前端流水线：`.codearts/workflow/codearts-pipeline-frontend.yml`

本目录下的 `backend-ci.yml`、`frontend-ci.yml` 作为模板参考保留。建议在 CodeArts 中分别创建两条流水线，并分别绑定上述两个文件。

## 流水线拆分

- `frontend-ci-cd`
- `backend-ci-cd`

## 前端流水线建议

1. 安装依赖
2. 代码检查（lint + typecheck）
3. 单元/组件测试 + 覆盖率
4. 构建产物
5. 部署测试环境
6. 冒烟测试
7. 人工审批 -> 生产部署

## 后端流水线建议

1. 安装依赖
2. 代码检查
3. 单元测试 + 接口测试 + 覆盖率
4. 构建镜像
5. 部署测试环境
6. 接口冒烟/回归
7. 人工审批 -> 生产部署

## 门禁

- 测试失败阻断
- 覆盖率不达标阻断
- 构建失败阻断
- 测试环境冒烟失败阻断

## 依赖版本快照（2026-03-19）

以下版本仅用于记录当前工程依赖状态，便于在 CodeArts 构建任务中对齐环境。

### 前端依赖

- Node.js: 20.20.1（本地推荐）
- npm: 10.8.2（本地当前）
- vue: ^3.5.30
- vue-router: ^5.0.3
- pinia: ^3.0.4
- element-plus: ^2.13.5
- axios: ^1.13.6
- vite: ^8.0.1
- vitest: ^4.1.0

### 后端依赖

- Python: 3.12+
- Django: 6.0.3
- djangorestframework: 3.17.0
- djangorestframework-simplejwt: 5.5.1
- drf-spectacular: 0.29.0
- django-cors-headers: 4.9.0
- python-dotenv: 1.2.2
- mysqlclient: 2.2.8

### Docker 基础镜像

- 后端：`python:3.12-slim`
- 前端构建：`node:20-alpine`
- 前端运行：`nginx:1.27-alpine`
- 数据库：`mysql:8.4`
