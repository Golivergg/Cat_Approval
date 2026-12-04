"""Contrato do corpus novo com o leitor real, sem consultas pagas."""
import json
import gc
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock, patch

from langchain_core.documents import Document

from ChatBot.services import rag
from ChatBot.tests.apoio import FakeEmbeddings, fechar_chroma


class BasePraticaTests(TestCase):
    def test_somente_doze_documentos_financeiros_sao_autorizados(self):
        fontes = rag.carregar_fontes()
        novos = {p:i for p,i in fontes.items() if i["tipo"] == "complementar"}
        self.assertEqual(len(novos),12)
        self.assertEqual(len(fontes),20)
        self.assertEqual(len({i['document_id'] for i in novos.values()}),12)
        self.assertTrue(all(i['documento_alvo']!='CAT-MAN-001' for i in novos.values()))
        self.assertFalse(any('distrator' in p or 'guia_pratico_completo' in p or 'gabarito' in p for p in fontes))

    def test_clausulas_pdf_reais_preservam_regras_e_numeros(self):
        paginas=0
        for relative,info in rag.carregar_fontes().items():
            if info['tipo']!='complementar':continue
            docs=rag.preparar_trechos(rag.PyPDFLoader(str(rag.PASTA_DOCUMENTOS/relative)).load(),info)
            esperado=4 if info['document_id'] in {'CAT-SAI-001','CAT-ACO-001'} else 3
            self.assertEqual(len(docs),esperado)
            self.assertEqual([d.metadata['clausula'] for d in docs],[f'1.{n}' for n in range(1,esperado+1)])
            self.assertEqual([d.metadata['pagina'] for d in docs],list(range(1,esperado+1)))
            self.assertTrue(all(d.metadata['vigente_desde']=='2026-12-03' for d in docs))
            self.assertTrue(all(d.metadata['document_id']==info['document_id'] for d in docs))
            if info['document_id']=='CAT-SAI-001':
                self.assertIn('9.653,00',docs[0].page_content)
                self.assertIn('3.045,69',docs[1].page_content)
                self.assertIn('4.908,00',docs[2].page_content)
            paginas+=len(docs)
        self.assertEqual(paginas,38)

    def test_mesma_clausula_em_documentos_diferentes_nao_colide(self):
        ids=[]
        for relative,info in rag.carregar_fontes().items():
            if info['tipo']=='complementar':
                docs=rag.preparar_trechos(rag.PyPDFLoader(str(rag.PASTA_DOCUMENTOS/relative)).load(),info)
                ids.extend(d.metadata['regra_id'] for d in docs)
        self.assertEqual(len(ids),len(set(ids)))

    def test_complementos_futuros_nao_entram_antes_da_publicacao(self):
        with tempfile.TemporaryDirectory() as directory:
            store=None
            try:
                with patch.object(rag,'PASTA_CHROMA',Path(directory)/'chroma'):
                    embeddings=FakeEmbeddings()
                    docs=rag.recuperar_trechos('resgate e corte',embeddings,'2026-12-02')
                    store=rag.abrir_base(embeddings)
                    self.assertFalse(any(d.metadata['tipo']=='complementar' for d in docs))
                    self.assertEqual(len({m['source'] for m in store.get(include=['metadatas'])['metadatas']}),20)
            finally:
                if store is not None:fechar_chroma(store)
                store = None
                gc.collect()

    def test_sem_cadastro_pratico_acervo_antigo_continua_funcionando(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            original=json.loads((rag.PASTA_DOCUMENTOS/'04_documentacao/manifesto_documental.json').read_text(encoding='utf-8'))
            (root/'04_documentacao').mkdir()
            (root/'04_documentacao/manifesto_documental.json').write_text(json.dumps(original),encoding='utf-8')
            for item in original['versoes']:
                target=root/item['path'];target.parent.mkdir(parents=True,exist_ok=True);target.touch()
            for item in original['arquivos']:
                if item['caminho'].endswith('.pdf'):
                    target=root/item['caminho'];target.parent.mkdir(parents=True,exist_ok=True);target.touch()
            with patch.object(rag,'PASTA_DOCUMENTOS',root):self.assertEqual(len(rag.carregar_fontes()),8)

    def test_complemento_nao_pode_substituir_identidade_do_manual(self):
        original=rag.PASTA_DOCUMENTOS/'07_base_pratica/manifesto_pratico.json'
        real_read=Path.read_text
        def adulterado(path,*args,**kwargs):
            text=real_read(path,*args,**kwargs)
            if path==original:
                data=json.loads(text);data['documents'][0]['document_id']='CAT-MAN-001'
                return json.dumps(data)
            return text
        with patch.object(Path,'read_text',adulterado):
            with self.assertRaisesRegex(ValueError,'identidade propria'):rag.carregar_fontes()


class ReferenciasTests(TestCase):
    def buscar(self, referencia='2026-12-03', fonte_retirada=False):
        ids = ['CAT-PRD-001', 'CAT-TAR-001', 'CAT-SAI-001', 'CAT-FUT-001']
        docs = []
        for codigo in ids:
            metadata = {'document_id': codigo, 'documento_alvo': codigo, 'regra_id': codigo + ':1.1', 'clausula': '1.1', 'tipo_trecho': 'regra', 'tipo': 'complementar', 'versao_regra': '1.0', 'vigente_desde': '2026-12-03', 'publicado_em': '2026-12-03', 'vigente_ate': ''}
            if codigo == 'CAT-FUT-001':
                metadata.update(vigente_desde='2027-01-01', publicado_em='2027-01-01')
            texto = 'CAT-SAI-001 define a saída; CAT-TAR-001 concentra tarifas; CAT-FUT-001 é futuro; CAT-FAKE-001 não é autorizado.' if codigo == 'CAT-PRD-001' else codigo + ': regra com custo documentado.'
            docs.append(Document(page_content=texto, metadata=metadata))
        if fonte_retirada:
            docs = [doc for doc in docs if doc.metadata['document_id'] != 'CAT-TAR-001']
        store = Mock()
        store.get.return_value = {'metadatas': [doc.metadata for doc in docs]}
        def recuperar(vetor, *, k, filter):
            if k == 8:
                return [docs[0]]
            regras = filter['regra_id']['$in']
            return [doc for doc in docs if doc.metadata['regra_id'] in regras][:k]
        store.similarity_search_by_vector.side_effect = recuperar
        embeddings = FakeEmbeddings()
        with patch.object(rag, 'atualizar_base', return_value=store):
            resultado = rag.recuperar_trechos('Quais taxas são cobradas para solicitar um resgate?', embeddings, referencia)
        return resultado, store, embeddings

    def test_catalogo_traz_regras_dos_documentos_citados_com_um_embedding(self):
        docs, store, embeddings = self.buscar()
        self.assertEqual({doc.metadata['document_id'] for doc in docs}, {'CAT-PRD-001', 'CAT-TAR-001', 'CAT-SAI-001'})
        self.assertEqual(embeddings.query_calls, 1)
        self.assertEqual(store.similarity_search_by_vector.call_count, 3)
        self.assertTrue(all(call.kwargs['k'] == 2 for call in store.similarity_search_by_vector.call_args_list[1:]))

    def test_referencia_futura_ou_nao_autorizada_nao_entra(self):
        docs, store, embeddings = self.buscar()
        self.assertFalse(any(doc.metadata['document_id'] in {'CAT-FUT-001', 'CAT-FAKE-001'} for doc in docs))
        anteriores, store, embeddings = self.buscar(referencia='2026-12-02')
        self.assertEqual(anteriores, [])
        self.assertEqual(embeddings.query_calls, 0)

    def test_fonte_retirada_nao_retorna_por_referencia_do_catalogo(self):
        docs, store, embeddings = self.buscar(fonte_retirada=True)
        self.assertNotIn('CAT-TAR-001', {doc.metadata['document_id'] for doc in docs})
