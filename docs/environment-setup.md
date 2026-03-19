# 跨平台环境配置指南

本指南用于小组成员在 macOS、Windows、Linux 上完成前后端本地开发环境初始化。

## 1. 版本基线

### 前端

- Node.js: 20+
- npm: 10+
- 依赖清单来源：`frontend/package.json`

### 后端

- Python: 3.12+
- pip: 24+
- MySQL: 8.x
- 依赖清单来源：`backend/requirements.txt`

## 2. 前端环境初始化

### macOS

```bash
cd frontend
# 如使用 nvm
nvm use || nvm install 20.20.1
npm install
npm run dev
```

### Windows (PowerShell)

```powershell
cd frontend
npm install
npm run dev
```

### Linux

```bash
cd frontend
# 如使用 nvm
nvm use || nvm install 20.20.1
npm install
npm run dev
```

## 3. 后端环境初始化

### macOS

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py check
python manage.py migrate
python manage.py runserver
```

### Windows (PowerShell)

```powershell
cd backend
python3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py check
# 之后配置.env中的MySQL，注意要自己在本地建一个seat_reservation数据库
# DB_NAME=seat_reservation
# DB_USER=root
# DB_PASSWORD= YOUR_ROOT_PASSWORD
python manage.py migrate
python manage.py runserver
```

### Linux

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py check
python manage.py migrate
python manage.py runserver
```

## 4. mysqlclient 依赖说明

`mysqlclient` 需要系统层 MySQL 开发库。

### macOS

```bash
brew install pkg-config mysql-client
export PKG_CONFIG_PATH="/opt/homebrew/opt/mysql-client/lib/pkgconfig"
```

### Ubuntu / Debian

```bash
sudo apt update
sudo apt install -y pkg-config default-libmysqlclient-dev build-essential python3-dev
```

### CentOS / Rocky / AlmaLinux

```bash
sudo dnf install -y pkgconfig mysql-devel gcc python3-devel
```

### Windows

推荐方案：

1. 安装 MySQL Server（或 MySQL Connector/C）
2. 如本地编译失败，使用 Docker 开发环境

## 5. Docker 开发（可选）

```bash
cd deploy/docker
docker compose up --build
```

服务默认端口：

- 前端: 5173
- 后端: 8000
- MySQL: 3306

## 6. 常见问题

### Q1: 前端 `npm` 命令不存在

- 检查 Node 是否安装：`node -v`
- 检查 npm 是否安装：`npm -v`
- 若通过 Homebrew 安装 Node 20，确保 PATH 包含：`/opt/homebrew/opt/node@20/bin`

### Q2: 后端 `mysqlclient` 安装失败

- 先安装系统依赖（见第 4 节）
- 再重新执行：`pip install -r requirements.txt`

### Q3: `python manage.py migrate` 失败

- 检查 `.env` 中 MySQL 连接参数
- 确认 MySQL 服务已启动且数据库已创建
