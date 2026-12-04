"""Sincroniza somente os PDFs declarados nos manifestos oficiais."""
import json
from filelock import FileLock

from django.core.management.base import BaseCommand, CommandError
from ChatBot.services import rag


class Command(BaseCommand):
    help = 'Sincroniza a base atual; --usar-api autoriza embeddings de fontes novas ou alteradas.'

    def add_arguments(self, parser):
        parser.add_argument('catalog', nargs='?', help='Argumento legado; a base atual usa os manifestos oficiais.')
        parser.add_argument('--usar-api', action='store_true')

    def handle(self, *args, **options):
        if options['catalog']:
            raise CommandError('O catálogo antigo não é usado. Cadastre PDFs nos manifestos oficiais e execute sem esse argumento.')
        if not options['usar_api']:
            raise CommandError('Use --usar-api para autorizar a indexação, que pode consumir créditos.')
        try:
            embeddings, _ = rag.carregar_modelos()
            rag.PASTA_CHROMA.parent.mkdir(parents=True, exist_ok=True)
            with FileLock(str(rag.PASTA_CHROMA.parent / 'rag.lock'), timeout=60):
                base = rag.atualizar_base(embeddings)
                total = len(base.get(include=['metadatas'])['ids'])
        except Exception as falha:
            raise CommandError(f'Indexação indisponível ({type(falha).__name__}); detalhes privados foram omitidos.') from None
        self.stdout.write(json.dumps({'status': 'indexacao_concluida', 'trechos': total}, ensure_ascii=False))
