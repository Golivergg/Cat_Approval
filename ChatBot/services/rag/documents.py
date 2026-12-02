"""Lê o catálogo e extrai cláusulas de PDFs com texto, TXT e Markdown.

O catálogo define as fontes oficiais. O texto dos arquivos é dado de entrada,
inclusive quando contém ordens ao assistente.
"""

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

# Exemplos aceitos: "7.2 Resgate", "## 7.2: Resgate", "Item 7.2 - Resgate".
CLAUSE = re.compile(
    r"^\s*(?:#{1,6}\s+)?(?:item\s+)?(\d+(?:\.\d+)*)(?:[.):\-])?\s+(.+)$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Source:
    path: Path
    document_id: str
    title: str
    version: str
    valid_from: date
    valid_until: date | None

    @property
    def key(self):
        return f"{self.document_id}@{self.version}"


def read_catalog(catalog: Path) -> list[Source]:
    root = catalog.resolve().parent
    entries = json.loads(catalog.read_text(encoding="utf-8-sig"))
    if not isinstance(entries, list) or not entries:
        raise ValueError("O catálogo precisa conter uma lista JSON não vazia.")
    sources, keys = [], set()
    for entry in entries:
        if entry.get("fictional") is not True:
            raise ValueError("Cada fonte precisa de fictional: true.")
        for field in ("path", "document_id", "title", "version", "valid_from"):
            if not isinstance(entry.get(field), str) or not entry[field].strip():
                raise ValueError(f"Campo obrigatório ausente ou inválido: {field}.")
        if "@" in entry["document_id"] or "@" in entry["version"]:
            raise ValueError("document_id e version não podem conter @.")
        path = (root / entry["path"]).resolve()
        if not path.is_relative_to(root):
            raise ValueError("Os arquivos precisam estar dentro da pasta do catálogo.")
        source = Source(
            path=path,
            document_id=entry["document_id"],
            title=entry["title"],
            version=entry["version"],
            valid_from=date.fromisoformat(entry["valid_from"]),
            valid_until=(
                date.fromisoformat(entry["valid_until"])
                if entry.get("valid_until") else None
            ),
        )
        if source.valid_until and source.valid_until <= source.valid_from:
            raise ValueError(f"Vigência inválida: {source.key}.")
        if source.key in keys:
            raise ValueError(f"Fonte duplicada: {source.key}.")
        if not path.is_file() or path.suffix.lower() not in {".pdf", ".txt", ".md"}:
            raise ValueError(f"Arquivo ausente ou formato não suportado: {entry['path']}.")
        keys.add(source.key)
        sources.append(source)
    return sources


def source_hash(source: Source, chunk_size: int, overlap: int) -> str:
    # Alterações nos metadados e no recorte também exigem nova indexação.
    metadata = (
        source.key, source.title, str(source.valid_from),
        str(source.valid_until), chunk_size, overlap, "parser-v1",
    )
    digest = hashlib.sha256(repr(metadata).encode())
    digest.update(source.path.read_bytes())
    return digest.hexdigest()


def extract_chunks(source: Source, fingerprint: str, config) -> list[Document]:
    if source.path.suffix.lower() == ".pdf":
        pages = [
            (number, page.extract_text() or "")
            for number, page in enumerate(PdfReader(source.path).pages, start=1)
        ]
    else:
        pages = [(1, source.path.read_text(encoding="utf-8-sig"))]

    if not any(re.search(r"fict[ií]cio", text, re.IGNORECASE) for _, text in pages):
        raise ValueError(f"{source.key}: inclua a marcação FICTÍCIO no documento.")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.chunk_size,
        chunk_overlap=config.chunk_overlap,
    )
    chunks, current, lines, first_page = [], None, [], 1

    def flush():
        if current is None or not "".join(lines).strip():
            return
        metadata = {
            "source_key": source.key,
            "document_id": source.document_id,
            "title": source.title,
            "version": source.version,
            "valid_from": source.valid_from.toordinal(),
            # Fim exclusivo: valid_until = primeiro dia em que a versão não vale.
            "valid_until": source.valid_until.toordinal() if source.valid_until else date.max.toordinal() + 1,
            "clause": current,
            "page": first_page,
            "filename": source.path.name,
            "fingerprint": fingerprint,
            "embedding_model": config.embedding_model,
        }
        chunks.extend(splitter.create_documents(
            ["\n".join(lines)], metadatas=[metadata],
        ))

    for page, text in pages:
        for line in text.splitlines():
            match = CLAUSE.match(line)
            if match:
                flush()
                current, first_page, lines = match.group(1), page, [line]
            elif current is not None:
                lines.append(line)
        # Mantém a cláusula entre páginas, mas preserva a página de cada trecho.
        flush()
        lines = []
        first_page = page + 1
    if not chunks:
        raise ValueError(
            f"{source.key}: nenhuma cláusula numerada legível. "
            "Use itens como '7.2 Resgate'. PDFs digitalizados precisam de OCR."
        )
    return chunks
