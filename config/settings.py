import json
import os
import re
from ipaddress import ip_address
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent
DEBUG = os.environ.get('DJANGO_DEBUG', '0') == '1'
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', '')
if not SECRET_KEY:
    raise ImproperlyConfigured('DJANGO_SECRET_KEY muhit o‘zgaruvchisi kerak.')
ALLOWED_HOSTS = [host.strip() for host in
    os.environ.get('DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',') if host.strip()]
CSRF_TRUSTED_ORIGINS = [origin.strip() for origin in
    os.environ.get('DJANGO_CSRF_TRUSTED_ORIGINS', '').split(',') if origin.strip()]
INSTALLED_APPS = [
    'django.contrib.auth', 'django.contrib.contenttypes', 'django.contrib.sessions',
    'django.contrib.messages', 'django.contrib.staticfiles', 'django.contrib.postgres', 'cloudflare', 'accounts', 'academics', 'billing', 'gamification', 'portal', 'reporting',
]
MIDDLEWARE = [
    'config.observability.RequestTelemetryMiddleware',
    'accounts.middleware.TrustedProxyMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'accounts.middleware.AccountSecurityMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]
ROOT_URLCONF = 'config.urls'
TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [BASE_DIR / 'templates'], 'APP_DIRS': True,
    'OPTIONS': {'context_processors': [
        'django.template.context_processors.request',
        'django.contrib.auth.context_processors.auth',
        'django.contrib.messages.context_processors.messages',
        'accounts.context_processors.workspace',
    ], 'builtins': ['accounts.templatetags.money', 'accounts.templatetags.paging']},
}]
WSGI_APPLICATION = 'config.wsgi.application'
# 'durable' runs on Cloudflare; 'sqlite' is the same schema for tests and local work (D48).
CLOUDFLARE = os.environ.get('SARHAD_DB') == 'durable'
SQLITE = CLOUDFLARE or os.environ.get('SARHAD_DB') == 'sqlite'
DATABASES = {'default': {
    'ENGINE': 'django.db.backends.postgresql',
    'NAME': os.environ.get('PGDATABASE', 'sarhad'),
    'USER': os.environ.get('PGUSER', 'sarhad'),
    'PASSWORD': os.environ.get('PGPASSWORD', ''),
    'HOST': os.environ.get('PGHOST', '127.0.0.1'),
    'PORT': os.environ.get('PGPORT', '5432'),
    'CONN_MAX_AGE': 0 if DEBUG else 60,
    'CONN_HEALTH_CHECKS': True,
}}
if SQLITE:
    INSTALLED_APPS.remove('django.contrib.postgres')
    MIGRATION_MODULES = {app: f'cloudflare.migrations.{app}' for app in
        ('accounts', 'academics', 'billing', 'gamification', 'portal', 'reporting')}
    DATABASES = {'default': {'ENGINE': 'cloudflare.backends.local',
        'NAME': os.environ.get('SARHAD_SQLITE_PATH', BASE_DIR / '.local' / 'sarhad.sqlite3'),
        # Writers queue one after another, as they do inside one Durable Object.
        'OPTIONS': {'transaction_mode': 'IMMEDIATE', 'timeout': 20},
        'TEST': {'NAME': os.environ.get('SARHAD_SQLITE_TEST_PATH')}}}
    if CLOUDFLARE:
        DATABASES = {'default': {'ENGINE': 'cloudflare.backends.durable', 'NAME': 'durable-object'}}
        MIDDLEWARE.remove('whitenoise.middleware.WhiteNoiseMiddleware')  # static files never reach Django
    SILENCED_SYSTEM_CHECKS = ['models.W047']  # cloudflare/guards.py creates that unique index.
elif sslmode := os.environ.get('PGSSLMODE'):
    if sslmode not in ('disable', 'allow', 'prefer', 'require', 'verify-ca', 'verify-full'):
        raise ImproperlyConfigured('PGSSLMODE qiymati noto‘g‘ri.')
    DATABASES['default']['OPTIONS'] = {'sslmode': sslmode}
try:
    TRUSTED_PROXY_IPS = frozenset(str(ip_address(ip.strip())) for ip in
        os.environ.get('SARHAD_TRUSTED_PROXY_IPS', '').split(',') if ip.strip())
