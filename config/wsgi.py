import os
from django.core.wsgi import get_wsgi_application

from .observability import configure_sentry

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
configure_sentry()
application = get_wsgi_application()
