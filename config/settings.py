"""
Ustawienia Django. Wszystkie sekrety i parametry środowiska pochodzą ze
zmiennych środowiskowych (W-12) — w repozytorium nie ma żadnych haseł ani kluczy.
Komentarze [W-xx] wskazują wymaganie z checklisty, które dana linia realizuje.
"""

import os
import sys
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from django.core.management.utils import get_random_secret_key

BASE_DIR = Path(__file__).resolve().parent.parent


def env_bool(name: str, default: bool = False) -> bool:
    return os.environ.get(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


def env_list(name: str, default: str = "") -> list[str]:
    return [item.strip() for item in os.environ.get(name, default).split(",") if item.strip()]


TESTING = "pytest" in sys.modules or (len(sys.argv) > 1 and sys.argv[1] == "test")

# [W-17] debug domyślnie wyłączony; włącza się go jawnie tylko lokalnie.
DEBUG = env_bool("DJANGO_DEBUG", False)

# [W-12] klucz wyłącznie ze zmiennej środowiskowej. Lokalnie/testy: losowy klucz.
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    if DEBUG or TESTING:
        SECRET_KEY = get_random_secret_key()
    else:
        raise ImproperlyConfigured("Brak zmiennej DJANGO_SECRET_KEY")

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")

INSTALLED_APPS = [
    # Celowo BEZ django.contrib.admin — mniejsza powierzchnia ataku, brak panelu
    # z domyślnym kontem (W-03).
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django_otp",  # [R-03] MFA TOTP
    "django_otp.plugins.otp_totp",
    "axes",  # [W-29] blokada brute force
    "accounts",
    "posts",
]

MIDDLEWARE = [
    # Musi być pierwszy: health check ALB przychodzi z prywatnym IP w nagłówku Host,
    # którego nie ma (i nie powinno być) w ALLOWED_HOSTS.
    "config.middleware.HealthCheckMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    # [W-30] prawdziwe IP klienta (z zaufanego proxy) - musi być przed axes i logowaniem
    "accounts.middleware.RealClientIPMiddleware",
    "csp.middleware.CSPMiddleware",  # [R-04]
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",  # [W-06]
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django_otp.middleware.OTPMiddleware",
    "accounts.middleware.SecurityEventsMiddleware",  # [W-30] odmowy 403
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",  # [W-16]
    "axes.middleware.AxesMiddleware",  # [W-29]
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            # [W-08] autoescape jest domyślnie włączony — nie wyłączamy go.
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# --- Baza danych ---------------------------------------------------------------
# [W-09] dostęp wyłącznie przez ORM Django (zapytania parametryzowane).
# [W-19/W-20] w produkcji: RDS w prywatnej podsieci, osobne konto z minimalnymi
# uprawnieniami. [W-23] POSTGRES_SSLMODE=verify-full + certyfikat RDS.
if os.environ.get("POSTGRES_HOST"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "HOST": os.environ["POSTGRES_HOST"],
            "PORT": os.environ.get("POSTGRES_PORT", "5432"),
            "NAME": os.environ.get("POSTGRES_DB", "app"),
            "USER": os.environ.get("POSTGRES_USER", "app"),
            "PASSWORD": os.environ.get("POSTGRES_PASSWORD", ""),
            "OPTIONS": {
                "sslmode": os.environ.get("POSTGRES_SSLMODE", "prefer"),
                **(
                    {"sslrootcert": os.environ["POSTGRES_SSLROOTCERT"]}
                    if os.environ.get("POSTGRES_SSLROOTCERT")
                    else {}
                ),
            },
            "CONN_MAX_AGE": 60,
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Hasła ---------------------------------------------------------------------
# [W-02] Argon2id jako jedyny algorytm haszowania.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.Argon2PasswordHasher"]

# [W-14] min. 8 znaków, odrzucanie popularnych haseł, BEZ wymuszania znaków specjalnych.
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 8},
    },
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
]

# [W-29] axes wymaga backendu na początku listy
AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesStandaloneBackend",
    "django.contrib.auth.backends.ModelBackend",
]

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "post_list"
LOGOUT_REDIRECT_URL = "post_list"

