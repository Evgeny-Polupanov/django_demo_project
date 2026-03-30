import os
import pathlib
import socket

import environ


ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent

APPS_DIR = ROOT_DIR

env = environ.Env()

READ_DOT_ENV_FILE = env.bool("DJANGO_READ_DOT_ENV_FILE", default=True)
if READ_DOT_ENV_FILE:
    # OS environment variables take precedence over variables from .env
    env.read_env(ROOT_DIR / ".env")

# GENERAL
# ------------------------------------------------------------------------------
DEBUG = env.bool("DEBUG", True)
SECRET_KEY = env.str("SECRET_KEY")
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS")

# DATABASES
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/dev/ref/settings/#databases
DATABASE_ENGINE = env.str("DATABASE_ENGINE", "django.db.backends.postgresql")
DATABASE_NAME = env.str("DATABASE_NAME", "project")
DATABASE_USER = env.str("DATABASE_USER", "user")
DATABASE_PASSWORD = env.str("DATABASE_PASSWORD", "Gfhjkm123")
DATABASE_HOST = env.str("DATABASE_HOST", "localhost")
DATABASE_PORT = env.str("DATABASE_PORT", 5432)
DATABASE_CONNECTION_MAX_AGE = env.int("CONN_MAX_AGE", default=300)

DATABASES = {
    "default": {
        "ENGINE": DATABASE_ENGINE,
        "NAME": DATABASE_NAME,
        "USER": DATABASE_USER,
        "PASSWORD": DATABASE_PASSWORD,
        "HOST": DATABASE_HOST,
        "PORT": DATABASE_PORT,
        "ATOMIC_REQUESTS": True,
        "CONN_MAX_AGE": DATABASE_CONNECTION_MAX_AGE,
    },
}
DATABASES["default"]["ATOMIC_REQUESTS"] = True
DATABASES["default"]["CONN_MAX_AGE"] = env.int("CONN_MAX_AGE", default=300)

REDIS_URL = env.str("REDIS_URL", default="redis://localhost:6379")

# CACHES
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/dev/ref/settings/#caches
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": REDIS_URL,
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
        "KEY_PREFIX": "django_cache",
    }
}

SESSION_ENGINE = "django.contrib.sessions.backends.cache"
SESSION_CACHE_ALIAS = "default"

# Application definition
DJANGO_APPS = [
    "daphne",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
]

THIRD_PARTY_APPS = [
    "rest_framework",
    "channels",
    "drf_spectacular",
    "django_celery_beat",
    "django_filters",
    # "django_extensions",
    "corsheaders",
]

LOCAL_APPS = [
    "users",
    "posts",
    "friends",
    "notifications",
]

# https://docs.djangoproject.com/en/dev/ref/settings/#installed-apps
INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

CORS_ALLOW_ALL_ORIGINS = False  # Отключите, раз используем конкретный origin
CORS_ALLOWED_ORIGINS = [
    "http://localhost:8080",  # Явно укажите Vue dev-сервер
    "http://localhost:8081",
]
CORS_ALLOW_CREDENTIALS = True
CSRF_TRUSTED_ORIGINS = [
    "http://localhost:8080",  # Добавьте для CSRF
    "http://localhost:8081",
]
CSRF_HEADER_NAME = "CSRF_COOKIE"

ROOT_URLCONF = "project.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [ROOT_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "project.wsgi.application"

# Password validation
# https://docs.djangoproject.com/en/5.0/ref/settings/#auth-password-validators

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

# https://docs.djangoproject.com/en/dev/ref/settings/#auth-user-model
AUTH_USER_MODEL = "users.CustomUser"

# Internationalization
# https://docs.djangoproject.com/en/5.0/topics/i18n/

LANGUAGE_CODE = "ru-RU"

# Local time zone. Choices are
# http://en.wikipedia.org/wiki/List_of_tz_zones_by_name
# though not all of them may be available with every OS.
# In Windows, this must be set to your system time zone.
TIME_ZONE = "Europe/Moscow"

# https://docs.djangoproject.com/en/dev/ref/settings/#use-i18n
USE_I18N = True

# https://docs.djangoproject.com/en/dev/ref/settings/#use-l10n
USE_L10N = True

# https://docs.djangoproject.com/en/dev/ref/settings/#use-tz
USE_TZ = True

# https://docs.djangoproject.com/en/dev/ref/settings/#date-format
DATE_FORMAT = "j E Y"


# https://docs.djangoproject.com/en/dev/ref/settings/#static-root
STATIC_ROOT = env("STATIC_DIR", default=ROOT_DIR / "static")

# https://docs.djangoproject.com/en/dev/ref/settings/#static-url
STATIC_URL = "/static/"

# https://docs.djangoproject.com/en/dev/ref/contrib/staticfiles/#std:setting-STATICFILES_DIRS
STATICFILES_DIRS = [ROOT_DIR / "project"]

# https://docs.djangoproject.com/en/dev/ref/contrib/staticfiles/#staticfiles-finders
STATICFILES_FINDERS = [
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
]

# MEDIA
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/dev/ref/settings/#media-root
MEDIA_ROOT = env.str("MEDIA_DIR", APPS_DIR / "mediafiles")

