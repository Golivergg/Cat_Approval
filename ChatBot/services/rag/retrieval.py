"""Seleciona a versão vigente ANTES de fazer a busca por similaridade."""

from datetime import date

from .store import open_store


def active_sources(metadatas: list[dict], reference_date: date) -> list[str]:
    ordinal = reference_date.toordinal()
    documents = {}
    for metadata in metadatas:
        if metadata["valid_from"] <= ordinal < metadata["valid_until"]:
            documents.setdefault(metadata["document_id"], {})[metadata["source_key"]] = metadata
    selected = []
    for versions in documents.values():
        newest_start = max(m["valid_from"] for m in versions.values())
        latest = [m for m in versions.values() if m["valid_from"] == newest_start]
        if len(latest) != 1:
            raise ValueError("Há versões do mesmo documento com início de vigência ambíguo.")
        selected.append(latest[0]["source_key"])
    return selected


def retrieve(question: str, reference_date: date, config, store=None):
    if not question.strip():
        raise ValueError("Informe uma pergunta.")
    store = store if store is not None else open_store(config)
    saved = store.get(include=["metadatas"])
    keys = active_sources(saved["metadatas"] or [], reference_date)
    if not keys:
        return []
    return store.similarity_search(
        question,
        k=config.top_k,
        filter={"source_key": {"$in": keys}},
    )
