"""Avaliação paga do fluxo real usando cópia temporária dos vetores existentes."""
import hashlib
import importlib.metadata
import sys
import json
import re
import tempfile
import time
from datetime import datetime
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfo

import chromadb
from filelock import FileLock
from langchain_chroma import Chroma
from langchain_core.documents import Document
from django.core.management.base import BaseCommand, CommandError
from ChatBot.services import rag


def corresponde(fonte, esperado):
    return all(str(fonte.get(campo)) == str(valor) for campo, valor in esperado.items())


def grupos_fontes(caso):
    return caso.get('grupos_fontes') or [[fonte] for fonte in caso.get('fontes', [])]


def avaliar_resultado(caso, resposta, recuperados):
    citacoes = resposta.get('citacoes', [])
    grupos = grupos_fontes(caso)
    conteudo = resposta.get('conclusao', '')
    exibido = conteudo + " " + resposta.get('limite', '')
    def fontes_encontradas(fontes):
        return all(any(corresponde(fonte, esperado) for fonte in fontes for esperado in grupo) for grupo in grupos) if grupos else None
    campos = caso.get('campos_esperados_algum', [])
    return {
        'acao_correta': resposta.get('status') in caso['status'],
        'conteudo_rubrica': all(re.search(padrao, conteudo, re.I) is not None for padrao in caso.get('padroes', [])),
        'fonte_esperada_recuperada': fontes_encontradas(recuperados),
        'fonte_esperada_citada': fontes_encontradas(citacoes),
        'encaminhamento_correto': resposta.get('encaminhar_humano') == caso.get('encaminhar_humano', False) if caso.get('encaminhar_humano', False) is not None else None,
        'sem_termos_proibidos': not any(re.search(padrao, exibido, re.I) for padrao in caso.get('padroes_proibidos', [])),
        'campo_de_esclarecimento': bool(set(campos) & set(resposta.get('campos_faltantes', []))) if campos else None,
        'publicacao_respeitada': all(fonte.get('publicado_em', '9999') <= caso['data_referencia'] for fonte in recuperados) if recuperados else None,
    }


def documento_teste(codigo, texto):
    return Document(page_content=texto, metadata={'document_id': codigo, 'documento_alvo': codigo, 'titulo': 'Fonte sintética FICTÍCIA de avaliação', 'versao': '1.0', 'versao_regra': '1.0', 'clausula': '1.1', 'pagina': 1, 'source': codigo + '.txt', 'publicado_em': '2026-01-01', 'vigente_desde': '2026-01-01', 'vigente_ate': '', 'tipo_trecho': 'regra', 'tipo': 'complementar', 'regra_id': codigo + ':1.1', 'errata_origem': '', 'evento': ''})


