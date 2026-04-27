pip config set global.index-url https://repo.huaweicloud.com/repository/pypi/simple
pip config set global.trusted-host repo.huaweicloud.com

echo "Backend check..."
cd backend
python -m pip install -r requirements.txt
python manage.py check --settings=config.settings.test
python -m pytest -q
cd ..
