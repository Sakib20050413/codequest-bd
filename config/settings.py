import hashlib
import logging
import os
import shutil
import sys
from pathlib import Path

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent
TESTING = any(arg in sys.argv for arg in ("test", "pytest"))
IS_VERCEL = "VERCEL" in os.environ

_sec_boot_logger = logging.getLogger("codequest.security")

# 1. DEBUG & SECRET_KEY Hardening (OWASP 2026)
DEBUG = os.environ.get("DEBUG", "False" if IS_VERCEL else "True").lower() in ("true", "1", "yes")

_env_secret = os.environ.get("SECRET_KEY", "").strip()
if _env_secret:
    if not DEBUG and not TESTING and (_env_secret.startswith("django-insecure-") or len(_env_secret) < 32):
        raise ImproperlyConfigured(
            "Production SECRET_KEY must be set to a strong non-default value (>= 32 characters)."
        )
    SECRET_KEY = _env_secret
    SECRET_KEY_CONFIGURED = len(_env_secret) >= 32 and not _env_secret.startswith("django-insecure-")
elif IS_VERCEL:
    # Safe transitional fallback so Vercel never 500s before SECRET_KEY env var is provisioned;
    # loudly flagged in security logs and /api/cloud-db-status/ for staff remediation.
    _seed = f"{os.environ.get('VERCEL_PROJECT_ID', 'codequest-bd')}:{os.environ.get('VERCEL_ENV', 'prod')}:cq-sec-v14"
    SECRET_KEY = hashlib.sha256(_seed.encode("utf-8")).hexdigest()
    SECRET_KEY_CONFIGURED = False
    _sec_boot_logger.critical(
        "[SEC] SECRET_KEY env var is missing on Vercel! Configure a 64-char SECRET_KEY in Vercel Project Settings immediately."
    )
elif not DEBUG and not TESTING:
    raise ImproperlyConfigured(
        "Production SECRET_KEY must be set via environment variable (>= 32 characters)."
    )
else:
    SECRET_KEY = "django-insecure-local-dev-only-never-use-in-prod-9f8a7b6c5d4e3f2a"
    SECRET_KEY_CONFIGURED = False

# 2. Strict Explicit ALLOWED_HOSTS (NO wildcard '*') & CSRF Trusted Origins
_default_hosts = (
    "localhost,127.0.0.1,testserver,codequest-bd.vercel.app,.vercel.app"
    if (DEBUG or TESTING)
    else "codequest-bd.vercel.app,.vercel.app"
)
ALLOWED_HOSTS = [
    h.strip()
    for h in os.environ.get("ALLOWED_HOSTS", _default_hosts).split(",")
    if h.strip() and h.strip() != "*"
]
if TESTING and "testserver" not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append("testserver")
if not ALLOWED_HOSTS:
    raise ImproperlyConfigured("ALLOWED_HOSTS must contain at least one explicit hostname (wildcard '*' is forbidden).")

CSRF_TRUSTED_ORIGINS = [
    o.strip()
    for o in os.environ.get(
        "CSRF_TRUSTED_ORIGINS",
        "https://codequest-bd.vercel.app,https://*.vercel.app"
        + (",http://localhost:8000,http://127.0.0.1:8000" if (DEBUG or TESTING) else ""),
    ).split(",")
    if o.strip()
]

SITE_BASE_URL = os.environ.get("SITE_BASE_URL", "https://codequest-bd.vercel.app").rstrip("/")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "learn",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "learn.middleware.CodeQuestSecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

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
                "learn.context_processors.global_stats",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# 3. Isolated Neon Cloud PostgreSQL (CODEQUEST_DATABASE_URL primary) with Collision Guard
