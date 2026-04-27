# CodeArts 自动部署指南

本文档记录当前项目在 CodeArts 部署任务中的实际配置。当前已验证的方案是：

```text
CodeArts 构建任务产出 seatreservation-app.tar.gz
  -> 部署任务下载发布包到服务器
  -> 服务器复制自己的 /opt/seatreservation/env/.env
  -> docker-compose build
  -> docker-compose up -d
  -> 通过 Nginx 访问前端和 /api/ 反向代理
```

部署任务不使用 CodeArts 的“执行 Docker 命令”和“创建并启动容器”步骤，统一用“执行 shell 命令”调用 `docker-compose`。

## 1. 部署任务结构

部署任务名称示例：

- develop 环境：`develop-docker`
- product 环境：`product-docker`

推荐部署步骤：

1. 选择部署来源
2. 执行 shell 命令

不建议在每次部署里启用“安装 Docker”步骤。Docker 和 Docker Compose 应提前在服务器上安装好，否则 CodeArts 可能反复重装 Docker，影响镜像源和 Compose 配置。

## 2. 选择部署来源

配置项：

| 字段 | 值 |
| --- | --- |
| 选择源类型 | `构建任务` |
| 环境 | `${host_group}` |
| 构建任务 | `SeatReservation-docker` |
| 制品过滤方式 | `构建分支` |
| 选择分支 | `develop` |
| 下载到主机的部署目录 | `/usr/local` |

部署来源步骤会把构建产物下载到：

```text
/usr/local/seatreservation-app.tar.gz
```

## 3. 服务器前置准备

每台服务器只需要准备一次。

### 3.1 安装 Docker

CentOS 8 示例：

```bash
sudo yum install -y yum-utils device-mapper-persistent-data lvm2
sudo yum-config-manager --add-repo https://mirrors.aliyun.com/docker-ce/linux/centos/docker-ce.repo
sudo yum makecache
sudo yum install -y docker-ce docker-ce-cli containerd.io
sudo systemctl enable docker
sudo systemctl start docker
docker --version
```

### 3.2 配置 Docker 镜像加速

```bash
sudo mkdir -p /etc/docker
sudo tee /etc/docker/daemon.json > /dev/null <<'EOF'
{
  "builder": {
    "gc": {
      "defaultKeepStorage": "20GB",
      "enabled": true
    }
  },
  "experimental": false,
  "registry-mirrors": [
    "https://docker.m.daocloud.io"
  ]
}
EOF

sudo systemctl daemon-reload
sudo systemctl restart docker
docker info | grep -A 10 "Registry Mirrors"
```

### 3.3 安装 Docker Compose

当前服务器使用 standalone `docker-compose`：

```bash
sudo curl -L "https://github.com/docker/compose/releases/download/v2.29.7/docker-compose-linux-x86_64" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
docker-compose version
```

如果服务器无法直接访问 GitHub，可以先在本地下载后上传到服务器：

```bash
scp docker-compose-linux-x86_64 root@服务器IP:/usr/local/bin/docker-compose
ssh root@服务器IP "chmod +x /usr/local/bin/docker-compose && docker-compose version"
```

### 3.4 预拉基础镜像

```bash
docker pull mysql:8.4
docker pull python:3.12-slim
docker pull node:20-alpine
docker pull nginx:1.27-alpine
```

## 4. 服务器环境变量

每台服务器维护自己的环境文件：

```text
/opt/seatreservation/env/.env
```

develop 服务器示例：

```env
DJANGO_SECRET_KEY=replace-with-develop-secret
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=develop服务器IP,localhost,127.0.0.1

DB_NAME=seat_reservation
DB_USER=root
DB_PASSWORD=develop数据库密码
DB_HOST=mysql
DB_PORT=3306

CORS_ALLOWED_ORIGINS=http://develop服务器IP
CORS_ALLOW_ALL_ORIGINS=False

VITE_API_BASE_URL=/api/v1
FRONTEND_PORT=80

JWT_ACCESS_MINUTES=60
JWT_REFRESH_DAYS=7
```

product 服务器同理，将 IP、数据库密码和 `DJANGO_SECRET_KEY` 替换为生产环境值。

创建和授权：

```bash
sudo mkdir -p /opt/seatreservation/env
sudo vi /opt/seatreservation/env/.env
sudo chmod 600 /opt/seatreservation/env/.env
```

## 5. 执行 Shell 命令

CodeArts “执行 shell 命令”步骤使用 [deploy.sh](./deploy.sh) 中的脚本内容。

关键点：

- 使用 `/usr/local/seatreservation-app.tar.gz` 作为发布包。
- 解压到 `/opt/seatreservation/current`。
- 将服务器私有配置 `/opt/seatreservation/env/.env` 复制到 `current/deploy/docker/.env`。
- 通过 `docker-compose build --progress=plain` 构建镜像。
- 通过 `docker-compose up -d` 启动容器。
- 冒烟测试使用重试机制，等待后端迁移、RBAC 初始化和 Gunicorn 启动完成。

## 6. 访问地址

部署成功后：

```text
http://服务器IP/
http://服务器IP/api/v1/schema/
```

因为前端 Nginx 已经配置反向代理：

```text
/api/ -> backend:8000/api/
```

所以公网只需要开放：

```text
22
80
```

不建议公网开放：

```text
3306
8000
```

## 7. 常见问题

### Docker Compose 不存在

日志表现：

```text
docker: 'compose' is not a docker command
docker-compose: command not found
```

处理：按第 3.3 节安装 standalone `docker-compose`。

### 拉取 Docker Hub 镜像超时

日志表现：

```text
Get https://registry-1.docker.io/v2/: Client.Timeout exceeded
```

处理：按第 3.2 节配置 Docker 镜像加速，并预拉基础镜像。

### apt 或 pip 下载很慢

已在 Dockerfile 中配置：

- Debian apt：华为云 Debian 源
- Python pip：华为云 PyPI 源
- npm：华为云 npm 源

如果部署包仍然访问默认源，说明 CodeArts 部署使用的不是最新构建产物，需要重新执行构建任务。

### 冒烟测试 502

日志表现：

```text
curl: (22) The requested URL returned error: 502 Bad Gateway
```

原因通常是前端 Nginx 已启动，但后端还在执行迁移或初始化，尚未监听 `8000`。

处理：部署脚本已使用重试等待逻辑，不要只用固定 `sleep 10`。
