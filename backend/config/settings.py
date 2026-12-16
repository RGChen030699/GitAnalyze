"""Django settings for GitAnalyze."""

import os
from pathlib import Path
from typing import Any

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

from config.languages import parse_rankings_languages

BASE_DIR = Path(__file__).resolve().parent.parent

# Vercel sets VERCEL=1 and VERCEL_URL (this deployment's host) in its functions.
ON_VERCEL = bool(os.environ.get("VERCEL"))
TRUE_VALUES = {"1", "true", "yes", "on"}
DEBUG = os.environ.get("DEBUG", "0" if ON_VERCEL else "1").strip().lower() in TRUE_VALUES

# Local DEBUG only; with DEBUG off (production) DJANGO_SECRET_KEY is required below.
DEV_SECRET_KEY = "dev-only-insecure-key-change-me"  # nosec B105
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "" if not DEBUG else DEV_SECRET_KEY)
if not SECRET_KEY:
    raise ImproperlyConfigured("Set DJANGO_SECRET_KEY when DEBUG is off")


def _host_list(value: str) -> list[str]:
    return [host.strip() for host in value.split(",") if host.strip()]


ALLOWED_HOSTS = _host_list(os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1"))
if os.environ.get("VERCEL_URL"):
    ALLOWED_HOSTS.append(os.environ["VERCEL_URL"])

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "repositories",
]

MIDDLEWARE = [
    "config.cors.FrontendCorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",  # admin CSS/JS (AUTH7)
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
        "DIRS": [BASE_DIR / "templates"],  # admin look (AUTH8)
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

WSGI_APPLICATION = "config.wsgi.application"

SECURE_SSL_MODES = {"require", "verify-ca", "verify-full"}


def _database_from_url(url: str) -> dict[str, Any]:
    # Serverless: no persistent connections between requests, and SSL always on.
    database: dict[str, Any] = dict(dj_database_url.parse(url, conn_max_age=0))
    options = database.setdefault("OPTIONS", {})
    if options.get("sslmode") not in SECURE_SSL_MODES:
        options["sslmode"] = "require"
    return database


# DATABASE_URL first, then POSTGRES_*, then SQLite for quick local runs.
DATABASES: dict[str, dict[str, Any]]
if os.environ.get("DATABASE_URL"):
    DATABASES = {"default": _database_from_url(os.environ["DATABASE_URL"])}
elif os.environ.get("POSTGRES_DB"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ["POSTGRES_DB"],
            "USER": os.environ.get("POSTGRES_USER", "postgres"),
            "PASSWORD": os.environ.get("POSTGRES_PASSWORD", ""),
            "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
            "PORT": os.environ.get("POSTGRES_PORT", "5432"),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": str(BASE_DIR / "db.sqlite3"),
        }
    }

# AUTH9: usernames ignore case at sign-in; passwords stay case-sensitive.
AUTHENTICATION_BACKENDS = ["config.auth_backends.CaseInsensitiveUsernameBackend"]

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
# AUTH7: Vercel's Python runtime doesn't serve static files; whitenoise serves the admin's
# straight from the installed apps, so no collectstatic step is needed at build time.
WHITENOISE_USE_FINDERS = True
STATICFILES_DIRS = [BASE_DIR / "static"]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
}

# F0 C1: the GitHub client reads this; it fails with a clear error if missing.
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
# Admin "Run full refresh now": a fine-grained token with Actions read and write on this repo only.
GITHUB_DISPATCH_TOKEN = os.environ.get("GITHUB_DISPATCH_TOKEN", "")
GITHUB_REPOSITORY = os.environ.get("GITHUB_REPOSITORY_NAME", "RGChen030699/GitAnalyze")

FRONTEND_ORIGIN = os.environ.get("FRONTEND_ORIGIN", "http://localhost:8080").rstrip("/")
CSRF_TRUSTED_ORIGINS = [FRONTEND_ORIGIN]

# AUTH6: the maintainer login runs over HTTPS only in production. Vercel ends TLS at its
# proxy and says so in X-Forwarded-Proto; without this, Django sees http and CSRF fails.
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
# Refresh limit: on Vercel, x-real-ip is the visitor (Vercel overwrites client-sent values).
TRUST_X_REAL_IP = ON_VERCEL
if ON_VERCEL:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

RANKINGS_LANGUAGES = parse_rankings_languages(os.environ.get("RANKINGS_LANGUAGES"))
