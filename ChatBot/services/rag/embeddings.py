"""Adaptador LangChain para a API de embeddings do OpenRouter.

Documentos e perguntas usam o mesmo modelo. Não utiliza uma chave da OpenAI.
"""

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from langchain_core.embeddings import Embeddings


class OpenRouterEmbeddings(Embeddings):
    def __init__(self, model: str, api_key: str, batch_size: int = 32):
        self.model = model
        self.api_key = api_key
        self.batch_size = batch_size

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        if not self.api_key:
            raise ValueError("Defina OPENROUTER_API_KEY no .env.")
        vectors = []
        for start in range(0, len(texts), self.batch_size):
            batch = texts[start:start + self.batch_size]
            request = Request(
                "https://openrouter.ai/api/v1/embeddings",
                data=json.dumps({
                    "model": self.model,
                    "input": batch,
                    "encoding_format": "float",
                }).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                method="POST",
            )
            try:
                with urlopen(request, timeout=60) as response:
                    payload = json.load(response)
            except HTTPError as error:
                raise RuntimeError(
                    f"OpenRouter embeddings: HTTP {error.code}. "
                    "Confira chave, saldo e ID do modelo."
                ) from None
            except URLError:
                raise RuntimeError("Não foi possível acessar o OpenRouter.") from None
            items = sorted(payload.get("data", []), key=lambda item: item["index"])
            if (
                [item["index"] for item in items] != list(range(len(batch)))
                or any(not item.get("embedding") for item in items)
            ):
                raise RuntimeError("O OpenRouter retornou embeddings incompletos.")
            vectors.extend(item["embedding"] for item in items)
        return vectors

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([text])[0]
