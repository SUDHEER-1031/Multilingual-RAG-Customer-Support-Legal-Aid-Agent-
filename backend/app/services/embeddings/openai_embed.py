from langchain_openai import OpenAIEmbeddings

from app.core.config import get_settings
from app.core.exceptions import ServiceNotConfiguredError
from app.services.embeddings.base import EmbeddingProvider


class OpenAIEmbeddingProvider(EmbeddingProvider):
    """OpenAI embedding provider backed by LangChain OpenAIEmbeddings."""

    def __init__(self, api_key: str | None = None, model: str | None = None, dim: int | None = None) -> None:
        settings = get_settings()
        resolved_key = (api_key if api_key is not None else settings.openai_api_key).strip()
        if not resolved_key or resolved_key.startswith("your-"):
            raise ServiceNotConfiguredError("OpenAI Embeddings", "OPENAI_API_KEY")
        self._model = model or settings.openai_embedding_model
        self._dim = dim or settings.openai_embedding_dim
        self._client = OpenAIEmbeddings(api_key=resolved_key, model=self._model)

    @property
    def dimension(self) -> int:
        return self._dim

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        return self._client.embed_documents(texts)

    def embed_query(self, text: str) -> list[float]:
        return self._client.embed_query(text)
