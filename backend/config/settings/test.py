from .base import *  # noqa

DEBUG = False
ALLOWED_HOSTS = ['testserver', '127.0.0.1', 'localhost']

DATABASES = {
  'default': {
    'ENGINE': 'django.db.backends.sqlite3',
    'NAME': BASE_DIR / 'test.sqlite3',
  }
}

PASSWORD_HASHERS = [
  'django.contrib.auth.hashers.MD5PasswordHasher',
]
