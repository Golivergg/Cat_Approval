"""Sincroniza o catálogo com o índice persistente.

Arquivos inalterados não geram embeddings. Uma fonte removida do catálogo
também é removida do Chroma, somente após validar e indexar as fontes atuais.
Execute um único processo de indexação por vez, sem consultas simultâneas.
"""

import hashlib
from dataclasses import dataclass
from pathlib import Path

from .documents import extract_chunks, read_catalog, source_hash
from .store import open_store


@dataclass
class IndexReport:
    indexed: int = 0
    skipped: int = 0
    removed_chunks: int = 0


def index_documents(catalog: Path, config, store=None) -> IndexReport:
    sources = read_catalog(catalog)
    store = store if store is not None else open_store(config)
    saved = store.get(include=["metadatas"])
    by_source = {}
    for identifier, metadata in zip(saved["ids"], saved["metadatas"]):
        by_source.setdefault(metadata["source_key"], []).append((identifier, metadata))

    pending, report = [], IndexReport()
    for source in sources:
        fingerprint = source_hash(source, config.chunk_size, config.chunk_overlap)
        previous = by_source.get(source.key, [])
        if previous and all(
            m["fingerprint"] == fingerprint and m.get("chunk_count") == len(previous)
            for _, m in previous
        ):
            report.skipped += 1
            continue
        chunks = extract_chunks(source, fingerprint, config)
        for chunk in chunks:
            chunk.metadata["chunk_count"] = len(chunks)
        pending.append((source, chunks, previous))

    # Todos os arquivos são validados antes de alterar o índice.
    for source, chunks, previous in pending:
        ids = [
            hashlib.sha256(f"{source.key}:{chunks[0].metadata['fingerprint']}:{i}".encode()).hexdigest()
            for i in range(len(chunks))
        ]
        # Adicionar antes de remover preserva a versão anterior se a API falhar.
        try:
            for start in range(0, len(chunks), 32):
                store.add_documents(chunks[start:start + 32], ids=ids[start:start + 32])
        except Exception:
            store.delete(ids=ids)
            raise
        old_ids = [identifier for identifier, _ in previous if identifier not in ids]
        if old_ids:
            store.delete(ids=old_ids)
        report.indexed += 1

    current_keys = {source.key for source in sources}
    removed = [
        identifier
        for key, entries in by_source.items() if key not in current_keys
        for identifier, _ in entries
    ]
    if removed:
        store.delete(ids=removed)
    report.removed_chunks = len(removed)
    return report
