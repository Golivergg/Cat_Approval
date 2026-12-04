"""Regressões de lacunas e referências, sem chamadas pagas."""
import json
from unittest import TestCase
from unittest.mock import Mock, patch

from langchain_core.documents import Document
from ChatBot.services import rag


def documento(regra, clausula, texto, inicio='2026-01-01', alvo='MANUAL'):
    return Document(page_content=texto, metadata={'document_id': alvo, 'documento_alvo': alvo, 'titulo': 'FICTÍCIO', 'versao': '1.0', 'versao_regra': '1.0', 'clausula': clausula, 'pagina': 1, 'source': alvo + '.pdf', 'publicado_em': inicio, 'vigente_desde': inicio, 'vigente_ate': '', 'tipo_trecho': 'regra', 'tipo': 'complementar', 'regra_id': regra, 'errata_origem': '', 'evento': ''})


class CorrecaoRagTests(TestCase):
    def buscar(self, longa=False):
        parcial = documento('corte', '6.2', 'Uma alteração por errata só vale a partir da sua vigência.')
        principal = documento('corte', '6.2', 'O corte atual é 16h00.')
        faq = documento('faq', '4.2', 'Em divergência, segue-se 9.1. Não use a cláusula de outro manual.')
        regra = documento('prioridade', '9.1', 'A cláusula operacional prevalece sobre o resumo da FAQ.')
        futuro = documento('prioridade-futura', '9.1', 'REGRA_FUTURA_NAO_USAR', inicio='2027-01-01')
        outro = documento('outro', '9.1', 'OUTRO_DOCUMENTO_NAO_USAR', alvo='OUTRO')
        dados = [parcial, principal, faq, regra, futuro, outro]
        if longa:
            dados += [documento('corte', '6.2', 'x' * 1000 + str(n)) for n in range(40)]
        store = Mock()
        def obter(where=None, include=None, limit=None):
            itens = dados if not where else [doc for doc in dados if doc.metadata['regra_id'] == where['regra_id']]
            itens = itens[:limit] if limit else itens
            return {'documents': [d.page_content for d in itens], 'metadatas': [d.metadata for d in itens]}
        store.get.side_effect = obter
        store.similarity_search_by_vector.return_value = [parcial, faq]
        embeddings = Mock()
        embeddings.embed_query.return_value = [0.0]
        with patch.object(rag, 'atualizar_base', return_value=store):
            resultado = rag.recuperar_trechos('Qual é o corte e qual regra prevalece?', embeddings, '2026-12-04')
        return resultado, embeddings

    def test_completa_clausula_com_horario_e_mantem_um_embedding(self):
        docs, embeddings = self.buscar()
        self.assertIn('O corte atual é 16h00.', [d.page_content for d in docs])
        embeddings.embed_query.assert_called_once()

    def test_referencia_interna_nao_traz_futuro_nem_outro_documento(self):
        docs, _ = self.buscar()
        self.assertTrue(any(d.metadata['regra_id'] == 'prioridade' for d in docs))
        self.assertFalse(any(d.metadata['regra_id'] in {'prioridade-futura', 'outro'} for d in docs))

    def test_expansao_e_limitada_mesmo_em_clausula_muito_longa(self):
        docs, _ = self.buscar(longa=True)
        self.assertLessEqual(len(docs), 18)
        self.assertLessEqual(sum(len(d.page_content) for d in docs), 24000)
        self.assertLessEqual(sum(d.metadata['regra_id'] == 'corte' for d in docs), 3)

    def test_reconhecimento_de_lacuna_ativa_encaminhamento_e_oculta_fontes(self):
        doc = documento('lacuna', '11.2', 'O manual não fixa prazo final universal de entrega.')
        for conclusao in ('O manual não fixa prazo final universal de entrega.', 'Bom dia! A base não define um prazo final.', 'Não há cotação para usar: a base não fornece taxa de câmbio.', 'The manual does not specify a final delivery deadline.'):
            with self.subTest(conclusao=conclusao):
                texto = json.dumps({'status': 'respondido', 'conclusao': conclusao, 'limite': 'Regra ausente.', 'citacoes': [{'fonte': 1, 'trecho': doc.page_content}]})
                resposta = rag.validar_resposta(texto, [doc], '2026-12-04')
                self.assertEqual(resposta['status'], 'abstencao')
                self.assertTrue(resposta['encaminhar_humano'])
                self.assertEqual(resposta['citacoes'], [])

    def test_resposta_util_com_limite_complementar_nao_vira_abstencao(self):
        for conclusao in ('A carência é de 30 dias. O manual não define liquidação.', 'O manual não garante retorno financeiro.', 'Não. A idade mínima é 18 anos.', 'O prazo é de dois dias úteis para revisão inicial.'):
            self.assertFalse(rag.reconhece_lacuna(conclusao))

    def test_pedido_de_dados_nao_disfarca_regra_ausente(self):
        texto = json.dumps({'status': 'solicitar_dados', 'conclusao': 'Informe o valor convertido. O manual não fornece taxa de câmbio nem spread.', 'campos_faltantes': ['valor_bruto']})
        resposta = rag.validar_resposta(texto, [], '2026-12-04')
        self.assertEqual(resposta['status'], 'abstencao')
        self.assertTrue(resposta['encaminhar_humano'])
        self.assertNotIn('Informe', resposta['limite'])

    def test_pedido_legitimo_de_dados_continua_interativo(self):
        texto = json.dumps({'status': 'solicitar_dados', 'conclusao': 'Qual é o produto e o valor bruto da saída?', 'campos_faltantes': ['produto', 'valor_bruto']})
        resposta = rag.validar_resposta(texto, [], '2026-12-04')
        self.assertEqual(resposta['status'], 'solicitar_dados')
        self.assertFalse(resposta['encaminhar_humano'])

    def test_resposta_fundamentada_pode_omitir_ressalva_redundante(self):
        doc = documento('tarifa', '1.1', 'A tarifa é de R$ 0,00.')
        texto = json.dumps({'status': 'respondido', 'conclusao': 'A tarifa é de R$ 0,00.', 'limite': '   ', 'citacoes': [{'fonte': 1, 'trecho': doc.page_content}]})
        resposta = rag.validar_resposta(texto, [doc], '2026-12-04')
        self.assertEqual(resposta['status'], 'respondido')
        self.assertEqual(resposta['limite'], '')
        self.assertEqual(len(resposta['citacoes']), 1)
        self.assertFalse(resposta['encaminhar_humano'])

    def test_ressalva_vazia_nao_dispensa_fonte(self):
        texto = json.dumps({'status': 'respondido', 'conclusao': 'A tarifa é zero.', 'limite': '', 'citacoes': []})
        with self.assertLogs(rag.logger, level='WARNING'):
            resposta = rag.validar_resposta(texto, [], '2026-12-04')
        self.assertEqual(resposta['status'], 'abstencao')
        self.assertTrue(resposta['encaminhar_humano'])

    def test_ressalva_vazia_nao_afrouxa_formato_nem_lacuna(self):
        for status, limite in [('respondido', None), ('respondido', False), ('abstencao', ''), ('conflito', '')]:
            texto = json.dumps({'status': status, 'conclusao': 'Resultado.', 'limite': limite, 'citacoes': []})
            with self.subTest(status=status, limite=limite), self.assertLogs(rag.logger, level='WARNING'):
                resposta = rag.validar_resposta(texto, [], '2026-12-04')
            self.assertEqual(resposta['status'], 'abstencao')
            self.assertTrue(resposta['encaminhar_humano'])
