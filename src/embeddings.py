from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

from .config import get_settings


def build_embedding_function(model_name: str | None = None) -> SentenceTransformerEmbeddingFunction:
    settings = get_settings()
    return SentenceTransformerEmbeddingFunction(
        model_name=model_name or settings.embedding_model_name
    )
