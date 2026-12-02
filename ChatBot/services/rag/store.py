"""Abre o mesmo Chroma em disco; nunca indexa durante uma pergunta."""

from langchain_chroma import Chroma

from .embeddings import OpenRouterEmbeddings


def open_store(config):
    store = Chroma(
        collection_name="cat_approval",
        persist_directory=str(config.storage_dir),
        embedding_function=OpenRouterEmbeddings(
            model=config.embedding_model,
            api_key=config.api_key,
        ),
        collection_metadata={"hnsw:space": "cosine"},
    )
    sample = store.get(limit=1, include=["metadatas"])
    if sample["ids"]:
        model = sample["metadatas"][0].get("embedding_model")
        if model != config.embedding_model:
            raise ValueError(
                "O modelo de embeddings difere do índice salvo. "
                "Use outra pasta de índice para reindexar com o novo modelo."
            )
    return store