# https://docs.djangoproject.com/en/dev/ref/settings/#media-url
MEDIA_URL = "/media/"

# Default primary key field type
# https://docs.djangoproject.com/en/5.0/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# https://www.django-rest-framework.org/#installation
REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "DEFAULT_AUTHENTICATION_CLASSES": ("rest_framework.authentication.SessionAuthentication",),
    "DEFAULT_THROTTLE_CLASSES": ("rest_framework.throttling.AnonRateThrottle",),
    "DEFAULT_THROTTLE_RATES": {
        "anon": "5/minute",
    },
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 100,
}

# https://drf-spectacular.readthedocs.io/en/latest/readme.html#installation
SPECTACULAR_SETTINGS = {
    "TITLE": "App API",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SWAGGER_UI_SETTINGS": {
        "filter": True,
        "connectSocket": True,
        "socketMaxMessages": 30,
        "socketMessagesInitialOpened": False,
    },
    "COMPONENT_SPLIT_REQUEST": True,
}

SWAGGER_DOCUMENTATION_ENABLED = env("SWAGGER_DOCUMENTATION_ENABLED", default=False)


# Celery
# ------------------------------------------------------------------------------
if USE_TZ:
    # http://docs.celeryproject.org/en/latest/userguide/configuration.html#std:setting-timezone
    CELERY_TIMEZONE = TIME_ZONE
# http://docs.celeryproject.org/en/latest/userguide/configuration.html#std:setting-broker_url
CELERY_BROKER_URL = env("CELERY_BROKER_URL", default=REDIS_URL)

# http://docs.celeryproject.org/en/latest/userguide/configuration.html#std:setting-result_backend
CELERY_RESULT_BACKEND = env("CELERY_RESULT_BACKEND", default=REDIS_URL)


# http://docs.celeryproject.org/en/latest/userguide/configuration.html#beat-scheduler
CELERY_BEAT_SCHEDULER = "django_celery_beat.schedulers:DatabaseScheduler"

# https://docs.celeryproject.org/en/latest/userguide/configuration.html#task-ignore-result
CELERY_TASK_IGNORE_RESULT = True

CELERY_ALWAYS_EAGER = True


# channels
# ------------------------------------------------------------------------------
# https://channels.readthedocs.io/en/latest/installation.html
ASGI_APPLICATION = "project.asgi.application"

CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {
            "hosts": [(env("REDIS_HOST", default="127.0.0.1"), 6379)],
        },
    },
}


# LOGGING
HOSTNAME = socket.gethostname()

PROJECT_LOGGING_LEVEL = env.str("PROJECT_LOGGING_LEVEL", "info").upper()
PROJECT_LOGGING_DIR = env.str("LOG_DIR", ROOT_DIR / "logs/")
CELERY_LOGGING_LEVEL = env.str("CELERY_LOGGING_LEVEL", "debug").upper()

# LOGGING
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/dev/ref/settings/#logging
# See https://docs.djangoproject.com/en/dev/topics/logging for
# more details on how to customize your logging configuration.

os.makedirs(PROJECT_LOGGING_DIR, exist_ok=True)


LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "%(asctime)s | %(levelname)-5s | %(name)s:(%(filename)s).%(funcName)s(%(lineno)d) | %(message)s",
            "datefmt": "%Y-%m-%d %H:%M:%S",
        },
        "console": {
            "format": "[%(asctime)s] %(levelname)s %(module)s %(message)s",
            "datefmt": "%H:%M:%S",
        },
    },
    "handlers": {
        "console": {
            "level": PROJECT_LOGGING_LEVEL,
            "class": "logging.StreamHandler",
            "formatter": "console",
            "stream": "ext://sys.stdout",
        },
        "file": {
            "level": PROJECT_LOGGING_LEVEL,
            "class": "logging.handlers.TimedRotatingFileHandler",
            "formatter": "verbose",
            "filename": f"{PROJECT_LOGGING_DIR}/{HOSTNAME}.log",
            "when": "midnight",
            "interval": 1,
            "backupCount": 10,
            "encoding": "utf-8",
        },
    },
    "filters": {},
    "loggers": {
        # root logger
        "": {
            "level": PROJECT_LOGGING_LEVEL,
            "handlers": ["console", "file"],
        },
        "django": {
            "level": PROJECT_LOGGING_LEVEL,
            "handlers": ["console", "file"],
            "propagate": False,
        },
        "django.request": {
            "level": "WARNING",
            "handlers": ["console", "file"],
            "propagate": False,
        },
        "celery": {
            "level": CELERY_LOGGING_LEVEL,
            "handlers": ["console", "file"],
            "propagate": False,
        },
        "users": {
            "level": "INFO",
            "handlers": ["console", "file"],
            "propagate": False,
        },
        "posts": {
            "level": "INFO",
            "handlers": ["console", "file"],
            "propagate": False,
        },
        "friends": {
            "level": "INFO",
            "handlers": ["console", "file"],
            "propagate": False,
        },
        "notifications": {
            "level": "INFO",
            "handlers": ["console", "file"],
            "propagate": False,
        },
        "antispam": {
            "level": "INFO",
            "handlers": ["console", "file"],
            "propagate": False,
        },
    },
}
