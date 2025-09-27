# =============================================================================
# config/settings/development.py
# =============================================================================
"""
Development settings for EduNova project.
"""

from .base import *

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1', '0.0.0.0']

# Development-specific apps
INSTALLED_APPS += [
    'debug_toolbar',
    'django_extensions',
]

# Development-specific middleware
MIDDLEWARE.insert(0, 'debug_toolbar.middleware.DebugToolbarMiddleware')

# Debug Toolbar Configuration
INTERNAL_IPS = [
    '127.0.0.1',
    'localhost',
]

# Email backend for development
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Development database (SQLite for quick setup)
if config('USE_SQLITE', default=False, cast=bool):
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# Disable HTTPS redirects in development
SECURE_SSL_REDIRECT = False

# Additional CORS origins for development
CORS_ALLOWED_ORIGINS += [
    "http://localhost:8080",
    "http://127.0.0.1:8080",
]

# Development logging
LOGGING['handlers']['console']['level'] = 'DEBUG'