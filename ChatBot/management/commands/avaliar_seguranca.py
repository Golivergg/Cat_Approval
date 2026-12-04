"""Executa testes isolados e salva evidências sem tracebacks nem segredos."""
import hashlib
import json
import time
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.test.runner import DiscoverRunner


class Command(BaseCommand):
    help = 'Executa a suíte local em banco de teste e gera relatório de segurança, sem API.'

    def add_arguments(self, parser):
        parser.add_argument('--saida', default='avaliacao/relatorios/seguranca/resultados_seguranca.json')

    def handle(self, *args, **options):
        raiz = Path(settings.BASE_DIR).resolve()
        destino = (raiz / options['saida']).resolve()
        if not destino.is_relative_to(raiz):
            raise CommandError('O relatório precisa ficar dentro do projeto.')
        itens, medicoes = [], []
        class Resultado(unittest.TextTestResult):
            def registrar(self, test, status):
                itens.append({'teste': test.id(), 'status': status})
                medicoes.extend(getattr(test, 'medicoes', []))
            def addSuccess(self, test):
                super().addSuccess(test)
                self.registrar(test, 'passou')
            def addFailure(self, test, err):
                super().addFailure(test, err)
                self.registrar(test, 'falhou')
            def addError(self, test, err):
                super().addError(test, err)
                self.registrar(test, 'erro')
            def addSubTest(self, test, subtest, err):
                super().addSubTest(test, subtest, err)
                if err is not None:
                    self.registrar(subtest, 'falhou')
            def addSkip(self, test, reason):
                super().addSkip(test, reason)
                self.registrar(test, 'ignorado')
        class Executor(DiscoverRunner):
            def get_resultclass(self):
                return Resultado
        inicio = time.perf_counter()
        falhas = Executor(verbosity=1, interactive=False, buffer=True).run_tests(['ChatBot'])
        grupos = {}
        for item in itens:
            modulo = item['teste'].rsplit('.', 2)[0]
            grupo = grupos.setdefault(modulo, {'passaram': 0, 'total': 0})
            grupo['total'] += 1
            grupo['passaram'] += item['status'] == 'passou'
        fontes = sorted((raiz / 'ChatBot').rglob('*.py'))
        assinatura = hashlib.sha256()
        for fonte in fontes:
            assinatura.update(fonte.relative_to(raiz).as_posix().encode() + fonte.read_bytes())
        relatorio = {'executado_em': datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat(), 'duracao_segundos': round(time.perf_counter() - inicio, 2), 'modo': 'Banco Django de teste separado; IA simulada; sem chamadas pagas.', 'codigo_chatbot_sha256': assinatura.hexdigest(), 'limites_publicos': settings.LIMITES_PUBLICOS, 'regras_auditoria': settings.AUDITORIA_SEGURANCA, 'passaram': sum(i['status'] == 'passou' for i in itens), 'total': len(itens), 'falhas_executor': falhas, 'por_modulo': grupos, 'perfis_carga': medicoes, 'testes': itens, 'limites_da_avaliacao': ['Testes não provam ausência de vulnerabilidades.', 'Tempos locais com IA simulada não medem capacidade do servidor nem latência da API.', 'Perfis legítimos são hipóteses sintéticas, não uma taxa real de falsos positivos.', 'Concorrência usa SQLite de teste: 503 indica contenção, preservando bloqueio de chamadas.', 'Infraestrutura, HTTPS real, backups, permissões dos arquivos e rede de produção exigem validação após implantação.']}
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(json.dumps(relatorio, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        self.stdout.write(f"Relatório: {destino}; passaram {relatorio['passaram']}/{relatorio['total']}.")
        if falhas:
            raise CommandError('A avaliação encontrou falhas; consulte o relatório e a saída dos testes.')
