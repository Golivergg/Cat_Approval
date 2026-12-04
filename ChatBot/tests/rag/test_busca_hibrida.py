"""Regressões da busca híbrida e datas, sem APIs."""
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock, patch
from ChatBot.services import rag
from ChatBot.tests.rag.test_correcao_rag import documento


class BuscaHibridaTests(TestCase):
    def test_bm25_encontra_codigo_horario_e_texto_com_acentos(self):
        correto=documento("limite","1.2","Transferência noturna às 22h em CAT Caixa: limite por transação.")
        outro=documento("resgate","1.1","O resgate da reserva tem outro prazo.")
        self.assertEqual(rag.buscar_palavras("transferencia CAT Caixa 22h",[outro,correto])[0],correto)

    def test_bm25_nao_inventa_resultado_sem_palavra_comum(self):
        doc=documento("A","1.1","Transferências de conta.")
        self.assertEqual(rag.buscar_palavras("extraterrestre",[doc]),[])
        self.assertEqual(rag.buscar_palavras("qual e a",[]),[])

    def test_bm25_complementa_resultado_semantico(self):
        semantico=documento("geral","1.1","Conta e movimentos gerais.")
        especifico=documento("limite","1.2","Limite noturno 22h de transferência.")
        store=Mock()
        dados=[semantico,especifico]
        def obter(where=None,include=None,limit=None):
            itens=dados if where is None else [d for d in dados if d.metadata["regra_id"]==where["regra_id"]]
            return {"documents":[d.page_content for d in itens],"metadatas":[d.metadata for d in itens]}
        store.get.side_effect=obter
        store.similarity_search_by_vector.return_value=[semantico]
        emb=Mock()
        with patch.object(rag,"atualizar_base",return_value=store):
            docs=rag.recuperar_trechos("limite noturno 22h",emb,"2026-12-04")
        self.assertTrue(any(d.metadata["regra_id"]=="limite" for d in docs))
        emb.embed_query.assert_called_once()

    def test_rrf_nao_conta_chunk_repetido_e_preserva_fontes_distintas(self):
        a=documento("A","1.1","primeira")
        repetido=documento("A","1.1","outra parte")
        b=documento("B","1.2","segunda")
        c=documento("C","1.2","fonte conflitante",alvo="OUTRO")
        resultado=rag.fundir_rankings([[a,repetido,b],[b,c]])
        self.assertEqual(resultado[0].metadata["regra_id"],"B")
        self.assertEqual({d.metadata["regra_id"] for d in resultado},{"A","B","C"})

    def test_busca_lexical_e_vetorial_respeitam_mesmo_filtro_temporal(self):
        atual=documento("atual","1.1","Regra atual")
        futuro=documento("futuro","1.1","REGRA FUTURA",inicio="2027-01-01")
        store=Mock()
        def obter(where=None,include=None,limit=None):
            docs=[atual,futuro] if where is None else [atual]
            return {"documents":[d.page_content for d in docs],"metadatas":[d.metadata for d in docs]}
        store.get.side_effect=obter
        store.similarity_search_by_vector.return_value=[atual]
        emb=Mock()
        emb.embed_query.return_value=[0.0]
        with patch.object(rag,"atualizar_base",return_value=store):
            resultado=rag.recuperar_trechos("regra futura",emb,"2026-12-04")
        self.assertEqual(emb.embed_query.call_count,1)
        for chamada in store.similarity_search_by_vector.call_args_list:
            self.assertEqual(chamada.kwargs["filter"],{"regra_id":{"$in":["atual"]}})
        self.assertTrue(all(d.metadata["regra_id"]=="atual" for d in resultado))

    def test_segunda_rodada_usa_consulta_do_agente_sem_nova_expansao(self):
        doc=documento("A","1.1","Uma regra.")
        with tempfile.TemporaryDirectory() as pasta,patch.object(rag,"PASTA_CHROMA",Path(pasta)/"chroma"),patch.object(rag,"recuperar_trechos",return_value=[doc]) as buscar,patch.object(rag,"gerar_resposta",side_effect=[{"status":"buscar","consulta":"direcionada"},{"status":"respondido"}]):
            rag.executar_agente("Pergunta","original",object(),object(),[],"2026-12-04")
        self.assertEqual(buscar.call_count,2)
        self.assertEqual(buscar.call_args_list[0].kwargs,{})
        self.assertEqual(buscar.call_args_list[1].args[0],"direcionada")
        self.assertEqual(buscar.call_args_list[1].kwargs,{})

    def test_data_explicita_do_evento_e_obtida_antes_da_busca(self):
        for texto in ("pedido de resgate apresentado em 15/09/2026", "ordem recebida em 2026-09-15"):
            self.assertEqual(rag.identificar_data_evento(texto,"2026-12-04"),"2026-09-15")

    def test_aquisicao_futuro_data_invalida_ou_ambiguidade_nao_definem_evento(self):
        for texto in (
            "Comprei em 15/09/2026 e quero pedir resgate hoje.",
            "Pedido apresentado em 31/02/2026.",
            "Pedido apresentado em 15/09/2027.",
            "Pedido apresentado em 15/09/2026 e ordem recebida em 16/09/2026.",
        ):
            with self.subTest(texto=texto):
                self.assertIsNone(rag.identificar_data_evento(texto,"2026-12-04"))
