import time
from typing import Any, Dict

import chromadb
import requests

from .config import get_settings
from .embeddings import build_embedding_function


def _wait_for_chromadb() -> None:
    """Wait for ChromaDB's HTTP API to become available with simple retries."""
    settings = get_settings()
    base_url = f"http://{settings.chroma_host}:{settings.chroma_port}"
    for attempt in range(1, settings.chroma_retry_attempts + 1):
        try:
            resp = requests.get(f"{base_url}/api/v1/heartbeat", timeout=3)
            if resp.status_code == 200:
                return
        except Exception:
            # Ignore and retry
            pass
        time.sleep(settings.chroma_retry_sleep_seconds)

    raise RuntimeError(
        f"ChromaDB at {base_url} not reachable after "
        f"{settings.chroma_retry_attempts} attempts."
    )


def get_client() -> chromadb.HttpClient:
    """Return a ChromaDB HTTP client, waiting for readiness if needed."""
    _wait_for_chromadb()
    settings = get_settings()
    client = chromadb.HttpClient(
        host=settings.chroma_host,
        port=settings.chroma_port,
    )
    return client


def get_collection() -> Any:
    """Get or create the main collection using the configured embedding model."""
    client = get_client()
    settings = get_settings()
    return client.get_or_create_collection(
        name=settings.collection_name,
        embedding_function=build_embedding_function(),
    )


def ensure_collection_has_data(min_docs: int = 1) -> bool:
    """Return True if the collection exists and has at least `min_docs` entries."""
    coll = get_collection()
    try:
        count = coll.count()
    except Exception:
        # Fallback in case `count` is unavailable
        results: Dict[str, Any] = coll.get(limit=min_docs)
        count = len(results.get("ids", []))
    return count >= min_docs


def query_collection(query_text: str, top_k: int = 3) -> Dict[str, Any]:
    """Run a similarity search against the collection using configured embeddings."""
    coll = get_collection()
    results = coll.query(query_texts=[query_text], n_results=top_k)
    return results
