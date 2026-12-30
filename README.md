# Drive RAG
Question answering over a Google Drive folder, with sources.

## Setup
1. `pip install -r requirements.txt` and install Tesseract OCR.
2. Copy `.env.example` to `.env`, fill it in, and add `service_account.json`.
3. Share the Drive folder with the service account email (Viewer).
4. `uvicorn api.main:app --reload`, then open http://127.0.0.1:8000/docs

## Architecture
Drive (`connectors/`) -> parse, OCR, chunk (`processing/`) -> bge-small (`embedding/`)
-> SQLite + FAISS (`search/`) -> FastAPI + LLM (`api/`)

- Incremental sync by file ID and checksum or modified time.
- `Archive/` is excluded; `Restricted/` needs the `x-api-key` header.
- Answers are cached until the next sync.

## Limitations
Vector search only, one shared admin key, simple prompt-injection line filter,
travel table header detection is specific to this data, FAISS index is rebuilt per query.

## Sample queries and outputs
(paste your real results here)