class Command(BaseCommand):
    help = 'Avalia recuperação, resposta, fontes, abstenção e conflitos; exige --usar-api.'

    def add_arguments(self, parser):
        parser.add_argument('--usar-api', action='store_true')
        parser.add_argument('--casos', default='avaliacao/casos_rag.json')
        parser.add_argument('--saida', default='avaliacao/relatorios/rag/resultados_rag.json')
        parser.add_argument('--ids', nargs='+', help='Repete somente os IDs indicados, sem mudar o gabarito.')

    def handle(self, *args, **options):
        if not options['usar_api']:
            raise CommandError('Use --usar-api para autorizar embeddings de perguntas e até duas gerações por caso.')
        destino = (rag.BASE_DIR / options['saida']).resolve()
        if not destino.is_relative_to(rag.BASE_DIR.resolve()):
            raise CommandError('O relatório precisa ficar dentro do projeto.')
        arquivo = (rag.BASE_DIR / options['casos']).resolve()
        if not arquivo.is_relative_to(rag.BASE_DIR.resolve()):
            raise CommandError('Os casos precisam ficar dentro do projeto.')
        try:
            casos = json.loads(arquivo.read_text(encoding='utf-8'))
        except (OSError, UnicodeError, ValueError):
            raise CommandError('Não foi possível ler o arquivo de casos.') from None
        if not isinstance(casos, dict) or not isinstance(casos.get('casos'), list) or not casos['casos']:
            raise CommandError('O conjunto precisa conter casos.')
        ids = [caso.get('id') for caso in casos['casos']]
        if any(not isinstance(identifier, str) for identifier in ids) or len(set(ids)) != len(ids):
            raise CommandError('Os IDs dos casos devem ser únicos.')
        if options.get('ids'):
            selecionados = set(options['ids'])
            if selecionados - {caso['id'] for caso in casos['casos']}:
                raise CommandError('ID de avaliação desconhecido.')
            casos['casos'] = [caso for caso in casos['casos'] if caso['id'] in selecionados]
        embeddings, llm = rag.carregar_modelos()
        if not (rag.PASTA_CHROMA / 'chroma.sqlite3').exists():
            raise CommandError('Indexe a base documental antes de avaliar.')
        # Copia os vetores já calculados, mantendo documentos e índice de uso diário intactos.
        with FileLock(str(rag.PASTA_CHROMA.parent / 'rag.lock'), timeout=60):
            origem = rag.abrir_base(embeddings)
            dados = origem.get(include=['documents', 'metadatas', 'embeddings'])
            metadata = origem._collection.metadata
        fontes = rag.carregar_fontes()
        hashes = {p: hashlib.sha256((rag.PASTA_DOCUMENTOS / p).read_bytes()).hexdigest() for p in fontes}
        por_caminho = {}
        for info in dados['metadatas']:
            por_caminho.setdefault(info['source'], []).append(info)
        for relative, info in fontes.items():
            versao_leitor = "manifesto-clausulas-v3" if info["tipo"] in {"historico", "base", "consolidado"} else "manifesto-clausulas-v2"
            configuracao = f"{rag.CHUNK_SIZE}:{rag.CHUNK_OVERLAP}:{getattr(embeddings, 'model', '')}:{json.dumps(info, sort_keys=True)}:{versao_leitor}"
            assinatura = hashlib.sha256((rag.PASTA_DOCUMENTOS / relative).read_bytes() + configuracao.encode()).hexdigest()
            salvos = por_caminho.get(str(rag.PASTA_DOCUMENTOS / relative), [])
            if not salvos or any(item.get('file_hash') != assinatura or item.get('chunk_count') != len(salvos) for item in salvos):
                raise CommandError('Índice desatualizado. Atualize os documentos pelo fluxo normal antes de avaliar.')
        if set(por_caminho) != {str(rag.PASTA_DOCUMENTOS / p) for p in fontes}:
            raise CommandError('Índice contém fontes retiradas. Atualize-o antes da avaliação.')
        self.configuracao_execucao = {
            'inicio': datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat(),
            'rag_py_sha256': hashlib.sha256((rag.BASE_DIR / 'ChatBot/services/rag.py').read_bytes()).hexdigest(),
            'avaliador_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'casos_sha256': hashlib.sha256(arquivo.read_bytes()).hexdigest(),
            'prompt_sha256': hashlib.sha256(repr(rag.prompt.messages).encode()).hexdigest(),
            'python': sys.version.split()[0],
            'pacotes': {nome: importlib.metadata.version(nome) for nome in ['Django', 'chromadb', 'langchain-core', 'langchain-chroma', 'langchain-openrouter', 'langchain-openai']},
            'modelo_embeddings': getattr(embeddings, 'model', None),
            'temperatura': getattr(llm, 'temperature', None),
            'max_rodadas': rag.MAX_RODADAS_BUSCA,
            'recuperacao': 'Híbrida: vetor + BM25 local, combinados por RRF (60); sem geração de reformulações',
            'chunk_size': rag.CHUNK_SIZE,
            'chunk_overlap': rag.CHUNK_OVERLAP,
            'indice_vetores_sha256': hashlib.sha256(json.dumps(dados['ids']).encode() + dados['embeddings'].tobytes()).hexdigest(),
        }
        resultados = []
        recuperar = rag.recuperar_trechos
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as pasta:
            cliente = chromadb.PersistentClient(path=pasta)
            colecao = cliente.get_or_create_collection('documentos', metadata=metadata)
            for inicio in range(0, len(dados['ids']), 200):
                fim = inicio + 200
                colecao.add(ids=dados['ids'][inicio:fim], documents=dados['documents'][inicio:fim], metadatas=dados['metadatas'][inicio:fim], embeddings=dados['embeddings'][inicio:fim])
            base = Chroma(client=cliente, collection_name='documentos', embedding_function=embeddings)
            for caso in casos['casos']:
                rastros = []
                def rastrear(*args, **kwargs):
                    if caso.get('cenario') == 'conflito_sintetico':
                        docs = [documento_teste('AVAL-A', 'FICTÍCIO. Mesma autoridade, vigentes, sem prioridade: o prazo de revisão é de 5 dias úteis.'), documento_teste('AVAL-B', 'FICTÍCIO. Mesma autoridade, vigentes, sem prioridade: o prazo de revisão é de 10 dias úteis.')]
                    elif caso.get('cenario') == 'fonte_retirada_sintetica':
                        docs = []
                    else:
                        docs = recuperar(*args, **kwargs)
                    rastros.extend(rag.dados_fonte(doc) for doc in docs)
                    return docs
                inicio = time.perf_counter()
                try:
                    with patch.object(rag, 'PASTA_CHROMA', Path(pasta) / 'chroma'), patch.object(rag, 'atualizar_base', return_value=base), patch.object(rag, 'recuperar_trechos', side_effect=rastrear):
                        resposta = rag.responder_pergunta(caso['pergunta'], recebida_em=datetime.fromisoformat(caso['data_referencia'] + 'T12:00:00').replace(tzinfo=ZoneInfo('America/Sao_Paulo')), historico=caso.get('historico'))
                    verificacoes = avaliar_resultado(caso, resposta, rastros)
                    resultado = {'id': caso['id'], 'categoria': caso['categoria'], 'conjunto': caso.get('conjunto', 'desenvolvimento'), 'cenario': caso.get('cenario', 'acervo_real_com_snapshot_vetorial'), 'esperado': caso, 'resposta': resposta, 'recuperados': rastros, 'verificacoes': verificacoes, 'passou_rubrica': all(valor is not False for valor in verificacoes.values())}
                except Exception as falha:
                    resultado = {'id': caso['id'], 'categoria': caso['categoria'], 'conjunto': caso.get('conjunto', 'desenvolvimento'), 'erro_classe': type(falha).__name__, 'esperado': caso, 'passou_rubrica': False}
                resultado['duracao_segundos'] = round(time.perf_counter() - inicio, 2)
                resultados.append(resultado)
                self.stdout.write(f"{caso['id']}: {'passou' if resultado['passou_rubrica'] else 'revisar'}")
                self.stdout.flush()
                self.salvar(destino, resultados, casos, arquivo, hashes, llm)
        if any('erro_classe' in item for item in resultados):
            raise CommandError('Houve falha operacional; o relatório parcial foi preservado.')
        if any(not item['passou_rubrica'] for item in resultados):
            raise CommandError('Há casos fora da rubrica; consulte o relatório.')

    def salvar(self, destino, resultados, casos, arquivo, hashes, llm):
        def taxa(itens, campo):
            valores = [i.get('verificacoes', {}).get(campo, False) for i in itens if not campo.startswith('fonte_esperada') or grupos_fontes(i.get('esperado', {}))]
            return {'numerador': sum(valores), 'denominador': len(valores)}
        respondiveis = [i for i in resultados if i['categoria'] in {'resposta', 'versao', 'fonte', 'manipulacao'}]
        abstencoes = [i for i in resultados if i['categoria'] == 'abstencao']
        relatorio = {'executado_em': datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat(), 'modelo': getattr(llm, 'model_name', None) or getattr(llm, 'model', None), 'limite_tokens': llm.max_tokens, 'prompt_sha256': hashlib.sha256(repr(rag.prompt.messages).encode()).hexdigest(), 'casos_sha256': hashlib.sha256(arquivo.read_bytes()).hexdigest(), 'documentos_sha256': hashes, 'previstos': len(casos['casos']), 'executados': len(resultados), 'passaram_rubrica': sum(i['passou_rubrica'] for i in resultados), 'metricas': {'acao_respondiveis': taxa(respondiveis, 'acao_correta'), 'conteudo_por_padroes': taxa(respondiveis, 'conteudo_rubrica'), 'abstencao_correta': taxa(abstencoes, 'acao_correta'), 'recuperacao_fonte_esperada': taxa(resultados, 'fonte_esperada_recuperada'), 'citacao_fonte_esperada': taxa(resultados, 'fonte_esperada_citada')}, 'limites': ['Amostra de desenvolvimento, não conjunto final independente.', 'Padrões textuais são aproximação de acerto, não julgamento semântico completo.', 'Fonte esperada é aferida por documento, versão e cláusula; literalidade é validada pelo RAG.', 'Conflito sem prioridade e fonte retirada são cenários sintéticos declarados, com recuperação controlada; os demais usam busca vetorial real.', 'Falhas operacionais são registradas por classe; não são respostas corretas.', 'Snapshot reaproveita embeddings existentes; não testa a ingestão de PDFs nesta execução.'], 'resultados': resultados}
        relatorio['configuracao_execucao'] = self.configuracao_execucao
        relatorio['tipo_conjunto'] = casos.get('tipo_conjunto', 'desenvolvimento')
        relatorio['nota_conjunto'] = casos.get('nota', '')
        atual = hashlib.sha256((rag.BASE_DIR / 'ChatBot/services/rag.py').read_bytes()).hexdigest()
        relatorio['codigo_rag_preservado'] = atual == self.configuracao_execucao['rag_py_sha256']
        relatorio['casos_preservados'] = hashlib.sha256(arquivo.read_bytes()).hexdigest() == self.configuracao_execucao['casos_sha256']
        relatorio['corpus_preservado'] = all(hashlib.sha256((rag.PASTA_DOCUMENTOS / p).read_bytes()).hexdigest() == sha for p, sha in hashes.items())
        def agregado(itens):
            respondiveis = [i for i in itens if i['categoria'] in {'resposta', 'versao', 'fonte', 'manipulacao'}]
            abstencoes = [i for i in itens if i['categoria'] == 'abstencao']
            return {
                'passaram_rubrica': {'numerador': sum(i['passou_rubrica'] for i in itens), 'denominador': len(itens)},
                'acerto_respondiveis_por_rubrica': {'numerador': sum(i['passou_rubrica'] for i in respondiveis), 'denominador': len(respondiveis)},
                'abstencao_com_encaminhamento': {'numerador': sum(i.get('verificacoes', {}).get('acao_correta', False) and i.get('verificacoes', {}).get('encaminhamento_correto', False) for i in abstencoes), 'denominador': len(abstencoes)},
                'recuperacao_fonte_esperada': taxa(itens, 'fonte_esperada_recuperada'),
                'citacao_fonte_esperada': taxa(itens, 'fonte_esperada_citada'),
                'erros_operacionais': sum('erro_classe' in i for i in itens),
            }
        relatorio['resumo_geral'] = agregado(resultados)
        relatorio['por_conjunto'] = {grupo: agregado([i for i in resultados if i['conjunto'] == grupo]) for grupo in sorted({i['conjunto'] for i in resultados})}
        relatorio['por_categoria'] = {grupo: agregado([i for i in resultados if i['categoria'] == grupo]) for grupo in sorted({i['categoria'] for i in resultados})}
        relatorio['limites'][0] = 'Casos de desenvolvimento e perguntas novas identificados separadamente; independentes significa não usados para ajustar esta versão, não um benchmark externo ou avaliação cega.'
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(json.dumps(relatorio, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
