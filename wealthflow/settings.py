"""
Django settings for wealthflow project.
"""

import os
import tempfile
from datetime import timedelta

from dotenv import load_dotenv

from wealthflow.env_settings import build_security_settings

# Build paths inside the project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Load environment variables from a local .env file if present (e.g.
# WF_USERNAME/WF_PASSWORD for the documentation/QA screenshot tooling).
# Safe no-op when no .env file exists. Never commit a real .env file -
# see .env.example for the expected keys.
load_dotenv(os.path.join(BASE_DIR, ".env"))

# DEBUG, SECRET_KEY, ALLOWED_HOSTS, CSRF origins and HTTPS hardening come from
# the environment (see wealthflow/env_settings.py). Defaults keep local
# development unchanged; WEALTHFLOW_DEBUG=false turns on production settings.
globals().update(build_security_settings(os.environ))

# Application definition
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "axes",
    "core",
    "ai",
    "ai.training",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "axes.middleware.AxesMiddleware",
    "core.middleware.theme_context.ThemeContextMiddleware",
    "core.middleware.LoginRequiredMiddleware",
    "core.middleware.SubscriptionRequiredMiddleware",
    "core.middleware.JsonBodyErrorMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "wealthflow.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [os.path.join(BASE_DIR, "templates")],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors_theme.themes",
            ],
        },
    },
]

WSGI_APPLICATION = "wealthflow.wsgi.application"

# Share the parent PID with spawned `--parallel` test workers; unused at runtime.
_TEST_DB_PID = os.environ.setdefault("WEALTHFLOW_TEST_DB_PID", str(os.getpid()))

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        # Overridable so tooling (e.g. scripts/run_e2e_tests.sh) can point the
        # app at a disposable copy of the database instead of production.
        "NAME": os.path.join(BASE_DIR, os.environ.get("WEALTHFLOW_DB_NAME", "db.sqlite3")),
        "OPTIONS": {
            "timeout": 20,
            # Take the write lock up front (BEGIN IMMEDIATE). The default deferred
            # transactions read first and then upgrade to a write lock, and two
            # concurrent requests doing that deadlock at once: SQLite fails one of
            # them with "database is locked" immediately, ignoring the timeout.
            "transaction_mode": "IMMEDIATE",
        },
        # A file-based test database, not the default shared in-memory one: the live (real-browser)
        # tests boot the app with many parallel API calls, and threads sharing one in-memory SQLite
        # connection collide ("InterfaceError: bad parameter or other API misuse" -> random 500s and
        # dropped sessions). With a file each server thread gets its own connection. The name is per
        # process so parallel runs never clash; Django deletes the file when the run ends.
        "TEST": {
            "NAME": os.path.join(
                tempfile.gettempdir(), f"wealthflow_test_{_TEST_DB_PID}.sqlite3"
            )
        },
    }
}

TEST_RUNNER = "wealthflow.test_runner.WealthFlowTestRunner"

# FIX 2: Add this to remove the W042 warnings
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
    },
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LOGIN_URL = "/accounts/login/"

# ── Brute-force protection (django-axes) ────────────────────────────────────
# Lock a username+IP pair after 5 failed logins for 15 minutes. Behind a
# reverse proxy, set WEALTHFLOW_BEHIND_PROXY=true (and WEALTHFLOW_PROXY_COUNT)
# so the real client IP is used instead of the proxy's; see env_settings.py.
AUTHENTICATION_BACKENDS = [
    "core.authentication.backends.RequestOptionalAxesBackend",
    "django.contrib.auth.backends.ModelBackend",
]
AXES_FAILURE_LIMIT = 5
AXES_COOLOFF_TIME = timedelta(minutes=15)
AXES_LOCKOUT_PARAMETERS = [["username", "ip_address"]]
AXES_RESET_ON_SUCCESS = True
AXES_LOCKOUT_CALLABLE = "core.authentication.lockout.lockout_response"
LOGIN_REDIRECT_URL = "/"

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Cairo"
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = "/static/"
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, "static"),
]
STATIC_ROOT = os.path.join(BASE_DIR, "staticfiles")

# Media files (user uploads — profile pictures)
MEDIA_URL = "/media/"
MEDIA_ROOT = os.path.join(BASE_DIR, "media")

# Playwright Documentation Backend ('python' or 'javascript')
PLAYWRIGHT_BACKEND = os.environ.get("PLAYWRIGHT_BACKEND", "python").lower()

# --- AI app (ai/) wiring: the WealthFlow pack and the host hooks (see ai/INSTALL.md) ---
AI_PACKS = ["core.ai_pack"]
AI_SYSADMIN_CHECK = "core.ai_pack.host.sysadmin_check"
AI_PERMISSION_CHECK = "core.ai_pack.host.permission_check"
AI_AUDIT_HOOK = "core.ai_pack.host.audit_hook"
AI_FEATURE_GATE = "core.ai_pack.host.feature_gate"
AI_BASE_CURRENCY = "core.ai_pack.host.base_currency"
AI_DEFAULT_CURRENCY = "core.ai_pack.host.default_currency"
AI_EXCHANGE_RATE = "core.ai_pack.host.exchange_rate"
AI_THEME_MODE = "core.ai_pack.host.theme_mode"
AI_THEME_VALUES = "core.ai_pack.host.theme_values"
AI_LEGACY_SETTINGS_MODEL = "core.AppSettings"          # ai_* / speech_* / image_gen_* rows are copied once into AISetting
AI_EXTRA_CREDENTIAL_MODELS = ["core.AppSettings"]      # also re-keyed by `manage.py rekey_ai_keys` (Paymob secrets)
AI_LEGACY_APP_LABEL = "core"                           # ContentType rows of the AI models used to live here
AI_LEGACY_CREATOR_NODES = [("core", "0040_ai_blocks_attachments")]
AI_CODE_ROOTS = ["core", "ai", "wealthflow", "scripts", "static/js"]
AI_TEST_SUPPORT = "core.ai_pack.test_support"            # helpers for the portable ai/tests
AI_HOST_APPS = ["core"]                                  # models/code of these apps are described to the AI
