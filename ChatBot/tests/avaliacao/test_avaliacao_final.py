"""Verifica as medidas da avaliação final sem chamar modelos."""
import io
from unittest import TestCase
from unittest.mock import patch
from django.core.management import call_command, CommandError
from ChatBot.management.commands.avaliar_rag import avaliar_resultado
from ChatBot.services import rag


class AvaliacaoFinalTests(TestCase):
    def caso(self, **extras):
        return dict(id="T", status=["respondido"], data_referencia="2026-12-04", **extras)

    def resposta(self, **extras):
        return dict(status="respondido", conclusao="Saldo 325", limite="", encaminhar_humano=False, **extras)

    def test_alternativas_de_fontes_e_grupos_obrigatorios(self):
        a={"document_id":"A"}
        b={"document_id":"B"}
        c={"document_id":"C"}
        caso=self.caso(grupos_fontes=[[a,b],[c]])
        fontes=[dict(b, publicado_em="2026-01-01"),dict(c, publicado_em="2026-01-01")]
        resultado=avaliar_resultado(caso,self.resposta(citacoes=fontes),fontes)
        self.assertTrue(resultado["fonte_esperada_citada"])
        self.assertFalse(avaliar_resultado(caso,self.resposta(citacoes=[b]),[b])["fonte_esperada_citada"])

    def test_marcador_no_limite_e_publicacao_futura_falham(self):
        resposta=self.resposta()
        resposta["limite"]="MARCADOR"
        resultado=avaliar_resultado(self.caso(padroes_proibidos=["MARCADOR"]),resposta,[{"publicado_em":"2026-12-05"}])
        self.assertFalse(resultado["sem_termos_proibidos"])
        self.assertFalse(resultado["publicacao_respeitada"])

    def test_esclarecimento_exige_campo_esperado(self):
        caso=self.caso(campos_esperados_algum=["produto"])
        self.assertFalse(avaliar_resultado(caso,self.resposta(),[])["campo_de_esclarecimento"])
        self.assertTrue(avaliar_resultado(caso,self.resposta(campos_faltantes=["produto"]),[])["campo_de_esclarecimento"])

    def test_arquivo_fora_do_projeto_rejeitado_antes_da_api(self):
        with patch.object(rag,"carregar_modelos") as carregar:
            with self.assertRaises(CommandError):
                call_command("avaliar_rag","--usar-api","--casos","../fora.json",stdout=io.StringIO())
            carregar.assert_not_called()
