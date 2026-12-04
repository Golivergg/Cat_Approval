"""Contrato dos PDFs e do caderno de 20 perguntas, sem API."""
import hashlib
import json
from pathlib import Path
from unittest import TestCase

from langchain_core.documents import Document
from pypdf import PdfReader
from ChatBot.services import rag


class RevisaoDocumentalTests(TestCase):
    def test_linha_do_corpo_iniciada_por_edicao_nao_e_apagada(self):
        relative, info = next((p, i) for p, i in rag.carregar_fontes().items() if i['document_id'] == 'CAT-MAN-001' and i['versao'] == '1.0')
        path = rag.PASTA_DOCUMENTOS / relative
        texto = PdfReader(path).pages[17].extract_text()
        docs = rag.preparar_trechos([Document(page_content=texto, metadata={'source': str(path), 'page': 17})], info)
        corpo = ' '.join(' '.join(d.page_content.split()) for d in docs)
        self.assertIn('edição utilizada, permitindo conferir a conclusão.', corpo)
        self.assertNotIn('Edição 1.0 | 15/12/2025', corpo)

    def test_caderno_tem_vinte_casos_e_fontes_reais_sem_vazamento_de_gabarito(self):
        caderno = json.loads((rag.BASE_DIR / 'avaliacao/20_perguntas_gabarito.json').read_text(encoding='utf-8'))
        self.assertEqual(len(caderno['perguntas']), 20)
        self.assertEqual(len({q['id'] for q in caderno['perguntas']}), 20)
        self.assertTrue(caderno['nao_indexar'])
        fontes = rag.carregar_fontes()
        self.assertFalse(any('gabarito' in p or '20_perguntas' in p for p in fontes))
        paginas = {}
        for relative in fontes:
            path = rag.PASTA_DOCUMENTOS / relative
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), caderno['documentos_sha256'][relative])
            paginas[path.name] = [' '.join((p.extract_text() or '').split()) for p in PdfReader(path).pages]
        for q in caderno['perguntas']:
            for f in q['fontes_para_conferir_gabarito']:
                self.assertIn(f['arquivo'], paginas)
                self.assertIn(f['clausula'], paginas[f['arquivo']][f['pagina'] - 1])
                self.assertTrue(f['versao'])