_is_cloud = IS_VERCEL or ("RENDER" in os.environ) or (os.environ.get("USE_CLOUD_DB") == "1")
db_url = None
if not (TESTING and not os.environ.get("TEST_USE_POSTGRES")):
    db_url = os.environ.get("CODEQUEST_DATABASE_URL") or (
        (os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL")) if _is_cloud else None
    )

if db_url:
    conn_max_age = int(os.environ.get("CONN_MAX_AGE", "60" if IS_VERCEL else "600"))
    # IMPORTANT: Always use dj_database_url.parse(db_url), NEVER .config(default=db_url),
    # because .config() ignores default when an unrelated host DATABASE_URL env var is set!
    db_cfg = dj_database_url.parse(
        db_url,
        conn_max_age=conn_max_age,
        conn_health_checks=True,
        ssl_require=True,
    )
    # Mandatory for Neon PgBouncer transaction pooling on Vercel serverless lambdas
    db_cfg["DISABLE_SERVER_SIDE_CURSORS"] = True
    db_cfg.setdefault("OPTIONS", {})
    db_cfg["OPTIONS"].setdefault("connect_timeout", 10)
    DATABASES = {"default": db_cfg}
elif IS_VERCEL:
    # Safe transitional fallback until CODEQUEST_DATABASE_URL is set in Vercel Dashboard
    _sec_boot_logger.critical(
        "[SEC] CODEQUEST_DATABASE_URL is not configured on Vercel! Running ephemeral /tmp/db.sqlite3 fallback."
    )
    tmp_db = Path("/tmp/db.sqlite3")
    bundled_db = BASE_DIR / "db.sqlite3"
    if not tmp_db.exists() and bundled_db.exists():
        shutil.copy2(bundled_db, tmp_db)
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": str(tmp_db),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

# 4. Persistent PostgreSQL Cache on Cloud (shared across all Vercel serverless lambdas)
if db_url:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.db.DatabaseCache",
            "LOCATION": "django_security_cache",
            "TIMEOUT": 900,
            "OPTIONS": {"MAX_ENTRIES": 20000, "CULL_FREQUENCY": 4},
        }
    }
else:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "codequest-bd-cache",
            "TIMEOUT": 900,
        }
    }

RATE_LIMIT_ENABLED = True

# 5. Argon2id + PBKDF2 Password Hashing & Strong Validators (OWASP 2026)
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher",
    "django.contrib.auth.hashers.ScryptPasswordHasher",
]

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 10}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
    {"NAME": "learn.validators.PasswordComplexityValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Dhaka"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}
WHITENOISE_MANIFEST_STRICT = False

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Hidden Admin slug (configured via env var in production, never leaked to public templates)
ADMIN_URL = os.environ.get("ADMIN_URL", "hidden-core-cms").strip("/")

LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/profile/"
LOGOUT_REDIRECT_URL = "/"

# 6. Upload Size Cap & Serverless-Safe Sessions
DATA_UPLOAD_MAX_MEMORY_SIZE = 131072  # 128 KB hard cap
FILE_UPLOAD_MAX_MEMORY_SIZE = 131072

SESSION_ENGINE = "django.contrib.sessions.backends.db"
SESSION_COOKIE_AGE = 60 * 60 * 24 * 14  # 14-day persistent DB-backed session
SESSION_SAVE_EVERY_REQUEST = False      # Prevents write amplification on Neon Postgres
SESSION_EXPIRE_AT_BROWSER_CLOSE = False
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_HTTPONLY = False
CSRF_COOKIE_SAMESITE = "Lax"

# 7. OWASP 2026 Transport, Proxy & Browser Security Headers
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

if not DEBUG:
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    if not TESTING:
        SECURE_SSL_REDIRECT = os.environ.get("SECURE_SSL_REDIRECT", "True").lower() in ("true", "1", "yes")

# 8. Structured Security Audit Logging
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "security": {
            "format": "[%(asctime)s] %(levelname)s %(name)s %(message)s",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "security",
        },
    },
    "loggers": {
        "codequest.security": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
    },
}


def check_prod_security():
    """Return non-sensitive production readiness checks for staff diagnostics."""
    engine = DATABASES["default"].get("ENGINE", "")
    return {
        "secret_key_configured": SECRET_KEY_CONFIGURED,
        "is_postgres": "postgresql" in engine,
        "debug_disabled": not DEBUG,
        "allowed_hosts_strict": "*" not in ALLOWED_HOSTS and len(ALLOWED_HOSTS) > 0,
        "admin_url_customized": ADMIN_URL != "hidden-core-cms",
        "distributed_cache": "DatabaseCache" in CACHES["default"].get("BACKEND", ""),
        "argon2_primary": PASSWORD_HASHERS[0].endswith("Argon2PasswordHasher"),
    }
