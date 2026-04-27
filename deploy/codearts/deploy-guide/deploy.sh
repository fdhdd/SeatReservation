set -e

APP_DIR=/opt/seatreservation
PKG_FILE=/usr/local/seatreservation-app.tar.gz
ENV_FILE=$APP_DIR/env/.env

echo "Check package..."
ls -lh "$PKG_FILE"

echo "Check env file..."
if [ ! -f "$ENV_FILE" ]; then
  echo "Missing env file: $ENV_FILE"
  exit 1
fi

echo "Check Docker..."
docker --version
systemctl is-active docker

echo "Check Docker Compose..."
if command -v docker-compose >/dev/null 2>&1; then
  COMPOSE="docker-compose"
elif docker compose version >/dev/null 2>&1; then
  COMPOSE="docker compose"
else
  echo "Docker Compose is not installed."
  exit 1
fi

$COMPOSE version

echo "Prepare app directory..."
rm -rf "$APP_DIR/current"
mkdir -p "$APP_DIR/current"

echo "Extract package..."
tar -zxf "$PKG_FILE" -C "$APP_DIR/current"

echo "Apply environment file..."
cp "$ENV_FILE" "$APP_DIR/current/deploy/docker/.env"

echo "Deploy with Docker Compose..."
cd "$APP_DIR/current/deploy/docker"

$COMPOSE down || true

echo "Pull base images..."
docker pull mysql:8.4
docker pull python:3.12-slim
docker pull node:20-alpine
docker pull nginx:1.27-alpine

echo "Build images..."
$COMPOSE build --progress=plain

echo "Start services..."
$COMPOSE up -d

echo "Show containers..."
$COMPOSE ps

echo "Wait for frontend..."
for i in $(seq 1 30); do
  if curl -fsS http://127.0.0.1/ >/dev/null; then
    echo "Frontend is ready."
    break
  fi
  echo "Waiting frontend... $i"
  sleep 2
done

echo "Wait for backend API through Nginx..."
for i in $(seq 1 60); do
  if curl -fsS http://127.0.0.1/api/v1/schema/ >/dev/null; then
    echo "Backend API is ready."
    break
  fi
  echo "Waiting backend API... $i"
  $COMPOSE logs --tail=20 backend || true
  sleep 3
done

echo "Final smoke test..."
curl -fsS http://127.0.0.1/
curl -fsS http://127.0.0.1/api/v1/schema/

echo "Recent logs..."
$COMPOSE logs --tail=80

echo "Deploy finished."
