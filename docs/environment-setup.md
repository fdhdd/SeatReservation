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

## 3. MySQL 安装与数据库初始化

后端默认连接信息见 `backend/.env.example`：

- DB_HOST=127.0.0.1
- DB_PORT=3306
- DB_NAME=seat_reservation

### macOS（Homebrew）

1. 安装 `mysqlclient` 构建依赖与 MySQL

```bash
brew install pkg-config mysql-client mysql
export PKG_CONFIG_PATH="/opt/homebrew/opt/mysql-client/lib/pkgconfig"
```

2. 启动 MySQL 服务

```bash
brew services start mysql
```

3. 创建数据库（首次）

```bash
mysql -uroot -e "CREATE DATABASE IF NOT EXISTS seat_reservation CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

4. 设置 root 密码（后续会用到root password）

```bash
mysql -uroot -e "ALTER USER 'root'@'localhost' IDENTIFIED BY 'YOUR_ROOT_PASSWORD'; FLUSH PRIVILEGES;"
```

### Linux（Ubuntu / Debian）

1. 安装 `mysqlclient` 构建依赖与 MySQL

```bash
sudo apt update
sudo apt install -y pkg-config default-libmysqlclient-dev build-essential python3-dev mysql-server
```

2. 启动并设置开机自启

```bash
sudo systemctl enable --now mysql
```

3. 创建数据库与业务用户（linux上推荐使用user而不是root，后续会用到user和password）

```bash
sudo mysql -e "CREATE DATABASE IF NOT EXISTS seat_reservation CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
sudo mysql -e "CREATE USER IF NOT EXISTS 'seat_app'@'localhost' IDENTIFIED BY 'YOUR_DB_PASSWORD';" # 
sudo mysql -e "GRANT ALL PRIVILEGES ON seat_reservation.* TO 'seat_app'@'localhost'; FLUSH PRIVILEGES;"
```

### Windows

1. 安装 MySQL Server 8.4
2. 创建 `seat_reservation` 数据库
3. 设置root password

### 连通性检查（通用）

```bash
mysql -h127.0.0.1 -P3306 -u<DB_USER> -p -e "USE seat_reservation; SHOW TABLES;"
```

## 4. 后端环境初始化

### macOS

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# 在 `backend/.env` 中配置 `DB_USER/DB_PASSWORD`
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
# 在 `backend/.env` 中配置 `DB_USER/DB_PASSWORD`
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
# 在 `backend/.env` 中配置 `DB_USER/DB_PASSWORD`
python manage.py check
python manage.py migrate
python manage.py runserver
```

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

- 先安装系统依赖（见第 3 节）
- 再重新执行：`pip install -r requirements.txt`

### Q3: `python manage.py migrate` 失败

- 检查 `.env` 中 MySQL 连接参数
- 确认 MySQL 服务已启动且数据库已创建
