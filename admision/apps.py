from django.apps import AppConfig


class AdmisionConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'admision'
    verbose_name = 'CRM Admisión 360'

    def ready(self):
        import admision.signals