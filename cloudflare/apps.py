from django.apps import AppConfig
from django.db.models.signals import post_migrate


class CloudflareConfig(AppConfig):
    name = 'cloudflare'

    def ready(self):
        from .compat import POSTGRES
        if not POSTGRES:
            from .guards import install_after_migrate
            post_migrate.connect(install_after_migrate, sender=self, dispatch_uid='sarhad-guards')
