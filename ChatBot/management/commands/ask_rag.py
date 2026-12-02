"""Uso: python manage.py ask_rag "Pergunta" --date 2026-11-30"""

from datetime import date
import json

from django.core.management.base import BaseCommand, CommandError

from ChatBot.services.rag.service import ask
from ChatBot.services.rag.config import RagConfig


class Command(BaseCommand):
    help = "Consulta documentos vigentes e retorna resposta com citações."

    def add_arguments(self, parser):
        parser.add_argument("question")
        parser.add_argument("--date", dest="reference_date", type=date.fromisoformat, required=True)

    def handle(self, *args, **options):
        reference_date = options["reference_date"]
        try:
            answer = ask(
                options["question"], reference_date, RagConfig.from_env(),
            )
        except (ValueError, OSError, RuntimeError) as error:
            raise CommandError(str(error)) from error
        self.stdout.write(json.dumps(answer, ensure_ascii=False, indent=2))
