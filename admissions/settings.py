import os
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'myintsoebhone976@gmail.com'
EMAIL_HOST_PASSWORD = 'kosxwgwmyyoxrxgb'
DEFAULT_FROM_EMAIL = 'Kan Zun Ahin School <myintsoebhone976@gmail.com>'