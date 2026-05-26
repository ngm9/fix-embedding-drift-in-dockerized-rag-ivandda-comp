from src.config import DEFAULT_EMBEDDING_MODEL, get_settings


def test_get_settings_uses_defaults(monkeypatch):
    monkeypatch.delenv("CHROMA_HOST", raising=False)
    monkeypatch.delenv("CHROMA_PORT", raising=False)
    monkeypatch.delenv("CHROMA_COLLECTION", raising=False)
    monkeypatch.delenv("CHROMA_RETRY_ATTEMPTS", raising=False)
    monkeypatch.delenv("CHROMA_RETRY_SLEEP_SECONDS", raising=False)
    monkeypatch.delenv("EMBEDDING_MODEL_NAME", raising=False)

    settings = get_settings()

    assert settings.chroma_host == "chromadb"
    assert settings.chroma_port == 8000
    assert settings.collection_name == "utkrusht_docs"
    assert settings.target_collection_name == "utkrusht_docs_mpnet"
    assert settings.chroma_retry_attempts == 5
    assert settings.chroma_retry_sleep_seconds == 2
    assert settings.embedding_model_name == DEFAULT_EMBEDDING_MODEL


def test_get_settings_reads_environment(monkeypatch):
    monkeypatch.setenv("CHROMA_HOST", "vector-db")
    monkeypatch.setenv("CHROMA_PORT", "9000")
    monkeypatch.setenv("CHROMA_COLLECTION", "docs_v2")
    monkeypatch.setenv("CHROMA_TARGET_COLLECTION", "docs_v3")
    monkeypatch.setenv("CHROMA_RETRY_ATTEMPTS", "9")
    monkeypatch.setenv("CHROMA_RETRY_SLEEP_SECONDS", "4")
    monkeypatch.setenv("EMBEDDING_MODEL_NAME", "custom/model")

    settings = get_settings()

    assert settings.chroma_host == "vector-db"
    assert settings.chroma_port == 9000
    assert settings.collection_name == "docs_v2"
    assert settings.target_collection_name == "docs_v3"
    assert settings.chroma_retry_attempts == 9
    assert settings.chroma_retry_sleep_seconds == 4
    assert settings.embedding_model_name == "custom/model"