except ValueError:
    raise ImproperlyConfigured('SARHAD_TRUSTED_PROXY_IPS aniq IP manzillardan iborat bo‘lsin.') from None
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
isolated_kind = os.environ.get('SARHAD_ISOLATED_DB_KIND')
RUNTIME_ENVIRONMENT = isolated_kind or ('development' if DEBUG else 'production')
# On in production unless the owner turned it off (D97); '1' turns it on again.
OWNER_MFA_REQUIRED = os.environ.get('SARHAD_OWNER_MFA', '1' if RUNTIME_ENVIRONMENT == 'production' else '0') == '1'
try:
    OWNER_MFA_KEYS = json.loads(os.environ.get('SARHAD_OWNER_MFA_KEYS', '{}'))
except ValueError:
    raise ImproperlyConfigured('SARHAD_OWNER_MFA_KEYS JSON mapping kerak.') from None
if not isinstance(OWNER_MFA_KEYS, dict) or any(
        not isinstance(value, str) or not re.fullmatch(r'[A-Z2-7]{32}', value)
        for value in OWNER_MFA_KEYS.values()):
    raise ImproperlyConfigured('SARHAD_OWNER_MFA_KEYS qiymatlari 32 belgili Base32 bo‘lsin.')
if isolated_kind and (isolated_kind not in ('training', 'bench') or not re.fullmatch(
        r'[A-Za-z_][A-Za-z0-9_]*_' + isolated_kind + r'_[0-9a-f]{12}', DATABASES['default']['NAME'])):
    raise ImproperlyConfigured('Isolated validation database required; configured source database refused.')
# Student bot and Mini App (D42). Without a token the Mini App still works; only Telegram messages are off.
TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
AUTH_USER_MODEL = 'accounts.User'
# D91: on Cloudflare one check holds up everybody, and scrypt takes a third of PBKDF2's time there.
# An old PBKDF2 password still works and is stored again with scrypt at the next login.
PASSWORD_HASHERS = ['django.contrib.auth.hashers.ScryptPasswordHasher', 'django.contrib.auth.hashers.PBKDF2PasswordHasher']
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 8}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]
LANGUAGE_CODE = 'uz'
TIME_ZONE = 'Asia/Tashkent'
USE_I18N = True
USE_TZ = True
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static', BASE_DIR / 'assets']
STATIC_ROOT = Path(os.environ.get('DJANGO_STATIC_ROOT', BASE_DIR / 'staticfiles'))
STORAGES = {'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage' if DEBUG
        else 'django.contrib.staticfiles.storage.ManifestStaticFilesStorage' if CLOUDFLARE
        else 'whitenoise.storage.CompressedManifestStaticFilesStorage'}}
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'dashboard'
LOGOUT_REDIRECT_URL = 'login'
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_SAMESITE = 'Lax'
CSRF_FAILURE_VIEW = 'accounts.views.csrf_failure'
SESSION_COOKIE_AGE = 60 * 60 * 8
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SECURE_SSL_REDIRECT = not DEBUG
SECURE_REDIRECT_EXEMPT = [r'^readyz/$']
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_HSTS_SECONDS = 0 if DEBUG else 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = not DEBUG
SECURE_HSTS_PRELOAD = not DEBUG
X_FRAME_OPTIONS = 'DENY'

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {'security': {'()': 'config.observability.SecurityFormatter'}},
    'handlers': {'telemetry': {'class': 'logging.StreamHandler'},
                 'security': {'class': 'logging.StreamHandler', 'formatter': 'security'},
                 'discard_request': {'class': 'logging.NullHandler'}},
    'loggers': {'sarhad.telemetry': {'handlers': ['telemetry' if os.environ.get('SARHAD_REQUEST_LOG') == '1' else 'discard_request'], 'level': 'INFO', 'propagate': False}},
}
if not DEBUG:
    LOGGING['loggers']['django.request'] = {'handlers': ['discard_request'], 'propagate': False}
    # D38: security events are kept, but only as allowlisted fields (see SecurityFormatter).
    LOGGING['loggers']['django.security'] = {'handlers': ['security'], 'level': 'WARNING', 'propagate': False}
