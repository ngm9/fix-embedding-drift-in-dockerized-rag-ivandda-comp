# Fast-Track Assessment Plan

## Goal
Finish the assessment quickly with the smallest set of changes that proves consistent embeddings, a working migration path, and basic validation.

## Priority Order
1. Keep the shared embedding configuration already implemented.
   - Use `sentence-transformers/all-mpnet-base-v2` everywhere.
   - Keep only the existing unit tests for config and wiring.

2. Add one simple migration script.
   - Read all records from the current collection.
   - Write them into a new collection using the shared embedding function.
   - Preserve ids, documents, and metadata.

3. Add only the essential tests.
   - Pytest for migration payload parity: same ids, documents, metadata, and count.
   - Skip heavier checksum/rollback test layers unless needed.

4. Validate the stack with the shortest useful path.
   - Start Docker once.
   - Confirm `/health` works.
   - Run a few representative `/query` calls and capture results for the submission.

## De-scoped For Speed
- No full backup/export framework unless migration logic requires it.
- No resumable migration workflow.
- No broad CI/container test matrix.
- No extra abstractions beyond what is needed for the assessment.

## Recommended Execution Order
1. Migration script
2. Migration parity tests
3. Docker verification
4. Short submission notes with commands and results

## Success Criteria
- The app and init path use the same embedding model.
- A migration script re-embeds the existing collection into a new collection.
- Pytest proves ids, documents, metadata, and count are unchanged.
- The Dockerized API responds successfully to `/health` and sample `/query` requests.
