"""Configurações compartilhadas; nenhum segredo fica no código."""

import os
from dataclasses import dataclass
from pathlib import Path

from django.conf import settings
from dotenv import load_dotenv


@dataclass(frozen=True)
class RagConfig:
    storage_dir: Path
    embedding_model: str
    chat_model: str = ""
    api_key: str = ""
    chunk_size: int = 1200
    chunk_overlap: int = 200
    top_k: int = 6
    max_answer_tokens: int = 700

    def __post_init__(self):
        if not self.embedding_model:
            raise ValueError("Defina OPENROUTER_EMBEDDING_MODEL no .env.")
        if not 0 <= self.chunk_overlap < self.chunk_size:
            raise ValueError("Use 0 <= RAG_CHUNK_OVERLAP < RAG_CHUNK_SIZE.")
        if self.top_k < 1 or self.max_answer_tokens < 1:
            raise ValueError("TOP_K e MAX_ANSWER_TOKENS precisam ser positivos.")

    @classmethod
    def from_env(cls):
        load_dotenv(settings.BASE_DIR / ".env", override=False)
        return cls(
            storage_dir=settings.BASE_DIR / "data" / "chroma",
            api_key=os.getenv("OPENROUTER_API_KEY", ""),
            chat_model=os.getenv("OPENROUTER_CHAT_MODEL", ""),
            embedding_model=os.getenv("OPENROUTER_EMBEDDING_MODEL", ""),
            chunk_size=int(os.getenv("RAG_CHUNK_SIZE", "1200")),
            chunk_overlap=int(os.getenv("RAG_CHUNK_OVERLAP", "200")),
            top_k=int(os.getenv("RAG_TOP_K", "6")),
            max_answer_tokens=int(os.getenv("RAG_MAX_ANSWER_TOKENS", "700")),
        )
