"""
modishcarry/settings.py
Reads from environment variables — works for both local dev and production.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# ── Security ──────────────────────────────────────────────────────────────
SECRET_KEY = os.environ.get(
    "SECRET_KEY",
    "django-insecure-local-dev-key-change-in-production-xK9mZqP2"
)
DEBUG = os.environ.get("DEBUG", "True") == "True"

ALLOWED_HOSTS = os.environ.get(
    "ALLOWED_HOSTS", "localhost,127.0.0.1"
).split(",")

# ── Apps ──────────────────────────────────────────────────────────────────
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "modishcarry.apps.authentication",
    "modishcarry.apps.users",
    "modishcarry.apps.products",
    "modishcarry.apps.orders",
    "modishcarry.apps.payments",
    "modishcarry.apps.reviews",
    "modishcarry.apps.wishlist",
    "modishcarry.apps.search",
    "modishcarry.apps.coupons",
    "modishcarry.apps.admin_panel",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "modishcarry.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "modishcarry" / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "modishcarry.context_processors.global_context",
            ],
        },
    },
]

WSGI_APPLICATION = "modishcarry.wsgi.application"

# ── Database ──────────────────────────────────────────────────────────────
# Supports both SQLite (dev) and PostgreSQL (production via DATABASE_URL)
DATABASE_URL = os.environ.get("DATABASE_URL", "")

if DATABASE_URL and DATABASE_URL.startswith("postgres"):
    import urllib.parse as urlparse
    url = urlparse.urlparse(DATABASE_URL)
    DATABASES = {
        "default": {
            "ENGINE":   "django.db.backends.postgresql",
            "NAME":     url.path[1:],
            "USER":     url.username,
            "PASSWORD": url.password,
            "HOST":     url.hostname,
            "PORT":     url.port or 5432,
            "OPTIONS":  {"sslmode": "require"},
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME":   BASE_DIR / "modishcarry.db",
        }
    }

AUTH_USER_MODEL = "authentication.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LOGIN_URL           = "/auth/login/"
LOGIN_REDIRECT_URL  = "/account/"
LOGOUT_REDIRECT_URL = "/"

LANGUAGE_CODE = "en-us"
TIME_ZONE     = "UTC"
USE_I18N      = True
USE_TZ        = True

# ── Static & Media ────────────────────────────────────────────────────────
STATIC_URL        = "/static/"
STATIC_ROOT       = BASE_DIR / "staticfiles"
STATICFILES_DIRS  = [BASE_DIR / "modishcarry" / "static"]
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

MEDIA_URL  = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ── Email ─────────────────────────────────────────────────────────────────
if DEBUG:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
else:
    EMAIL_BACKEND     = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_HOST        = os.environ.get("EMAIL_HOST", "smtp.sendgrid.net")
    EMAIL_PORT        = int(os.environ.get("EMAIL_PORT", 587))
    EMAIL_USE_TLS     = True
    EMAIL_HOST_USER   = os.environ.get("EMAIL_HOST_USER", "apikey")
    EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
    DEFAULT_FROM_EMAIL  = os.environ.get("DEFAULT_FROM_EMAIL", "hello@modishcarry.com")

# ── Stripe ────────────────────────────────────────────────────────────────
STRIPE_PUBLIC_KEY     = os.environ.get("STRIPE_PUBLIC_KEY",  "pk_test_replace_me")
STRIPE_SECRET_KEY     = os.environ.get("STRIPE_SECRET_KEY",  "sk_test_replace_me")
STRIPE_WEBHOOK_SECRET = os.environ.get("STRIPE_WEBHOOK_SECRET", "whsec_replace_me")

# ── Production security headers ───────────────────────────────────────────
if not DEBUG:
    SECURE_BROWSER_XSS_FILTER        = True
    SECURE_CONTENT_TYPE_NOSNIFF      = True
    SECURE_SSL_REDIRECT               = True
    SESSION_COOKIE_SECURE             = True
    CSRF_COOKIE_SECURE                = True
    SECURE_HSTS_SECONDS               = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS    = True
    SECURE_HSTS_PRELOAD               = True
    X_FRAME_OPTIONS                   = "DENY"

MESSAGE_STORAGE = "django.contrib.messages.storage.cookie.CookieStorage"
