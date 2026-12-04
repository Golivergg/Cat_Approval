"""Contrato do corpus novo com o leitor real, sem consultas pagas."""
import json
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from ChatBot.services import rag
from ChatBot.tests import FakeEmbeddings, fechar_chroma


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
