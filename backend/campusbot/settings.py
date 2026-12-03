"""
Django settings for CampusBot.

Source de vérité pour l'infrastructure :
- README (racine) — démarrage Docker
- docs/DECISIONS.md — décisions d'architecture
- API_CONTRACT.md — contrat d'API (format d'erreurs, codes, throttling)

Toutes les valeurs sensibles passent par l'environnement :
voir .env.example (racine du repo).
"""
from pathlib import Path

import environ

BASE_DIR = Path(__file__).resolve().parent.parent
env = environ.Env()
environ.Env.read_env()  # lit .env si présent

# -------------------------------------------------------------------
# 1. Django core
# -------------------------------------------------------------------
SECRET_KEY = env("DJANGO_SECRET_KEY", default="dev-secret-key-change-in-production")
DEBUG = env.bool("DJANGO_DEBUG", default=False)
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])

INSTALLED_APPS = [
    # Django
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # 3rd-party
    "rest_framework",
    "rest_framework_simplejwt",
    "corsheaders",
    "django_celery_beat",
    "drf_spectacular",
    "pgvector",
    # Apps CampusBot (propriétaires — voir ARCHITECTURE.md §2.2)
    "apps.authentication",
    "apps.faq",
    "apps.conversations",
    "apps.rag",
    "apps.documents",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "campusbot.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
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

WSGI_APPLICATION = "campusbot.wsgi.application"
ASGI_APPLICATION = "campusbot.asgi.application"

# -------------------------------------------------------------------
# 2. User model personnalisé (CDC §E, J1-01)
# -------------------------------------------------------------------
AUTH_USER_MODEL = "authentication.User"

# -------------------------------------------------------------------
# 3. Base de données — PostgreSQL + pgvector
# -------------------------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env("DB_NAME", default="campusbot"),
        "USER": env("DB_USER", default="postgres"),
        "PASSWORD": env("DB_PASSWORD", default="postgres"),
        "HOST": env("DB_HOST", default="localhost"),
        "PORT": env("DB_PORT", default="5432"),
        "CONN_MAX_AGE": 600,
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# -------------------------------------------------------------------
# 4. i18n
# -------------------------------------------------------------------
LANGUAGE_CODE = "fr-fr"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# -------------------------------------------------------------------
# 5. Static / media
# -------------------------------------------------------------------
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# -------------------------------------------------------------------
# 6. Authentification — DRF + SimpleJWT (CDC §2)
# -------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
    # NOTE (J4+) : le pagination + le handler d'erreurs vivent dans ``apps/core``
    # (propriétaire : EKUMENE, J1-05). On les branche ici une fois livrés :
    #   "DEFAULT_PAGINATION_CLASS": "apps.core.pagination.DefaultPaginator",
    #   "EXCEPTION_HANDLER": "apps.core.exceptions.api_exception_handler",
    # En attendant, DRF utilise sa pagination/exception par défaut.
    "PAGE_SIZE": 20,  # contrat §1 — défaut 20, max 100
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_FILTER_BACKENDS": (
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ),
    "TEST_REQUEST_DEFAULT_FORMAT": "json",
}

from datetime import timedelta  # noqa: E402

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),  # contrat §2
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),      # contrat §2
    "ROTATE_REFRESH_TOKENS": True,                    # D-14
    "BLACKLIST_AFTER_ROTATION": True,
    "UPDATE_LAST_LOGIN": True,
}

# -------------------------------------------------------------------
# 7. CORS — app React Native (Expo)
# -------------------------------------------------------------------
CORS_ALLOWED_ORIGINS = env.list(
    "CORS_ALLOWED_ORIGINS",
    default=[
        "http://localhost:3000",
        "http://localhost:8081",
        "exp://localhost:19000",
        "exp://192.168.1.1:19000",
    ],
)
CORS_ALLOW_CREDENTIALS = True

# -------------------------------------------------------------------
# 8. Celery — worker + beat + Redis
# -------------------------------------------------------------------
CELERY_BROKER_URL = env("REDIS_URL", default="redis://localhost:6379/0")
CELERY_RESULT_BACKEND = env("REDIS_URL", default="redis://localhost:6379/0")
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "UTC"
CELERY_TASK_ALWAYS_EAGER = env.bool("CELERY_TASK_ALWAYS_EAGER", default=False)

# -------------------------------------------------------------------
# 9. RAG — Gemini (CDC §8, D-01/D-02)
# -------------------------------------------------------------------
GEMINI_API_KEY = env("GEMINI_API_KEY", default="")
# D-01 : modèle d'embedding à confirmer (par défaut text-embedding-004, 768 dim)
EMBEDDING_MODEL = env("EMBEDDING_MODEL", default="text-embedding-004")
# D-04 : modèle de génération
CHAT_MODEL = env("CHAT_MODEL", default="gemini-1.5-flash")
# D-02 : seuils RAG
RAG_TOP_K = int(env("RAG_TOP_K", default="4"))
RAG_SIMILARITY_MIN = float(env("RAG_SIMILARITY_MIN", default="0.55"))
RAG_LLM_TIMEOUT_S = float(env("RAG_LLM_TIMEOUT_S", default="15"))

# -------------------------------------------------------------------
# 10. Throttling (contrat D-14)
# -------------------------------------------------------------------
THROTTLE_RATES = {
    "anon": "20/minute",
    "user": "120/minute",   # autres endpoints (D-14)
    "login": "10/minute",  # connexion (D-14)
    "register": "5/hour",  # inscription (D-14)
    "chat": "20/minute",   # chat (D-14)
}

# -------------------------------------------------------------------
# 11. Logs
# -------------------------------------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "standard": {"format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s"},
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "standard",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
    "loggers": {
        "django": {"handlers": ["console"], "level": "INFO", "propagate": False},
        "apps": {"handlers": ["console"], "level": "DEBUG", "propagate": False},
    },
}

# -------------------------------------------------------------------
# 12. drf-spectacular (OpenAPI)
# -------------------------------------------------------------------
SPECTACULAR_SETTINGS = {
    "TITLE": "CampusBot API",
    "DESCRIPTION": "API REST de CampusBot — assistant universitaire (RAG + pgvector + Gemini).",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "COMPONENT_SPLIT_REQUEST": True,
}

# -------------------------------------------------------------------
# 13. Sécurité (production — Nginx sert le terminus TLS)
# -------------------------------------------------------------------
SECURE_SSL_REDIRECT = env.bool("SECURE_SSL_REDIRECT", default=False)
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_HSTS_SECONDS = 0 if DEBUG else 31536000
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
