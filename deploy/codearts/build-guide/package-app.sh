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
