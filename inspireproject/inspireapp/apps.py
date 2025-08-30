from django.apps import AppConfig


class InspireappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'inspireapp'

    def ready(self):
        from . import signals
