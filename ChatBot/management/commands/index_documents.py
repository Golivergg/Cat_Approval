"""Uso: python manage.py index_documents documents/catalog.json"""

from dataclasses import asdict
import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from ChatBot.services.rag.config import RagConfig
from ChatBot.services.rag.indexing import index_documents


class Command(BaseCommand):
    help = "Sincroniza documentos com o Chroma, sem reprocessar arquivos inalterados."

    def add_arguments(self, parser):
        parser.add_argument("catalog", type=Path)

    def handle(self, *args, **options):
        try:
            report = index_documents(options["catalog"], RagConfig.from_env())
        except (ValueError, OSError, RuntimeError) as error:
            raise CommandError(str(error)) from error
        self.stdout.write(json.dumps(asdict(report), ensure_ascii=False))
