from pathlib import Path
from dotenv import load_dotenv
import os
from datetime import timedelta
from django.utils.translation import gettext_lazy as _
from django_dev_toolkit.languages import get_languages_settings

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

LANGUAGE_CODE = 'es'

LANGUAGES = get_languages_settings()

LOCALE_PATHS = [
    BASE_DIR / 'locale',
]

SECRET_KEY = os.getenv("SECRET_KEY")

DEBUG = os.getenv("DEBUG", "False") == "True"

ALLOWED_HOSTS = [
    '192.168.110.233',
    'localhost',
    '127.0.0.1',
    'remarkable-advisor-moisture-audit.trycloudflare.com',
]

CSRF_TRUSTED_ORIGINS = [
    'http://192.168.110.233',
    'http://localhost',
    'http://127.0.0.1',
    'https://remarkable-advisor-moisture-audit.trycloudflare.com',
]

INSTALLED_APPS = [
    'jazzmin',
    'users',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django_extensions',
    'django.contrib.humanize',
    'blog',
    'library',
    'study',
    'count',
    'archeology',
    'dictionaries',
    'django_dev_toolkit',
    'rest_framework',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware', 
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unique-snowflake',
    }
}

ROOT_URLCONF = 'iauoe.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': ['templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'library.context_processors.codex_list',
            ],
        },
    },
]

WSGI_APPLICATION = 'iauoe.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

TIME_ZONE     = 'America/Bogota'
USE_I18N      = True
USE_TZ        = True

STATIC_URL       = '/static/'
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]
STATIC_ROOT      = os.path.join(BASE_DIR, 'staticfiles')
MEDIA_URL        = '/media/'
MEDIA_ROOT       = os.path.join(BASE_DIR, 'media')

MESSAGE_URL_TEMPLATES = 'partials/messages/django'
DEFAULT_PROFILE_IMAGE_URL = os.getenv("DEFAULT_PROFILE_IMAGE_URL", "/static/assets/images/default_profile.webp")

AUTH_USER_MODEL    = 'users.CustomUser'
LOGIN_REDIRECT_URL = 'users:profile'
LOGIN_URL          = 'users:login'
INDEX_URL          = 'blog:index'

EMAIL_BACKEND       = os.getenv("EMAIL_BACKEND")
EMAIL_HOST          = os.getenv("EMAIL_HOST")
EMAIL_PORT          = int(os.getenv("EMAIL_PORT", 587))
EMAIL_USE_TLS       = os.getenv("EMAIL_USE_TLS", "True") == "True"
EMAIL_HOST_USER     = os.getenv("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD")
DEFAULT_FROM_EMAIL  = os.getenv("DEFAULT_FROM_EMAIL", EMAIL_HOST_USER)

VALID_EXTENSIONS_IMAGES     = os.getenv("VALID_EXTENSIONS_IMAGES", "jpg,jpeg,png,gif,webp").split(",")
MAX_FILE_SIZE_IMAGES         = int(os.getenv("MAX_FILE_SIZE_IMAGES", 5 * 1024 * 1024))
DATA_UPLOAD_MAX_MEMORY_SIZE  = int(os.getenv("DATA_UPLOAD_MAX_MEMORY_SIZE", 10 * 1024 * 1024))
FILE_UPLOAD_MAX_MEMORY_SIZE  = int(os.getenv("FILE_UPLOAD_MAX_MEMORY_SIZE", 2 * 1024 * 1024))
ACTIVATION_TIMEOUT_SECONDS   = int(os.getenv("ACTIVATION_TIMEOUT_SECONDS", 3600))

CELERY_BROKER_URL         = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND     = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")
CELERY_TIMEZONE           = TIME_ZONE
CELERY_TASK_TRACK_STARTED = True

SITE_NAME = "𐤕𐤅𐤓𐤄 𐤉𐤄𐤅𐤄"

CELERY_BEAT_SCHEDULE = {
    "cleanup-pending-users": {
        "task":     "users.tasks.cleanup_pending_users",
        "schedule": timedelta(minutes=15),
    },
}

LOGS_DIR = BASE_DIR / "logs"
LOGS_DIR.mkdir(exist_ok=True)

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "structured": {
            "format": "%(asctime)s %(levelname)-8s %(name)s %(message)s"
        },
        "verbose": {
            "format": "%(asctime)s %(levelname)-8s %(name)s %(module)s:%(lineno)d %(message)s"
        },
    },
    "handlers": {
        "console": {
            "class":     "logging.StreamHandler",
            "formatter": "structured",
        },
        "file_app": {
            "class":       "logging.handlers.TimedRotatingFileHandler",
            "filename":    LOGS_DIR / "app.log",
            "when":        "midnight",
            "backupCount": 30,
            "formatter":   "structured",
            "encoding":    "utf-8",
        },
        "file_security": {
            "class":       "logging.handlers.TimedRotatingFileHandler",
            "filename":    LOGS_DIR / "security.log",
            "when":        "midnight",
            "backupCount": 90,
            "formatter":   "structured",
            "encoding":    "utf-8",
        },
    },
"loggers": {
    "users.app": {
        "handlers": ["console", "file_app"],
        "level": "INFO",
        "propagate": False,
    },
    "users.security": {
        "handlers": ["console", "file_security"],
        "level": "INFO",
        "propagate": False,
    },
    "django": {
        "handlers": ["console", "file_app"],
        "level": "WARNING",
        "propagate": False,
    },
    "django.server": {  
        "handlers": ["console"],
        "level": "INFO",
        "propagate": False,
    },
    "": {
        "handlers": ["console"],
        "level": "WARNING",
    },
}
}

JAZZMIN_SETTINGS = {
    "site_title": "𐤕𐤅𐤓𐤄 𐤉𐤄𐤅𐤄 Administración",
    "site_header": "𐤕𐤅𐤓𐤄 𐤉𐤄𐤅𐤄 Administración",
    "site_brand": "𐤕𐤅𐤓𐤄 𐤉𐤄𐤅𐤄",
    "welcome_sign": "Bienvenido a la Administración de 𐤕𐤅𐤓𐤄 𐤉𐤄𐤅𐤄",
    "copyright": "𐤕𐤅𐤓𐤄 𐤉𐤄𐤅𐤄 2025",
    "show_sidebar": True,
    "navigation_expanded": True,
    "topmenu_links": [
        {"name": "Sitio normal", "url": "blog:index"},
    ],
    "site_logo": "assets/icons/favicon.png",
    "custom_css": "styles/custom_jazzmin.css",
    "username_small": None,
    "user_name": "get_full_name",
    "icons": {
        "users.CustomUser": "fas fa-user-circle",
        "auth.Group": "fas fa-layer-group",
        "blog.Article": "fas fa-newspaper",
        "blog.ArticleCategories": "fas fa-tags",
        "blog.ArticleTags": "fas fa-hashtag",
        "blog.ArticleOwner": "fas fa-feather-alt",
        "blog.ArticleComment": "fas fa-comments",
        "blog.ArticleLike": "fas fa-thumbs-up",
        "blog.ArticleDislike": "fas fa-thumbs-down",
        "count.Event": "fa-solid fa-calendar",
        "count.Year": "fa-solid fa-globe",
        "count.Month": "fas fa-moon",
        "count.Day": "fas fa-sun",
        "count.EventDay": "fas fa-calendar-check",
        "count.MonthNote": "fas fa-sticky-note",
    },
    "default_icon_parents": "fas fa-folder-open",
    "default_icon_children": "fas fa-circle",
    "custom_js": "js/admin/color_picker.js",
}

