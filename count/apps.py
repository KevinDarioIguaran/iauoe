from django.apps import AppConfig


class CountConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'count'
    verbose_name = "Contador"

    def ready(self):
        from . import signals