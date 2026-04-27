# 跨平台环境配置指南

本项目本地开发优先使用 Docker Compose 一键启动完整环境。前端、后端和 MySQL 会一起启动，适合新成员初始化、联调和 Review 演示。

前后端分开启动仍然支持，但作为可选开发方式，适合只调试某一端或需要热更新时使用。

## 1. 推荐方式：Docker Compose 一键启动

### 环境要求

- Docker Desktop / Docker Engine
- Docker Compose v2

检查版本：

```bash
docker --version
docker compose version
```

### 首次启动

进入 Docker 部署目录：

```bash
cd deploy/docker
```

复制本地开发环境变量模板。

macOS / Linux：

```bash
cp .env.local.example .env
```

Windows PowerShell：

```powershell
Copy-Item .env.local.example .env
```

启动完整项目：

```bash
docker compose up -d --build
```

访问地址：

- 前端：http://127.0.0.1:5173/
- 后端 API：http://127.0.0.1:5173/api/v1/
- OpenAPI schema：http://127.0.0.1:5173/api/v1/schema/

说明：

- 前端由 Nginx 托管。
- `/api/` 由前端容器内的 Nginx 反向代理到后端容器。
- 本地 Docker 环境不需要单独安装 MySQL、Node.js 或 Python 依赖。
- `deploy/docker/.env` 是本地私有配置，已被 `.gitignore` 忽略。

### 常用命令

查看容器状态：

```bash
docker compose ps
```

查看日志：

```bash
docker compose logs -f
```

重新构建并启动：

```bash
docker compose up -d --build
```

停止服务：

```bash
docker compose down
```

清理容器和数据库卷：

```bash
docker compose down -v
```

注意：`down -v` 会删除 MySQL 数据卷，仅在需要重置本地数据时使用。

## 2. Docker 环境变量

本地 Docker 开发使用：

```text
deploy/docker/.env
```

模板文件：

```text
deploy/docker/.env.local.example
```

关键变量：

```env
DJANGO_DEBUG=True
DB_HOST=mysql
DB_PASSWORD=123456
VITE_API_BASE_URL=/api/v1
FRONTEND_PORT=5173
```

服务器部署不要直接使用本地 `.env`。服务器应基于：

```text
deploy/docker/.env.example
```

为 Test / Prod 分别准备独立配置。

## 3. 可选方式：前后端分开启动

只有在需要单独调试前端热更新、后端断点调试，或不想使用 Docker 时才建议使用本节方式。

### 版本基线

前端：

- Node.js: 20+
- npm: 10+
- 依赖清单来源：`frontend/package.json`

后端：

- Python: 3.12+
- pip: 24+
- MySQL: 8.x
- 依赖清单来源：`backend/requirements.txt`

### 前端单独启动

macOS / Linux：

```bash
cd frontend
npm install
npm run dev
```

Windows PowerShell：

```powershell
cd frontend
npm install
npm run dev
```

前端开发服务器默认地址：

```text
http://localhost:5173
```

单独启动前端时，`frontend/.env.development` 默认连接：

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

因此后端需要在本机 `8000` 端口运行。

### MySQL 安装与数据库初始化

后端默认连接信息见 `backend/.env.example`：

- DB_HOST=127.0.0.1
- DB_PORT=3306
- DB_NAME=seat_reservation

macOS（Homebrew）：

```bash
brew install pkg-config mysql-client mysql
export PKG_CONFIG_PATH="/opt/homebrew/opt/mysql-client/lib/pkgconfig"
brew services start mysql
mysql -uroot -e "CREATE DATABASE IF NOT EXISTS seat_reservation CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
mysql -uroot -e "ALTER USER 'root'@'localhost' IDENTIFIED BY 'YOUR_ROOT_PASSWORD'; FLUSH PRIVILEGES;"
```

Linux（Ubuntu / Debian）：

```bash
sudo apt update
sudo apt install -y pkg-config default-libmysqlclient-dev build-essential python3-dev mysql-server
sudo systemctl enable --now mysql
sudo mysql -e "CREATE DATABASE IF NOT EXISTS seat_reservation CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
sudo mysql -e "CREATE USER IF NOT EXISTS 'seat_app'@'localhost' IDENTIFIED BY 'YOUR_DB_PASSWORD';"
sudo mysql -e "GRANT ALL PRIVILEGES ON seat_reservation.* TO 'seat_app'@'localhost'; FLUSH PRIVILEGES;"
```

Windows：

1. 安装 MySQL Server 8.4。
2. 创建 `seat_reservation` 数据库。
3. 设置 root password。

连通性检查：

```bash
mysql -h127.0.0.1 -P3306 -u<DB_USER> -p -e "USE seat_reservation; SHOW TABLES;"
```

### 后端单独启动

macOS / Linux：

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# 在 backend/.env 中配置 DB_USER/DB_PASSWORD/DB_HOST
python manage.py check
python manage.py migrate
python manage.py rbac_setup --with-sample --users 10 --password 123456 --prefix biz
python manage.py runserver
```

Windows PowerShell：

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# 在 backend/.env 中配置 DB_USER/DB_PASSWORD/DB_HOST
python manage.py check
python manage.py migrate
python manage.py rbac_setup --with-sample --users 10 --password 123456 --prefix biz
python manage.py runserver
```

后端默认地址：

```text
http://localhost:8000
```

## 4. 常见问题

### Q1: Docker 启动后访问 `localhost` 超时

优先使用：

```text
http://127.0.0.1:5173/
```

部分 Windows + Docker Desktop 环境下，`127.0.0.1` 比 `localhost` 更稳定。

### Q2: Docker 提示 `.env` 不存在

确认已在 `deploy/docker` 下执行：

```bash
cp .env.local.example .env
```

Windows PowerShell：

```powershell
Copy-Item .env.local.example .env
```

### Q3: 前端请求 API 失败

Docker Compose 模式下，前端 API 地址应为：

```env
VITE_API_BASE_URL=/api/v1
```

请求会由 Nginx 反向代理到后端容器，不需要暴露后端公网地址。

### Q4: 前后端分开启动时 `mysqlclient` 安装失败

先安装系统依赖，再重新执行：

```bash
pip install -r requirements.txt
```

依赖安装命令见第 3 节的 MySQL 初始化说明。

### Q5: 前后端分开启动时 `python manage.py migrate` 失败

- 检查 `backend/.env` 中 MySQL 连接参数。
- 确认 MySQL 服务已启动且数据库已创建。
