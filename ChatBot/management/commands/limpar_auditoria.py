"""Remove apenas eventos que ultrapassaram a retenção configurada."""
from datetime import timedelta
from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone
from ChatBot.models import EventoSeguranca


class Command(BaseCommand):
    help = "Remove eventos de segurança mais antigos que a retenção configurada."

    def handle(self, *args, **options):
        corte = timezone.now() - timedelta(days=settings.AUDITORIA_SEGURANCA['RETENCAO_DIAS'])
        total = 0
        while True:
            ids = list(EventoSeguranca.objects.filter(criado_em__lt=corte).values_list('pk', flat=True)[:1000])
            if not ids:
                break
            _, detalhes = EventoSeguranca.objects.filter(pk__in=ids).delete()
            total += detalhes.get(EventoSeguranca._meta.label, 0)
        self.stdout.write(f"Eventos fora da retenção removidos: {total}.")
