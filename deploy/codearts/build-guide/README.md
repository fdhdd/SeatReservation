# CodeArts 编译构建步骤说明

本文档记录当前项目在 CodeArts 编译构建任务 `SeatReservation-docker` 中的配置。当前方案使用一条统一构建任务，产出完整项目包 `seatreservation-app.tar.gz`，后续部署任务在服务器上执行 `docker compose up -d --build`。

## 1. 构建任务基本信息

- 构建任务名称：`SeatReservation-docker`
- 构建环境主机类型：`x86服务器`
- 执行主机：`默认资源池`
- 推荐规格：`2U8G`
- 代码下载方式：`分支`
- 克隆深度：`1`
- 子模块自动更新：关闭
- Git LFS：关闭
- 推荐构建分支：`develop`

## 2. 构建步骤

当前构建步骤顺序如下：

1. 构建环境配置
2. 代码下载配置
3. 后端检查与自动化测试
4. 前端检查与自动化测试
5. 项目打包
6. 上传软件包到软件发布库

## 3. 后端检查与自动化测试

步骤类型：`使用 Setuptools 工具构建 Python 项目`

工具版本：`python3.12`

失败后是否继续运行：`否`

命令：

```bash
pip config set global.index-url https://repo.huaweicloud.com/repository/pypi/simple
pip config set global.trusted-host repo.huaweicloud.com

echo "Backend check..."
cd backend
python -m pip install -r requirements.txt
python manage.py check --settings=config.settings.test
python -m pytest -q
cd ..
```

说明：

- 后端依赖来自 `backend/requirements.txt`。
- `manage.py check` 使用 `config.settings.test`，避免依赖本地开发环境变量。
- `pytest` 不通过时构建任务直接失败。

## 4. 前端检查与自动化测试

步骤类型：`使用 Npm 工具管理软件包`

工具版本：`nodejs22`

失败后是否继续运行：`否`

命令：

```bash
export PATH=$PATH:~/.npm-global/bin

npm config set cache /npmcache
npm config set prefix '~/.npm-global'
npm config set registry https://repo.huaweicloud.com/repository/npm/

echo "Frontend check..."
cd frontend
npm install --include=optional --no-audit
npm run test
npm run build
cd ..
```

说明：

- 必须先 `cd frontend`，因为 `package.json` 位于 `frontend/package.json`。
- 当前 Docker 部署方案中，前端生产请求统一使用 `/api/v1`，由 Nginx 反向代理到后端容器。
- 这里执行 `npm run build` 用于构建检查；最终部署时服务器仍会通过 Docker Compose 重新构建前端镜像。

## 5. 项目打包

步骤类型：`执行 shell 命令`

工具版本：`shell4.2.46-git1.8.3-zip6.00` 或同类 shell 工具

失败后是否继续运行：`否`

命令：

```bash
echo "Package app..."
tar --exclude='.git' \
    --exclude='backend/.env' \
    --exclude='backend/.venv' \
    --exclude='backend/.pytest_cache' \
    --exclude='frontend/node_modules' \
    --exclude='frontend/dist' \
    --exclude='deploy/docker/.env' \
    -zcvf seatreservation-app.tar.gz \
    backend \
    frontend \
    deploy/docker \
    .dockerignore
```

打包内容：

- `backend/`
- `frontend/`
- `deploy/docker/`
- `.dockerignore`

排除内容：

- Git 元数据
- 本地后端 `.env`
- 本地 Python 虚拟环境
- pytest 缓存
- 前端依赖和构建产物
- 本地 Docker `.env`

## 6. 上传软件包到软件发布库

步骤类型：`上传软件包到软件发布库`

字段配置：

| 字段 | 值 |
| --- | --- |
| 构建包路径 | `seatreservation-app.tar.gz` |
| 发布版本号 | 可为空，或使用 CodeArts 构建号 |
| 包名 | `seatreservation-app` |
| 自定义上传目录 | 可为空 |
| 制品存储方式 | `平铺结构` |
| 失败后是否继续运行 | `否` |

## 7. 部署阶段衔接

部署任务从软件发布库下载：

```text
seatreservation-app / seatreservation-app.tar.gz
```

部署服务器应提前准备环境文件：

```text
/opt/seatreservation/env/.env
```

部署脚本解压软件包后，将服务器环境文件复制到：

```text
current/deploy/docker/.env
```

然后执行：

```bash
cd current/deploy/docker
docker compose down
docker compose up -d --build
```

外部访问统一走前端 Nginx：

```text
http://服务器IP/
http://服务器IP/api/v1/schema/
```

因此服务器安全组只需要开放 `22` 和 `80`，后端 `8000` 不需要对公网开放。
