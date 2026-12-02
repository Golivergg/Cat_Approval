"""Ponto de entrada da aplicação: resposta, configuração e registro local."""

import hashlib
import json
from datetime import datetime, timezone
from uuid import uuid4

from .answers import answer_question
from .store import open_store


def ask(question, reference_date, config, store=None, llm=None):
    store = store if store is not None else open_store(config)
    saved = store.get(include=["metadatas"])
    # Identifica a base usada sem guardar uma cópia integral de cada documento.
    sources = sorted({
        (m["source_key"], m["fingerprint"]) for m in saved["metadatas"] or []
    })
    base_version = hashlib.sha256(json.dumps(sources).encode()).hexdigest()
    answer = answer_question(question, reference_date, config, store=store, llm=llm)
    answer["id"] = str(uuid4())
    answer["versao_base"] = base_version
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "pergunta": question,
        "configuracao": {
            "top_k": config.top_k,
            "chunk_size": config.chunk_size,
            "chunk_overlap": config.chunk_overlap,
            "max_answer_tokens": config.max_answer_tokens,
        },
        "resposta": answer,
    }
    log_path = config.storage_dir.parent / "rag_answers.jsonl"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False) + "\n")
    return answer
