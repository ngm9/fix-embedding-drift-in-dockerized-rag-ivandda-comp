import importlib.util
from pathlib import Path

from src import embeddings, vector_store


def load_init_script_module():
    module_path = Path(__file__).resolve().parents[1] / "init-scripts" / "load_data.py"
    spec = importlib.util.spec_from_file_location("load_data_module", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec is not None
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_build_embedding_function_uses_configured_model(monkeypatch):
    captured = {}

    class FakeEmbeddingFunction:
        def __init__(self, model_name):
            captured["model_name"] = model_name

    monkeypatch.setenv("EMBEDDING_MODEL_NAME", "configured/model")
    monkeypatch.setattr(
        embeddings,
        "SentenceTransformerEmbeddingFunction",
        FakeEmbeddingFunction,
    )

    embedding_function = embeddings.build_embedding_function()

    assert isinstance(embedding_function, FakeEmbeddingFunction)
    assert captured["model_name"] == "configured/model"


def test_vector_store_get_collection_passes_embedding_function(monkeypatch):
    captured = {}

    class FakeClient:
        def get_or_create_collection(self, *, name, embedding_function):
            captured["name"] = name
            captured["embedding_function"] = embedding_function
            return "collection"

    fake_embedding_function = object()
    monkeypatch.setattr(vector_store, "get_client", lambda: FakeClient())
    monkeypatch.setattr(
        vector_store,
        "build_embedding_function",
        lambda: fake_embedding_function,
    )
    monkeypatch.setenv("CHROMA_COLLECTION", "test_collection")

    collection = vector_store.get_collection()

    assert collection == "collection"
    assert captured["name"] == "test_collection"
    assert captured["embedding_function"] is fake_embedding_function


def test_init_loader_get_collection_passes_embedding_function(monkeypatch):
    load_data = load_init_script_module()
    captured = {}

    class FakeClient:
        def get_or_create_collection(self, *, name, embedding_function):
            captured["name"] = name
            captured["embedding_function"] = embedding_function
            return "collection"

    fake_embedding_function = object()
    monkeypatch.setattr(load_data, "build_embedding_function", lambda: fake_embedding_function)
    monkeypatch.setenv("CHROMA_COLLECTION", "init_collection")

    collection = load_data.get_collection(FakeClient())

    assert collection == "collection"
    assert captured["name"] == "init_collection"
    assert captured["embedding_function"] is fake_embedding_function
