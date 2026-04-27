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
