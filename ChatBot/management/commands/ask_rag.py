"""Consulta o mesmo RAG usado pela aplicação Django."""
import json
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from django.core.management.base import BaseCommand, CommandError
from ChatBot.services import rag


class Command(BaseCommand):
    help = 'Consulta o RAG atual; pode consumir embeddings da pergunta e tokens da LLM.'

    def add_arguments(self, parser):
        parser.add_argument('question')
        parser.add_argument('--date', '--data-referencia', dest='reference_date', type=date.fromisoformat)
        parser.add_argument('--data-evento', type=date.fromisoformat)

    def handle(self, *args, **options):
        referencia, evento = options['reference_date'], options['data_evento']
        recebida = datetime.combine(referencia, time(12), tzinfo=ZoneInfo('America/Sao_Paulo')) if referencia else None
        if evento and evento > (referencia or datetime.now(ZoneInfo('America/Sao_Paulo')).date()):
            raise CommandError('A data do evento não pode ser posterior à referência.')
        try:
            resposta = rag.responder_pergunta(options['question'], recebida_em=recebida, data_evento=evento.isoformat() if evento else None)
        except Exception as falha:
            raise CommandError(f'Consulta indisponível ({type(falha).__name__}); detalhes privados foram omitidos.') from None
        self.stdout.write(json.dumps(resposta, ensure_ascii=False, indent=2))
