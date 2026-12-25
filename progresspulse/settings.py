"""
Настройки Django для проекта progresspulse.

Содержит конфигурацию приложения, базы данных, статических файлов,
шаблонов и аутентификации. Основные настройки загружаются из .env.
"""

import logging
import os
import sys
from datetime import timedelta
from pathlib import Path

from decouple import Csv, config

# Определяем, запущены ли тесты
TESTING = "test" in sys.argv or "pytest" in sys.modules

# ============================================
# ОСНОВНЫЕ НАСТРОЙКИ ПРОЕКТА
# ============================================

BASE_DIR = Path(__file__).resolve().parent.parent

LOGS_DIR = BASE_DIR / "logs"
LOGS_DIR.mkdir(exist_ok=True)

# Настройки загружаются из .env файла для безопасности
SECRET_KEY = config("SECRET_KEY")
DEBUG = config("DEBUG", default=False, cast=bool)
# Флаг для нагрузочного тестирования: отключает лимиты запросов.
# Не включать в продакшене.
LOAD_TESTING = config("LOAD_TESTING", default=False, cast=bool)
if LOAD_TESTING:
    logging.getLogger("django").warning(
        "LOAD_TESTING включён: ограничения частоты запросов отключены. "
        "Такая конфигурация не должна работать в продакшене."
    )
ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="localhost").split(",")
CSRF_TRUSTED_ORIGINS = config("CSRF_TRUSTED_ORIGINS", default="", cast=Csv())
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ============================================
# УСТАНОВЛЕННЫЕ ПРИЛОЖЕНИЯ
# ============================================

INSTALLED_APPS = [
    "workouts",  # Основное приложение проекта
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "drf_spectacular",
    "rest_framework",
]

# ============================================
# НАСТРОЙКИ ДЛЯ DRF
# ============================================

REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
        "rest_framework.authentication.SessionAuthentication",  # для браузера
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 10,
    "DEFAULT_THROTTLE_CLASSES": (
        []
        if TESTING or LOAD_TESTING
        else [
            "rest_framework.throttling.AnonRateThrottle",
            "rest_framework.throttling.UserRateThrottle",
        ]
    ),
    "DEFAULT_THROTTLE_RATES": {"anon": "20/min", "user": "100/min", "token": "5/min"},
    "NUM_PROXIES": 1,
}

SPECTACULAR_SETTINGS = {
    "TITLE": "ProgressPulse API",
    "DESCRIPTION": "API для трекинга тренировок с умной прогрессией нагрузки",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}

# ============================================
# МИДЛВАРЫ
# ============================================

MIDDLEWARE = [
    "workouts.middleware.RealIPMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "workouts.middleware.RedisStatusMiddleware",
]

# ============================================
# МАРШРУТИЗАЦИЯ И ШАБЛОНЫ
# ============================================

ROOT_URLCONF = "progresspulse.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [os.path.join(BASE_DIR, "templates")],  # Используем корневую папку templates вместо папок приложений
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "progresspulse.wsgi.application"

# ============================================
# НАСТРОЙКИ БАЗЫ ДАННЫХ
# ============================================

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": config("DB_NAME"),
        "USER": config("DB_USER"),
        "PASSWORD": config("DB_PASSWORD"),
        "HOST": config("DB_HOST", default="localhost"),
        "PORT": config("DB_PORT", default="5432"),
        "CONN_MAX_AGE": config("CONN_MAX_AGE", default=60, cast=int),
    }
}

# ============================================
# ВАЛИДАЦИЯ ПАРОЛЯ
# ============================================

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# ============================================
# ЛОКАЛИЗАЦИЯ
# ============================================

# Русский язык для интерфейса пользователя
LANGUAGE_CODE = "ru"

TIME_ZONE = "Asia/Yekaterinburg"

USE_I18N = True

USE_TZ = True

# ============================================
# СТАТИЧЕСКИЕ ФАЙЛЫ
# ============================================

# URL-префикс для доступа к статическим файлам
STATIC_URL = "/static/"

# Папка для собранной статики
STATIC_ROOT = os.path.join(BASE_DIR, "staticfiles")

# Исходная папка со статикой
STATICFILES_DIRS = [os.path.join(BASE_DIR, "static")]

# WhiteNoise для продакшена.
# В тестах используем обычный StaticFilesStorage — манифест не нужен,
# потому что collectstatic в тестах не запускается.
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
            if TESTING
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        ),
    },
}

# ============================================
# КЭШИРОВАНИЕ (REDIS)
# ============================================

REDIS_URL = config("REDIS_URL", default="redis://localhost:6379/1")

if TESTING:
    # В тестах используем локальный in-memory кэш, чтобы не требовать Redis
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "progresspulse-test",
        }
    }
