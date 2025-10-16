from pathlib import Path
import os
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")  # .env ni yuklash

# --- Security / Debug ---
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
DEBUG = os.getenv("DEBUG", "True") == "True"

# Dev/LAN uchun minimal ruxsat etilgan xostlar
ALLOWED_HOSTS = [h.strip() for h in os.getenv("ALLOWED_HOSTS", "127.0.0.1,localhost,192.168.2.70").split(",") if h.strip()]

# CSRF (Swagger va front uchun kerak bo‘lishi mumkin)
CSRF_TRUSTED_ORIGINS = [o.strip() for o in os.getenv(
    "CSRF_TRUSTED_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173,http://192.168.2.70:3000,http://192.168.2.70:5173"
).split(",") if o.strip()]

# --- Apps ---
INSTALLED_APPS = [
    "jazzmin",

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "rest_framework",
    "rest_framework.authtoken",
    "django_filters",
    "corsheaders",
    "drf_yasg",

    "chorva.apps.ChorvaConfig",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",  # CORS oldinda bo‘lsin
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    # Agar sizda haqiqatan shu middleware bo‘lsa, qoldiring, bo‘lmasa olib tashlang:
    "core.middleware.ThreadLocalMiddleware",
]

ROOT_URLCONF = "ferma_backend.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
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

WSGI_APPLICATION = "ferma_backend.wsgi.application"

# --- Database (SQLite dev uchun) ---
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / os.getenv("DB_NAME", "db.sqlite3"),
    }
}
# Neon Postgresga o‘tmoqchi bo‘lsangiz, bu blokni almashtiramiz.

# --- Password validators ---
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# --- DRF ---
REST_FRAMEWORK = {
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
}

# --- Jazzmin ---
JAZZMIN_SETTINGS = {
    "site_title": "Ferma Boshqaruvi",
    "site_header": "Ferma Boshqaruvi",
    "site_brand": "Mening Fermam",
    "welcome_sign": "Xush kelibsiz!",
    "copyright": "Ferma Boshqaruv Tizimi",
    "topmenu_links": [
        {"name": "Bosh Sahifa",  "url": "admin:index"},
        {"app": "chorva"},
        {"name": "Saytni ko'rish", "url": "http://localhost:3000/", "new_window": True},
    ],
    "order_with_respect_to": [
        "chorva.DaromadTranzaksiya",
        "chorva.XarajatTranzaksiya",
        "chorva.OtkazmaTranzaksiya",
        "chorva.Qarz",
        "chorva.Employee",
        "chorva.EmployeeTxn",
        "chorva.Animal",
        "chorva.AnimalGroup",
        "chorva.MilkYield",
        "chorva.WeightRecord",
        "chorva.FeedingRecord",
        "chorva.BreedingRecord",
        "chorva.HealthRecord",
        "chorva.CalvingRecord",
        "chorva.InventoryItem",
        "chorva.StockMovement",
        "chorva.PriceList",
        "chorva.PriceEntry",
        "chorva.Mahsulot",
        "chorva.Kassa",
        "chorva.Hisob",
        "chorva.Kontragent",
        "chorva.AuditLog",
        "auth.User",
        "auth.Group",
    ],
    "icons": {
        "auth.Group": "fas fa-users-cog",
        "auth.User": "fas fa-user",
        "chorva.DaromadTranzaksiya": "fas fa-plus-circle",
        "chorva.XarajatTranzaksiya": "fas fa-minus-circle",
        "chorva.OtkazmaTranzaksiya": "fas fa-exchange-alt",
        "chorva.Qarz": "fas fa-hand-holding-usd",
        "chorva.Employee": "fas fa-id-card",
        "chorva.EmployeeTxn": "fas fa-receipt",
        "chorva.Animal": "fas fa-paw",
        "chorva.MilkYield": "fas fa-blender",
    },
}

# --- I18N / TZ ---
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Tashkent"  # << o‘zgartirildi
USE_I18N = True
USE_TZ = True

# --- Static / Media ---
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

# --- CORS ---
CORS_ALLOWED_ORIGINS = [o.strip() for o in os.getenv(
    "CORS_ALLOWED_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173,http://192.168.2.70:3000,http://192.168.2.70:5173"
).split(",") if o.strip()]
CORS_ALLOW_CREDENTIALS = True

# --- Swagger ---
SWAGGER_SETTINGS = {
    "USE_SESSION_AUTH": False,
    "SECURITY_DEFINITIONS": {
        "Token": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "DRF Token format: `Token <your_token>`",
        },
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
