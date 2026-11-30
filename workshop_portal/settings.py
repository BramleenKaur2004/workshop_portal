"""
Django settings for workshop_portal project.
Configured for local development (SQLite) and production (PostgreSQL, WhiteNoise, Render).
"""

from pathlib import Path
from decouple import config, Csv
import dj_database_url

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Security settings from environment
SECRET_KEY = config('SECRET_KEY', default='django-insecure-dev-key-workshop-portal-2026')
DEBUG = config('DEBUG', default=True, cast=bool)

# Host configuration (automatically includes Render domains and hostnames)
render_host = config('RENDER_EXTERNAL_HOSTNAME', default=None)
default_hosts = 'localhost,127.0.0.1,[::1],.onrender.com'
allowed_hosts_config = config('ALLOWED_HOSTS', default=default_hosts, cast=Csv())
ALLOWED_HOSTS = list(allowed_hosts_config)
if render_host and render_host not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(render_host)
if '.onrender.com' not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append('.onrender.com')

# CSRF Trusted Origins (essential for production e.g., Render domains)
default_csrf = 'http://localhost:8000,http://127.0.0.1:8000,https://*.onrender.com'
csrf_trusted = config('CSRF_TRUSTED_ORIGINS', default=default_csrf, cast=Csv())
CSRF_TRUSTED_ORIGINS = [origin.strip() for origin in csrf_trusted if origin.strip()]
if render_host:
    render_origin = f"https://{render_host}"
    if render_origin not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(render_origin)

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Project applications
    'accounts.apps.AccountsConfig',
    'workshops.apps.WorkshopsConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'workshop_portal.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.media',
            ],
        },
    },
]

WSGI_APPLICATION = 'workshop_portal.wsgi.application'

# Database configuration
# Uses SQLite locally by default, or DATABASE_URL if provided (PostgreSQL in production)
DATABASE_URL = config('DATABASE_URL', default=None)
if DATABASE_URL and str(DATABASE_URL).strip():
    DATABASES = {
        'default': dj_database_url.config(
            default=str(DATABASE_URL).strip(),
            conn_max_age=600,
            conn_health_checks=True,
        )
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

# WhiteNoise storage for compressed and cached static files
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
            if DEBUG
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        ),
    },
}

# Media files (User uploaded profile photos)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Optional Cloudinary Storage support for persistent media in production
USE_CLOUDINARY = config('USE_CLOUDINARY', default=False, cast=bool)
CLOUDINARY_URL = config('CLOUDINARY_URL', default=None)

if USE_CLOUDINARY or CLOUDINARY_URL:
    try:
        import cloudinary
        import cloudinary_storage
        INSTALLED_APPS.insert(0, 'cloudinary_storage')
        INSTALLED_APPS.insert(1, 'cloudinary')
        STORAGES["default"] = {
            "BACKEND": "cloudinary_storage.storage.MediaCloudinaryStorage",
        }
    except ImportError:
        pass

# Production security headers when running with DEBUG=False
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SECURE_SSL_REDIRECT = config('SECURE_SSL_REDIRECT', default=False, cast=bool)
    SESSION_COOKIE_SECURE = config('SESSION_COOKIE_SECURE', default=False, cast=bool)
    CSRF_COOKIE_SECURE = config('CSRF_COOKIE_SECURE', default=False, cast=bool)

# Authentication URLs
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'workshops:workshop_list'
LOGOUT_REDIRECT_URL = 'workshops:workshop_list'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
