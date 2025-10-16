from django.apps import AppConfig

class ChorvaConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'chorva'

    def ready(self):
        # Bu qator endi butun 'chorva/signals/' paketini import qiladi
        import chorva.signals
