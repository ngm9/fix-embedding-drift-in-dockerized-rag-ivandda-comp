import os
from dataclasses import dataclass


DEFAULT_EMBEDDING_MODEL = "sentence-transformers/all-mpnet-base-v2"


@dataclass(frozen=True)
class Settings:
    chroma_host: str
    chroma_port: int
    collection_name: str
    target_collection_name: str
    chroma_retry_attempts: int
    chroma_retry_sleep_seconds: int
    embedding_model_name: str


def get_settings() -> Settings:
    return Settings(
        chroma_host=os.getenv("CHROMA_HOST", "chromadb"),
        chroma_port=int(os.getenv("CHROMA_PORT", "8000")),
        collection_name=os.getenv("CHROMA_COLLECTION", "utkrusht_docs"),
        target_collection_name=os.getenv(
            "CHROMA_TARGET_COLLECTION",
            "utkrusht_docs_mpnet",
        ),
        chroma_retry_attempts=int(os.getenv("CHROMA_RETRY_ATTEMPTS", "5")),
        chroma_retry_sleep_seconds=int(os.getenv("CHROMA_RETRY_SLEEP_SECONDS", "2")),
        embedding_model_name=os.getenv(
            "EMBEDDING_MODEL_NAME",
            DEFAULT_EMBEDDING_MODEL,
        ),
    )