# --- Sesja i ciasteczka --------------------------------------------------------
# [W-04] Secure + HttpOnly + SameSite. Secure wyłączamy tylko przy DEBUG (http://localhost).
SESSION_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = "Lax"
# [W-05] sesje w bazie => wylogowanie usuwa sesję po stronie serwera.
SESSION_ENGINE = "django.contrib.sessions.backends.db"
# [R-11] timeout bezczynności: sesja wygasa po 30 min bez aktywności (każde żądanie
# odświeża termin), a bezwzględnie po 8 h dzięki SESSION_ABSOLUTE_TIMEOUT.
SESSION_COOKIE_AGE = int(os.environ.get("DJANGO_SESSION_AGE", 60 * 30))
SESSION_SAVE_EVERY_REQUEST = True
SESSION_ABSOLUTE_TIMEOUT = int(os.environ.get("DJANGO_SESSION_ABSOLUTE", 60 * 60 * 8))
# [R-11] ponowne podanie hasła przy zmianie danych konta: ważność potwierdzenia
REAUTH_WINDOW_SECONDS = int(os.environ.get("DJANGO_REAUTH_WINDOW", 300))

# --- HTTPS za reverse proxy ----------------------------------------------------
# [W-11] TLS kończy się na Caddy/ALB, który ustawia X-Forwarded-Proto.
# Bezpieczne tylko dlatego, że port aplikacji NIE jest wystawiony do internetu.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = env_bool("DJANGO_SSL_REDIRECT", False)
SECURE_REDIRECT_EXEMPT = [r"^healthz$"]
# [W-30] ile zaufanych proxy stoi przed aplikacją (Caddy=1, ALB=1, ALB+Caddy=2).
# 0 = nie ufamy X-Forwarded-For (bezpośrednie połączenie). Wartość błędnie za duża
# pozwoliłaby klientowi podszyć się pod dowolne IP.
TRUSTED_PROXY_COUNT = int(os.environ.get("DJANGO_TRUSTED_PROXY_COUNT", 0))

# --- Nagłówki bezpieczeństwa [W-16] -------------------------------------------
SECURE_HSTS_SECONDS = int(os.environ.get("DJANGO_HSTS_SECONDS", 0))
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"

# [R-04] Content-Security-Policy BEZ 'unsafe-inline' (szablony nie mają inline JS/CSS).
# QR kod TOTP jest wstawiany jako data: URI, stąd img-src data:.
CONTENT_SECURITY_POLICY = {
    "DIRECTIVES": {
        "default-src": ["'none'"],
        "script-src": ["'self'"],
        "style-src": ["'self'"],
        "img-src": ["'self'", "data:"],
        "font-src": ["'self'"],
        "connect-src": ["'self'"],
        "form-action": ["'self'"],
        "frame-ancestors": ["'none'"],
        "base-uri": ["'self'"],
        "object-src": ["'none'"],
    }
}

# --- django-axes [W-29] --------------------------------------------------------
AXES_FAILURE_LIMIT = int(os.environ.get("AXES_FAILURE_LIMIT", 5))
AXES_COOLOFF_TIME = 0.25  # godziny (15 min)
AXES_LOCKOUT_PARAMETERS = [["ip_address", "username"]]  # blokada pary IP + login (AND)
AXES_RESET_ON_SUCCESS = True
AXES_LOCKOUT_TEMPLATE = "registration/locked.html"
AXES_ENABLED = not env_bool("AXES_DISABLED", False)

# --- MFA [R-03] ----------------------------------------------------------------
OTP_TOTP_ISSUER = "Secure Forum"

# --- Pliki statyczne -----------------------------------------------------------
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedStaticFilesStorage"},
}

LANGUAGE_CODE = "pl"
TIME_ZONE = "Europe/Warsaw"
USE_I18N = True
USE_TZ = True

# --- Logi ----------------------------------------------------------------------
# [W-30] logger "security": logowania (udane/nieudane), blokady, odmowy 403, zmiany
# MFA/hasła. Każdy wpis ma czas, użytkownika i prawdziwe IP. Nigdy nie logujemy
# haseł ani tokenów (log zawiera tylko login i IP).
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "plain": {"format": "%(asctime)s %(levelname)s %(name)s %(message)s"},
        "security": {"format": "%(asctime)s SECURITY %(levelname)s %(message)s"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "plain"},
        "security": {"class": "logging.StreamHandler", "formatter": "security"},
    },
    "loggers": {
        "security": {"handlers": ["security"], "level": "INFO", "propagate": False},
    },
    "root": {"handlers": ["console"], "level": "INFO"},
}
