"""Agente de consulta com decisões simuladas, sem API paga."""
import json
import tempfile
from datetime import datetime
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from zoneinfo import ZoneInfo

from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from ChatBot.services import rag


class AgenteTests(TestCase):
    def setUp(self):
        self.doc = Document(page_content="O desconto é 1,5% antes de 90 dias.", metadata={"document_id": "CAT-TAR-001", "titulo": "Tarifas FICTÍCIAS", "versao": "1.0", "vigente_desde": "2026-12-03", "vigente_ate": "", "clausula": "1.1", "pagina": 1, "source": "CAT-TAR-001.pdf", "publicado_em": "2026-12-03", "tipo_trecho": "regra", "versao_regra": "1.0", "errata_origem": "", "evento": "", "regra_id": "tarifa:1.1"})
        self.resposta = {"status": "respondido", "conclusao": "O desconto é 1,5%.", "limite": "Regra fictícia; não calcula tributos.", "citacoes": [{"fonte": 1, "trecho": "O desconto é 1,5% antes de 90 dias."}]}
        self.buscar = {"status": "buscar", "consulta": "CAT Planejado tarifa saída lote antes de 90 dias"}
        self.pedir = {"status": "solicitar_dados", "conclusao": "Qual é o valor bruto e a idade do lote?", "campos_faltantes": ["valor_bruto", "idade_lote_dias"]}
        self.prompts = []

    def executar(self, respostas, resultados=None, pergunta="Qual é o desconto do CAT Planejado?", historico=None):
        retornos = iter(respostas)
        def modelo(valor):
            self.prompts.append(valor.to_messages())
            return AIMessage(content=json.dumps(next(retornos), ensure_ascii=False))
        llm = RunnableLambda(modelo)
        with tempfile.TemporaryDirectory() as directory, patch.object(rag, "PASTA_CHROMA", Path(directory) / "chroma"), patch.object(rag, "carregar_modelos", return_value=(object(), llm)), patch.object(rag, "recuperar_trechos", side_effect=resultados or [[self.doc], [self.doc]]) as buscar:
            resultado = rag.responder_pergunta(pergunta, recebida_em=datetime(2026, 12, 3, 15, tzinfo=ZoneInfo("America/Sao_Paulo")), historico=historico)
        return resultado, buscar

    def test_resposta_suficiente_para_na_primeira_busca(self):
        resultado, buscar = self.executar([self.resposta])
        self.assertEqual(resultado["status"], "respondido")
        self.assertEqual(resultado["rodadas_busca"], 1)
        self.assertEqual(buscar.call_count, 1)
        self.assertEqual(len(self.prompts), 1)

    def test_llm_reformula_segunda_busca_e_responde_com_citacao(self):
        resultado, buscar = self.executar([self.buscar, self.resposta])
        self.assertEqual(buscar.call_count, 2)
        self.assertEqual(buscar.call_args_list[1].args[0], self.buscar["consulta"])
        self.assertEqual(resultado["rodadas_busca"], 2)
        self.assertEqual(resultado["status"], "respondido")
        self.assertEqual(resultado["citacoes"][0]["document_id"], "CAT-TAR-001")
        self.assertIn("1 rodada(s)", self.prompts[0][0].content)
        self.assertIn("0 rodada(s)", self.prompts[1][0].content)

    def test_terceira_busca_nunca_e_executada(self):
        resultado, buscar = self.executar([self.buscar, self.buscar])
        self.assertEqual(buscar.call_count, 2)
        self.assertEqual(len(self.prompts), 2)
        self.assertEqual(resultado["status"], "abstencao")
        self.assertTrue(resultado["encaminhar_humano"])

    def test_busca_vazia_pode_ser_reformulada(self):
        resultado, buscar = self.executar([self.buscar, self.resposta], resultados=[[], [self.doc]])
        self.assertEqual(buscar.call_count, 2)
        self.assertEqual(resultado["status"], "respondido")

    def test_dados_faltantes_geram_pergunta_sem_suporte_nem_fontes(self):
        resultado, buscar = self.executar([self.pedir])
        self.assertEqual(buscar.call_count, 1)
        self.assertEqual(resultado["status"], "solicitar_dados")
        self.assertFalse(resultado["encaminhar_humano"])
        self.assertEqual(resultado["citacoes"], [])
        self.assertEqual(resultado["campos_faltantes"], ["valor_bruto", "idade_lote_dias"])

    def test_continuacao_usa_os_dados_informados_na_memoria(self):
        historico = [{"role": "user", "content": "Quero saber o desconto do CAT Planejado."}, {"role": "assistant", "content": self.pedir["conclusao"]}]
        resultado, buscar = self.executar([self.resposta], pergunta="Meu lote tem 60 dias e o bruto é R$ 1.000.", historico=historico)
        self.assertEqual(resultado["status"], "respondido")
        self.assertIn("CAT Planejado", buscar.call_args.args[0])
        self.assertIn("60 dias", self.prompts[0][1].content)
        self.assertIn(self.pedir["conclusao"], self.prompts[0][1].content)

    def test_data_explicita_muda_vigencia_sem_misturar_fontes(self):
        antiga = Document(page_content="Regra antiga de saída.", metadata=dict(self.doc.metadata, source="antiga.pdf", regra_id="antiga:1.1", versao="0.9", vigente_desde="2026-01-01", publicado_em="2026-01-01"))
        buscar_antiga = dict(self.buscar, data_evento="2026-10-09")
        resposta = dict(self.resposta, citacoes=[{"fonte": 1, "trecho": antiga.page_content}])
        resultado, buscar = self.executar([buscar_antiga, resposta], resultados=[[self.doc], [antiga]], pergunta="Meu pedido foi em 09/10/2026. Qual regra se aplica?")
        self.assertEqual(buscar.call_args_list[1].args[3], "2026-10-09")
        self.assertEqual(resultado["data_evento"], "2026-10-09")
        self.assertNotIn(self.doc.page_content, self.prompts[1][1].content)
        self.assertIn(antiga.page_content, self.prompts[1][1].content)

    def test_data_inventada_ou_vinda_do_assistente_nao_e_executada(self):
        resultado, buscar = self.executar([dict(self.buscar, data_evento="2026-10-09")], historico=[{"role": "assistant", "content": "Talvez seja 2026-10-09."}])
        self.assertEqual(buscar.call_count, 1)
        self.assertEqual(resultado["status"], "abstencao")

    def test_data_futura_e_consulta_excessiva_sao_rejeitadas(self):
        for acao in (dict(self.buscar, data_evento="2027-01-01"), dict(self.buscar, consulta="a" * 2001), dict(self.buscar, consulta="")):
            with self.subTest(acao=acao):
                resultado = rag.validar_resposta(json.dumps(acao), [self.doc], "2026-12-03", permitir_busca=True)
                self.assertEqual(resultado["status"], "abstencao")

    def test_acao_desconhecida_e_pedido_de_dado_sensivel_sao_rejeitados(self):
        for acao in ({"status": "executar_pix"}, dict(self.pedir, campos_faltantes=["cpf"]), dict(self.pedir, campos_faltantes=[]), dict(self.pedir, campos_faltantes=list(rag.CAMPOS_DADOS))):
            with self.subTest(acao=acao):
                resultado = rag.validar_resposta(json.dumps(acao), [self.doc], "2026-12-03", permitir_busca=True)
                self.assertEqual(resultado["status"], "abstencao")

    def test_busca_nova_nao_aceita_citacao_inventada(self):
        resposta = dict(self.resposta, citacoes=[{"fonte": 1, "trecho": "Resgate sempre gratuito."}])
        resultado, buscar = self.executar([self.buscar, resposta])
        self.assertEqual(resultado["status"], "abstencao")
        self.assertEqual(buscar.call_count, 2)

    def test_contexto_acumulado_e_limitado_a_dezoito_trechos(self):
        antigos = [Document(page_content=f"Antigo {n}", metadata={"regra_id": str(n)}) for n in range(12)]
        novos = [Document(page_content=f"Novo {n}", metadata={"regra_id": str(n + 12)}) for n in range(12)]
        with tempfile.TemporaryDirectory() as directory, patch.object(rag, "PASTA_CHROMA", Path(directory) / "chroma"), patch.object(rag, "recuperar_trechos", side_effect=[antigos, novos]), patch.object(rag, "gerar_resposta", side_effect=[self.buscar, dict(self.pedir)]) as gerar:
            rag.executar_agente("Pergunta", "Pergunta", object(), object(), [], "2026-12-03")
        contexto = gerar.call_args.args[0]["docs"]
        self.assertEqual(len(contexto), 18)
        self.assertEqual(contexto[0].page_content, "Novo 0")

    def test_limite_do_loop_e_imposto_mesmo_se_modelo_insistir(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(rag, "PASTA_CHROMA", Path(directory) / "chroma"), patch.object(rag, "recuperar_trechos", return_value=[self.doc]) as buscar, patch.object(rag, "gerar_resposta", return_value=self.buscar):
            resultado = rag.executar_agente("Pergunta", "Pergunta", object(), object(), [], "2026-12-03")
        self.assertEqual(buscar.call_count, 2)
        self.assertEqual(resultado["status"], "abstencao")
