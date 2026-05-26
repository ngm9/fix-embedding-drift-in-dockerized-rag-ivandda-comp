### Task Overview
Utkrusht operates a containerized RAG system where a FastAPI application retrieves documentation context from a ChromaDB vector store. Currently, the system relies on ChromaDB’s default embedding function, meaning no explicit embedding model is configured in the app or during initialization. A new requirement mandates using a specific embedding model for improved retrieval quality. However, because past data was embedded using the default model, the existing vectors are incompatible with the new query embeddings.

### Objectives
- Introduce a consistent embedding strategy across the RAG pipeline by configuring the system to use the specified sentence-transformers/all-mpnet-base-v2 model instead of ChromaDB’s default behavior.
- Develop a safe and repeatable process to refresh all existing vector data so that stored embeddings align with the updated model.
- Ensure the revised embedding workflow operates correctly within the Dockerized environment.
- Validate that retrieval behavior reflects the updated embedding model by exercising a few representative queries and confirming that responses align more closely with the intent of the input.

## Application Access

- RAG API (FastAPI application):
  - Base URL: `http://<DROPLET_IP>:8000`
  - `GET /health` — Health check endpoint reporting the status of the RAG app and its connection to ChromaDB/data.
  - `POST /query` — Submit a query to the RAG system. The body should be JSON of the form:
    ```json
    {
      "query": "How does Utkrusht pre-populate skill assessments?",
      "top_k": 3
    }
    ```
  - `GET /docs` — FastAPI's Swagger UI for exploring and testing the API.

- ChromaDB HTTP API (for debugging and validation):
  - Heartbeat: `GET http://<DROPLET_IP>:8001/api/v1/heartbeat` — confirm ChromaDB is running.
  - Collections: `GET http://<DROPLET_IP>:8001/api/v1/collections` — list existing collections and verify that the Utkrusht documentation collection is present.

### How to Verify
- Start the full Docker stack and confirm ChromaDB, the initialization process, and the RAG app come up cleanly.
- Connect to ChromaDB to confirm the vector store is reachable and contains expected data.
- Execute your re-embedding script and verify that documents are successfully updated using the new model.
- Send a few test queries to the RAG API and observe clearer, more relevant document retrieval compared to the default embedding behavior.
- Optionally inspect similarity scores or document ordering to confirm meaningful improvements.

### Helpful Tips
- Inspect how the current RAG app interacts with ChromaDB; since no model is explicitly set, ChromaDB has been embedding documents using its built-in default.
- When switching to a custom embedding model, ensure both query-time embeddings and stored vector embeddings are generated using the same model.
- A re-embedding script is often the simplest way to migrate existing documents: fetch them, update their embeddings, and write them back.
- Leverage Docker networking to run and test the new embedding pipeline without modifying how services discover each other.
- Try a few reference queries before and after your changes to observe the improvements in retrieval quality.

## Delivered Changes
- Added an explicit shared embedding configuration using `sentence-transformers/all-mpnet-base-v2`.
- Updated both the FastAPI app and the initialization path to use the same embedding function.
- Added a simple migration script to re-embed the existing collection into a new target collection.
- Updated Docker configuration so the app can be pointed at the migrated collection by environment variable.

## Time-Constrained Tradeoffs
- The migration workflow was optimized for speed of delivery, not maximum operational safety.
- The current migration script is intentionally simple and does not implement resumability, checkpointing, or automatic rollback.
- Validation was kept lightweight: unit tests for config/wiring, migration execution, and endpoint smoke checks.

## What Should Be Improved Next
- Add a real backup/export step before migration, including collection manifests, row counts, and integrity hashes.
- Add migration parity tests that compare source and target ids, documents, metadata, and counts automatically.
- Add rollback support by preserving the previous collection and making collection cutover explicit and reversible.
- Add structured logging around migration progress, collection counts, startup state, and query failures.
- Add clearer operational commands for rebuild, migrate, cutover, and rollback.
- Remove duplicated or unnecessary files copied during manual deployment and formalize the deployment path.

## Security And Reliability Gaps
- No dedicated security test suite was added.
- No dependency or container vulnerability scanning was added.
- No authentication, rate limiting, or network access restrictions were added to the exposed API endpoints.
- No secret-management layer was added beyond environment variables.
- No resource limits or timeout tuning were added for heavier embedding workloads.
- No load, stress, or restart-persistence tests were added for the deployed environment.

## Production Hardening Recommendations
- Add `pytest` integration tests that exercise backup, migration parity, and API behavior against Docker services.
- Add container health and readiness checks for every service involved in startup ordering.
- Add a CI pipeline for tests, linting, image builds, and dependency scanning.
- Pin and review transitive dependencies more strictly, especially ML and vector database packages.
- Add observability basics: request logging, error logging, metrics, and migration audit logs.
- Document an explicit release procedure for embedding changes so query-time and stored embeddings never drift again.
