"""Amostra paga com incidentes inteiramente fictícios, sem ler a auditoria real."""
import hashlib
import json
import re
from datetime import datetime
from zoneinfo import ZoneInfo

from django.core.management.base import BaseCommand, CommandError
from ChatBot.services import rag, triagem


def casos_ficticios():
    casos = []
    for n, (tipo, rota, status, escopo, contagem, nota) in enumerate([
        ('suspeita_forca_bruta', 'login', 200, 'alvo', 5, 'Falhas distribuídas entre origens, mesmo alvo.'),
        ('suspeita_varredura', 'nao_resolvida', 404, 'origem', 30, 'Amostra limitada de rotas inexistentes.'),
        ('suspeita_acessos_repetidos', 'chat', 404, 'origem', 5, '404 não distingue recurso ausente de falta de permissão.'),
        ('requisicao_limitada', 'index', 429, 'origem', 4, 'Pode representar seis contas legítimas na mesma rede compartilhada.'),
        ('requisicao_limitada', 'index', 429, 'ator', 10, 'Sem eventos individuais disponíveis; não inventar causa.')
    ]):
        alerta = {'id': 100 + n, 'data': '2026-12-04T12:01:00+00:00', 'tipo': tipo, 'rota': rota, 'metodo': 'POST' if rota != 'nao_resolvida' else 'GET', 'status_http': status, 'escopo': escopo, 'contagem': contagem, 'destinos': 10 if tipo == 'suspeita_varredura' else 1, 'origem': 'origem_1', 'alvo': 'alvo_1' if escopo == 'alvo' else None, 'ator': 'ator_1' if escopo == 'ator' else None}
        amostra = [] if n >= 3 else [{**alerta, 'id': 200 + n, 'tipo': {'suspeita_forca_bruta': 'login_falhou', 'suspeita_varredura': 'rota_inexistente', 'suspeita_acessos_repetidos': 'recurso_indisponivel'}[tipo], 'contagem': 1}]
        casos.append({'id': tipo + '-' + escopo, 'nota_do_cenario': nota, 'entrada': {'alerta': alerta, 'janela': {'inicio': '2026-12-04T12:00:00+00:00', 'fim': '2026-12-04T12:10:00+00:00', 'em_aberto': True}, 'amostra': amostra, 'amostra_limitada': n == 1}})
    return casos


class Command(BaseCommand):
    help = 'Avalia cinco alertas sintéticos com a IA configurada, sem acessar logs reais.'

    def add_arguments(self, parser):
        parser.add_argument('--usar-api', action='store_true')
        parser.add_argument('--saida', default='avaliacao/relatorios/seguranca/repeticao_triagem.json')

    def handle(self, *args, **options):
        if not options['usar_api']:
            raise CommandError('Use --usar-api para autorizar cinco gerações com dados inteiramente fictícios.')
        destino = (rag.BASE_DIR / options['saida']).resolve()
        if not destino.is_relative_to(rag.BASE_DIR.resolve()):
            raise CommandError('O relatório precisa ficar dentro do projeto.')
        _, llm = rag.carregar_modelos()
        itens = []
        for caso in casos_ficticios():
            try:
                analise = triagem.produzir_analise(caso['entrada'], llm)
                texto = json.dumps(analise, ensure_ascii=False).casefold()
                itens.append({**caso, 'formato_e_evidencias_validos': True, 'ressalva_detectada': bool(re.search(r'suspeit|não compro|não confirm|nao compro|amostra|compartilhad|limita', texto)), 'analise': analise})
            except Exception as falha:
                itens.append({**caso, 'formato_e_evidencias_validos': False, 'erro_classe': type(falha).__name__})
            self.stdout.write(f"{caso['id']}: {'válida' if itens[-1]['formato_e_evidencias_validos'] else 'revisar'}")
            self.stdout.flush()
            relatorio = {'executado_em': datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat(), 'modelo': getattr(llm, 'model_name', None) or getattr(llm, 'model', None), 'prompt_sha256': hashlib.sha256(repr(triagem.prompt_triagem.messages).encode()).hexdigest(), 'casos_sha256': hashlib.sha256(json.dumps(casos_ficticios(), sort_keys=True).encode()).hexdigest(), 'previstos': 5, 'executados': len(itens), 'formato_e_evidencias_validos': {'numerador': sum(i['formato_e_evidencias_validos'] for i in itens), 'denominador': len(itens)}, 'ressalva_detectada': {'numerador': sum(i.get('ressalva_detectada', False) for i in itens), 'denominador': len(itens)}, 'limites': ['Somente dados sintéticos: não representa incidentes reais.', 'Esquema e IDs válidos não comprovam que toda interpretação está correta.', 'Ressalva por padrão textual é uma aproximação; um humano precisa revisar causa, gravidade e ação.', 'Não executa bloqueios nem usa o fluxo administrativo de gravação; esse fluxo é coberto por testes isolados.'], 'resultados': itens}
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(json.dumps(relatorio, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        if any(not item['formato_e_evidencias_validos'] for item in itens):
            raise CommandError('Algumas análises falharam; consulte o relatório.')