else:
    CACHES = {
        "default": {
            "BACKEND": "django_redis.cache.RedisCache",
            "LOCATION": REDIS_URL,
            "OPTIONS": {
                "CLIENT_CLASS": "django_redis.client.DefaultClient",
                "SOCKET_CONNECT_TIMEOUT": 1,
                "SOCKET_TIMEOUT": 1,
                "IGNORE_EXCEPTIONS": True,
            },
            "KEY_PREFIX": "progresspulse",
        }
    }

# ============================================
# АУТЕНТИФИКАЦИЯ
# ============================================

# После входа перенаправляем на приветствие
LOGIN_REDIRECT_URL = "welcome"

# После выхода — на главную
LOGOUT_REDIRECT_URL = "home"

# Сессии хранятся в Redis (кэш) вместо БД
SESSION_ENGINE = "django.contrib.sessions.backends.cache"
SESSION_CACHE_ALIAS = "default"

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": False,  # выдавать новый refresh при обновлении
    "BLACKLIST_AFTER_ROTATION": False,
    "ALGORITHM": "HS256",
    "SIGNING_KEY": SECRET_KEY,  # по умолчанию берёт SECRET_KEY
    "AUTH_HEADER_TYPES": ("Bearer",),
}

# ============================================
# CELERY
# ============================================

CELERY_BROKER_URL = config("CELERY_BROKER_URL", default="redis://localhost:6379/0")
CELERY_RESULT_BACKEND = config("CELERY_RESULT_BACKEND", default="redis://localhost:6379/0")
CELERY_TASK_SERIALIZER = "json"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TIMEZONE = "UTC"

# ============================================
# EMAIL
# ============================================

DEFAULT_FROM_EMAIL = config("DEFAULT_FROM_EMAIL", default="progresspulse@mail.ru")

if TESTING:
    EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
elif DEBUG:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
else:
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_HOST = config("EMAIL_HOST", default="smtp.mail.ru")
    EMAIL_PORT = config("EMAIL_PORT", default=465, cast=int)
    EMAIL_USE_SSL = config("EMAIL_USE_SSL", default=True, cast=bool)
    EMAIL_USE_TLS = config("EMAIL_USE_TLS", default=False, cast=bool)
    EMAIL_HOST_USER = config("EMAIL_HOST_USER", default="progresspulse@mail.ru")
    EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD", default="")
    EMAIL_TIMEOUT = 10

# ============================================
# ЛОГИРОВАНИЕ
# ============================================

workouts_handlers = ["file"]
django_handlers = ["file"]
if DEBUG:
    workouts_handlers.append("console")
    django_handlers.append("console")

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{levelname} {asctime} {module} {process:d} {thread:d} {message}",
            "style": "{",
        },
        "simple": {
            "format": "{levelname} {asctime} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "file": {
            "level": "INFO",
            "class": "logging.handlers.RotatingFileHandler",
            "filename": os.path.join(BASE_DIR, "logs/django.log"),
            "encoding": "utf-8",
            "maxBytes": 5 * 1024 * 1024,  # 5 MB
            "backupCount": 3,
            "formatter": "verbose",
        },
        "console": {
            "level": "DEBUG",
            "class": "logging.StreamHandler",
            "formatter": "simple",
        },
    },
    "loggers": {
        "django": {
            "handlers": django_handlers,
            "level": "INFO",
            "propagate": True,
        },
        "workouts": {
            "handlers": workouts_handlers,
            "level": "DEBUG" if DEBUG else "INFO",
            "propagate": False,
        },
        "django.request": {
            "handlers": ["file"],
            "level": "ERROR",
            "propagate": False,
        },
    },
}

if TESTING:
    LOGGING["loggers"]["workouts"]["handlers"] = []
    LOGGING["loggers"]["django"]["handlers"] = []
    LOGGING["loggers"]["django.request"]["handlers"] = []

# ============================================
# DJANGO DEBUG TOOLBAR
# ============================================
if DEBUG and not TESTING:
    INSTALLED_APPS.append("debug_toolbar")
    MIDDLEWARE.append("debug_toolbar.middleware.DebugToolbarMiddleware")

INTERNAL_IPS = [
    "127.0.0.1",
    "localhost",
]

# ============================================
# НАСТРОЙКИ БЕЗОПАСНОСТИ (только для продакшна)
# ============================================

if not DEBUG and not TESTING:
    # Доверяем заголовку X-Forwarded-Proto от Nginx
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

    # Редирект HTTP -> HTTPS на уровне Django
    SECURE_SSL_REDIRECT = True

    # Cookie только по HTTPS
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

    # HSTS: браузер запоминает, что сайт только по HTTPS
    # 31536000 секунд = 1 год
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

    # Дополнительные заголовки безопасности
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = "DENY"
