"""Prazos calculados a partir de regras e calendário recuperados, sem API."""
from unittest import TestCase
from unittest.mock import Mock
from ChatBot.services import rag
from ChatBot.tests.rag.test_correcao_rag import documento


class PrazoDocumentadoTests(TestCase):
    def setUp(self):
        self.regra=documento("liquidacao","1.1","CAT Reserva processa até 14h00 inclusive; CAT Planejado até 13h00 inclusive. O fuso é America/Sao_Paulo. CAT Reserva cotiza e credita no próprio D, até 18h. CAT Planejado cotiza em D+1 e credita em D+2, até 18h.",inicio="2026-12-03",alvo="CAT-LIQ-001")
        self.calendario=documento("calendario","1.2","O calendário da Linha Cotidiano considera úteis segundas a sextas-feiras, exceto 25/12/2026 e 01/01/2027. Não há outros feriados nesta edição.",inicio="2026-12-03",alvo="CAT-LIQ-001")
        self.docs=[self.regra,self.calendario]

    def pergunta(self,data="03/12/2026",hora="14h00",produto="Reserva"):
        return f"Pedido completo de CAT {produto} em {data} às {hora}, no fuso de São Paulo, tem crédito previsto para quando?"

    def test_corte_inclusivo_e_um_minuto_depois(self):
        for hora,esperado in [("14h00","03/12/2026"),("14h01","04/12/2026")]:
            with self.subTest(hora=hora):
                resposta=rag.calcular_prazo_documentado(self.pergunta(hora=hora),self.docs,"2026-12-04")
                self.assertEqual(resposta["status"],"respondido")
                self.assertIn(esperado,resposta["conclusao"])
                self.assertEqual({c["clausula"] for c in resposta["citacoes"]},{"1.1","1.2"})

    def test_fim_de_semana_e_feriado_documentado(self):
        for data,hora,referencia,esperado in [("05/12/2026","10h00","2026-12-07","07/12/2026"),("24/12/2026","14h01","2026-12-28","28/12/2026")]:
            with self.subTest(data=data):
                resposta=rag.calcular_prazo_documentado(self.pergunta(data,hora),self.docs,referencia)
                self.assertIn(esperado,resposta["conclusao"])

    def test_planejado_usa_dois_dias_uteis_da_fonte(self):
        resposta=rag.calcular_prazo_documentado(self.pergunta(hora="15h00",produto="Planejado"),self.docs,"2026-12-04")
        self.assertIn("08/12/2026",resposta["conclusao"])

    def test_mudanca_na_regra_muda_o_resultado_sem_constante_financeira(self):
        self.regra.page_content=self.regra.page_content.replace("14h00","15h00")
        resposta=rag.calcular_prazo_documentado(self.pergunta(hora="14h01"),self.docs,"2026-12-04")
        self.assertIn("03/12/2026",resposta["conclusao"])
        self.regra.page_content=self.regra.page_content.replace("no próprio D","em D+1")
        resposta=rag.calcular_prazo_documentado(self.pergunta(hora="14h01"),self.docs,"2026-12-04")
        self.assertIn("04/12/2026",resposta["conclusao"])

    def test_sem_calendario_ou_com_regra_incompleta_nao_inventa(self):
        self.assertIsNone(rag.calcular_prazo_documentado(self.pergunta(),[self.regra],"2026-12-04"))
        self.regra.page_content="Regra ainda não definida."
        self.assertIsNone(rag.calcular_prazo_documentado(self.pergunta(),self.docs,"2026-12-04"))

    def test_versao_futura_ou_concorrente_nao_e_escolhida(self):
        self.regra.metadata["vigente_desde"]="2027-01-01"
        self.assertIsNone(rag.calcular_prazo_documentado(self.pergunta(),self.docs,"2026-12-04"))
        self.regra.metadata["vigente_desde"]="2026-12-03"
        outra=documento("concorrente","1.1",self.regra.page_content.replace("14h00","15h00"),inicio="2026-12-03",alvo="CAT-LIQ-001")
        self.assertIsNone(rag.calcular_prazo_documentado(self.pergunta(),self.docs+[outra],"2026-12-04"))

    def test_ambiguidade_futuro_e_pergunta_mista_seguem_o_agente(self):
        for pergunta in [self.pergunta()+" E em 04/12/2026?",self.pergunta()+" e às 15h00?",self.pergunta()+" Quanto recebo?",self.pergunta("03/12/2027"),"Não fiz um "+self.pergunta()]:
            with self.subTest(pergunta=pergunta):
                self.assertIsNone(rag.calcular_prazo_documentado(pergunta,self.docs,"2026-12-04"))

    def test_geracao_nao_chama_llm_no_calculo_verificado(self):
        llm=Mock()
        resposta=rag.gerar_resposta({"question":self.pergunta(),"docs":self.docs},llm,"2026-12-04")
        self.assertEqual(resposta["status"],"respondido")
        self.assertIn("03/12/2026",resposta["conclusao"])
        llm.invoke.assert_not_called()
