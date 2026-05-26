import math

import chromadb

from src.config import get_settings
from src.embeddings import build_embedding_function
from src.vector_store import _wait_for_chromadb


BATCH_SIZE = 100


def get_client() -> chromadb.HttpClient:
    settings = get_settings()
    return chromadb.HttpClient(
        host=settings.chroma_host,
        port=settings.chroma_port,
    )


def migrate_collection() -> None:
    settings = get_settings()

    source_name = settings.collection_name
    target_name = settings.target_collection_name

    if source_name == target_name:
        raise ValueError("Source and target collection names must be different.")

    client = get_client()
    source = client.get_collection(name=source_name)
    target = client.get_or_create_collection(
        name=target_name,
        embedding_function=build_embedding_function(),
    )

    source_count = source.count()
    target_count = target.count()

    if source_count == 0:
        print(f"[migrate] Source collection '{source_name}' is empty. Nothing to migrate.")
        return

    if target_count > 0:
        raise RuntimeError(
            f"Target collection '{target_name}' is not empty (count={target_count}). "
            "Use a fresh target collection."
        )

    total_batches = math.ceil(source_count / BATCH_SIZE)
    print(
        f"[migrate] Migrating {source_count} records from '{source_name}' "
        f"to '{target_name}' in {total_batches} batch(es)."
    )

    for batch_index, offset in enumerate(range(0, source_count, BATCH_SIZE), start=1):
        batch = source.get(
            limit=BATCH_SIZE,
            offset=offset,
            include=["documents", "metadatas"],
        )
        ids = batch.get("ids", [])
        documents = batch.get("documents", [])
        metadatas = batch.get("metadatas", [])

        if not ids:
            continue

        target.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
        )
        print(
            f"[migrate] Batch {batch_index}/{total_batches} migrated "
            f"({len(ids)} records)."
        )

    final_count = target.count()
    if final_count != source_count:
        raise RuntimeError(
            f"Migration count mismatch: source={source_count}, target={final_count}."
        )

    print(
        f"[migrate] Migration complete. Target collection '{target_name}' "
        f"now has {final_count} records."
    )


if __name__ == "__main__":
    print("[migrate] Waiting for ChromaDB to be ready...")
    _wait_for_chromadb()
    migrate_collection()
