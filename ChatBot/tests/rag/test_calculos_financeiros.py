"""Cálculos com regras dos PDFs reais e dados fictícios; sem API."""
import json
from copy import deepcopy
from unittest import TestCase
from unittest.mock import Mock
from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda
from ChatBot.services import rag


class CalculosFinanceirosTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.docs=[]
        for relative,info in rag.carregar_fontes().items():
            if info["document_id"] not in {"CAT-TAR-001","CAT-SAI-001","CAT-ACO-001","CAT-PRO-001"}:
                continue
            path=rag.PASTA_DOCUMENTOS/relative
            paginas=[Document(page_content=p.extract_text() or "",metadata={"page":n,"source":str(path)}) for n,p in enumerate(PdfReader(path).pages)]
            cls.docs.extend(rag.preparar_trechos(paginas,info))

    def calcular(self,operacao,dados,pergunta,historico=None,docs=None):
        return rag.executar_calculo_financeiro({"status":"calcular","operacao":operacao,"dados":dados},{"question":pergunta,"docs":self.docs if docs is None else docs,"historico":historico},"2026-12-20")

    def test_compra_parcial_corretagem_unica_e_cancelamento(self):
        r=self.calcular("compra",{"execucoes":[{"quantidade":10,"preco":32},{"quantidade":5,"preco":"31.50"}],"quantidade_solicitada":25},"25 CATF3; executaram 10 a R$32 e 5 a R$31,50; cancelei as restantes.")
        self.assertIn("480,54",r["conclusao"])
        self.assertIn("10 ações",r["conclusao"])
        self.assertEqual(r["status"],"respondido")
        self.assertTrue(r["citacoes"])

    def test_venda_parcial_nao_arredonda_custo_antes_do_resultado(self):
        r=self.calcular("venda",{"quantidade":10,"preco":29,"quantidade_comprada":40,"custo_aquisicao":"1203.26"},"40 CATF3 por custo R$1.203,26; venda de 10 a R$29.")
        self.assertIn("287,01",r["conclusao"])
        self.assertIn("13,81",r["conclusao"])

    def test_planejado_antes_e_depois_do_limite(self):
        for idade,recebido,resultado in [(50,"2.127,60","127,60"),(95,"2.160,00","160,00")]:
            r=self.calcular("resgate_planejado",{"quantidade":200,"preco":"10.80","idade_lote_dias":idade,"custo_aquisicao":2000},f"200 cotas CAT Planejado a R$10,80; custo R$2000; {idade} dias.")
            self.assertIn(recebido,r["conclusao"])
            self.assertIn(resultado,r["conclusao"])
            self.assertIn("Ganho",r["conclusao"])

    def test_mudanca_de_tarifa_no_documento_altera_calculo(self):
        docs=deepcopy(self.docs)
        for d in docs:
            if d.metadata["document_id"]=="CAT-TAR-001" and d.metadata["clausula"]=="1.2":
                d.page_content=d.page_content.replace("R$ 2,90","R$ 4,00")
        r=self.calcular("compra",{"execucoes":[{"quantidade":2,"preco":100}]},"Comprei 2 CATF3 a R$100.",docs=docs)
        self.assertIn("204,06",r["conclusao"])

    def test_desdobramento_usa_preco_do_usuario(self):
        r=self.calcular("desdobramento",{"quantidade":48,"preco":25,"custo_aquisicao":"1203.26"},"48 CATF3 a R$25; custo total R$1.203,26; desdobramento.")
        self.assertIn("96",r["conclusao"])
        self.assertIn("12,5",r["conclusao"])
        self.assertNotIn("14,00",r["conclusao"])

    def test_orcamento_inclui_tarifas_e_confere_sobra(self):
        r=self.calcular("orcamento",{"orcamento":750,"preco":40},"R$750 livres; CATD11 por R$40.")
        self.assertIn("18",r["conclusao"])
        self.assertIn("723,12",r["conclusao"])
        self.assertIn("26,88",r["conclusao"])

    def test_numero_do_exemplo_ou_historico_do_bot_nao_vira_dado(self):
        for historico in (None,[{"role":"assistant","content":"Preço de referência R$14."}]):
            with self.subTest(historico=historico),self.assertRaises(ValueError):
                self.calcular("desdobramento",{"quantidade":48,"preco":14},"48 CATF3 a R$25.",historico=historico)

    def test_historico_do_usuario_pode_fornecer_produto(self):
        r=self.calcular("resgate_planejado",{"quantidade":150,"preco":"9.40","idade_lote_dias":95,"custo_aquisicao":1500},"150 cotas; preço R$9,40;95 dias; custo R$1500.",historico=[{"role":"user","content":"Quero resgatar CAT Planejado."}])
        self.assertIn("1.410,00",r["conclusao"])
        self.assertIn("90,00",r["conclusao"])

    def test_operacao_codigo_campos_extras_e_quantidades_impossiveis_rejeitados(self):
        for op,dados in [
            ("executar_sql",{"sql":"DROP"}),
            ("compra",{"execucoes":[{"quantidade":3,"preco":20}],"quantidade_solicitada":2}),
            ("venda",{"quantidade":3,"preco":20,"quantidade_comprada":2,"custo_aquisicao":100}),
            ("compra",{"execucoes":[{"quantidade":True,"preco":20}]}),
            ("venda",{"quantidade":2,"preco":20,"taxa":0}),
        ]:
            with self.subTest(op=op,dados=dados),self.assertRaises((ValueError,TypeError)):
                self.calcular(op,dados,"3 CATF3;2 ações;R$20;custo R$100.")

    def test_fonte_retirada_futura_ou_concorrente_impede_calculo(self):
        with self.assertRaises(LookupError):
            self.calcular("compra",{"execucoes":[{"quantidade":2,"preco":100}]},"2 CATF3 a R$100.",docs=[])
        docs=deepcopy(self.docs)
        for d in docs:d.metadata["vigente_desde"]="2027-01-01"
        with self.assertRaises(LookupError):
            self.calcular("compra",{"execucoes":[{"quantidade":2,"preco":100}]},"2 CATF3 a R$100.",docs=docs)
        docs=deepcopy(self.docs)
        extra=deepcopy(next(d for d in docs if d.metadata["document_id"]=="CAT-TAR-001" and d.metadata["clausula"]=="1.2"))
        extra.metadata["regra_id"]="concorrente"
        with self.assertRaises(LookupError):
            self.calcular("compra",{"execucoes":[{"quantidade":2,"preco":100}]},"2 CATF3 a R$100.",docs=docs+[extra])

    def test_plano_da_llm_e_executado_sem_reescrita(self):
        respostas=[]
        def modelo(entrada):
            respostas.append(entrada)
            return AIMessage(content=json.dumps({"status":"calcular","operacao":"orcamento","dados":{"orcamento":750,"preco":40}}))
        r=rag.gerar_resposta({"question":"Quanto cabe com R$750 em CATD11 a R$40?","docs":self.docs},RunnableLambda(modelo),"2026-12-20")
        self.assertEqual(len(respostas),1)
        self.assertIn("26,88",r["conclusao"])

    def test_modelo_nao_publica_conta_livre_sem_ferramenta(self):
        resposta={"status":"respondido","conclusao":"Você recebe R$99999.","limite":"","citacoes":[]}
        modelo=RunnableLambda(lambda entrada:AIMessage(content=json.dumps(resposta)))
        r=rag.gerar_resposta({"question":"Quanto recebo na venda de 2 CATF3 a R$100?","docs":self.docs},modelo,"2026-12-20")
        self.assertEqual(r["status"],"abstencao")
        self.assertNotIn("99999",r["conclusao"])

    def test_contrato_de_conflito_com_duas_citacoes_pode_ter_limite_vazio(self):
        docs=deepcopy(self.docs[:2])
        for n,d in enumerate(docs):d.metadata["source"]=f"fonte{n}.pdf"
        resposta={"status":"conflito","conclusao":"Há regras incompatíveis; encaminhar.","limite":"","citacoes":[{"fonte":i+1,"trecho":d.page_content} for i,d in enumerate(docs)]}
        r=rag.validar_resposta(json.dumps(resposta),docs,"2026-12-20")
        self.assertEqual(r["status"],"conflito")
        self.assertTrue(r["encaminhar_humano"])

    def test_preco_unitario_de_compra_pode_substituir_custo_total_nao_informado(self):
        r=self.calcular("resgate_planejado",{"quantidade":1000,"preco":"9.80","idade_lote_dias":60,"preco_aquisicao":10},"1000 cotas CAT Planejado compradas por R$10; saída com 60 dias a R$9,80.")
        self.assertIn("9.653,00",r["conclusao"])
        self.assertIn("347,00",r["conclusao"])

    def test_meta_liquida_usa_arredondamento_para_cima(self):
        r=self.calcular("meta_planejado",{"meta":3000},"CAT Planejado antes dos 90 dias: qual bruto para receber R$3000?")
        self.assertIn("3.045,69",r["conclusao"])
        self.assertIn("3.000,00",r["conclusao"])

    def test_orcamento_zero_nao_cobra_ordem_inexistente(self):
        r=self.calcular("orcamento",{"orcamento":0,"preco":40},"CATD11 a R$40; orçamento R$0.")
        self.assertIn("Cabem 0",r["conclusao"])
        self.assertIn("R$ 0,00",r["conclusao"])

    def test_preco_negativo_nao_vira_positivo_por_remocao_do_sinal(self):
        with self.assertRaises(ValueError):
            self.calcular("compra",{"execucoes":[{"quantidade":2,"preco":200}]},"2 CATF3 a R$ -200.")

    def test_total_derivado_so_e_aceito_quando_comprovado_pelo_servidor(self):
        entrada="1000 cotas CAT Planejado compradas a R$10,00 cada; saída com 60 dias a R$9,80."
        dados={"quantidade":1000,"preco":"9.80","idade_lote_dias":60,"custo_aquisicao":10000}
        r=self.calcular("resgate_planejado",dados,entrada)
        self.assertIn("347,00",r["conclusao"])
        with self.assertRaises(ValueError):
            self.calcular("resgate_planejado",dict(dados,custo_aquisicao=9999),entrada)
