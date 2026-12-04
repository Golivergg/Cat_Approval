"""Simuladores locais e encerramento do índice usados pelos testes."""
from pathlib import Path
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from ChatBot.services import rag


class FakeEmbeddings(Embeddings):
    model = "teste/embeddings"

    def __init__(self):
        self.document_calls = 0
        self.query_calls = 0

    def embed_documents(self, texts):
        self.document_calls += len(texts)
        return [[1.0, float("resgate" in text.lower()), float("corte" in text.lower())] for text in texts]

    def embed_query(self, text):
        self.query_calls += 1
        return [1.0, float("resgate" in text.lower()), float("corte" in text.lower())]


class FakePDFLoader:
    def __init__(self, path):
        self.path = path

    def load(self):
        info = rag.carregar_fontes()[Path(self.path).name]
        return [
            Document(
                page_content=f"Edição {info['versao'] or '1.0'}\n" + part,
                metadata={"source": self.path, "page": n},
            )
            for n, part in enumerate(Path(self.path).read_text(encoding="utf-8").split("---PAGINA---"))
        ]


def fechar_chroma(store):
    store._client._system.stop()
    from chromadb.api.shared_system_client import SharedSystemClient
    SharedSystemClient.clear_system_cache()


