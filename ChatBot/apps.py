from django.apps import AppConfig


class ChatbotConfig(AppConfig):
    default_auto_field = 'django.db.models.AutoField'
    name = 'ChatBot'

    def ready(self):
        from . import checks  # Registra verificações do comando check --deploy.
