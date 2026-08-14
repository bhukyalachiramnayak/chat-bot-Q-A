# Construction Doc Q&A Bot

RAG-powered construction document assistant for searching specs, safety manuals, contracts, and other project PDFs using natural language.

Built for the My Home Constructions GET AI Engineer role.

## Project Preview

<p align="center">
  <img src="assets/construction-doc-qa.png" alt="Construction Doc Q&A UI" width="1200">
</p>

## What It Does

1. Upload construction PDFs such as specifications, safety manuals, and contracts.
2. Chunk and embed document text into ChromaDB.
3. Ask questions in plain English.
4. Retrieve the most relevant document sections.
5. Generate grounded answers with source and page references.

## Tech Stack

| Layer | Tool |
|---|---|
| LLM | OpenAI-compatible model API |
| Embeddings | OpenAI `text-embedding-3-small` |
| Vector DB | ChromaDB |
| RAG Framework | LangChain |
| Backend API | FastAPI + Uvicorn |
| Frontend | Vanilla HTML, CSS, and JavaScript |
| Container | Docker + Docker Compose |

## Project Structure

```text
construction-qa-bot/
|-- main.py              # FastAPI app entry point
|-- app/
|   |-- config.py        # Environment config
|   |-- ingestion.py     # PDF -> chunks -> ChromaDB
|   |-- rag.py           # Retrieve + LLM answer
|   `-- routes.py        # API endpoints
|-- frontend/
|   `-- index.html       # Chat UI
|-- tests/
|   `-- test_api.py      # Basic API tests
|-- data/
|   |-- docs/            # Optional PDF uploads
|   `-- chroma_db/       # Persistent vector store
|-- requirements.txt
|-- Dockerfile
|-- docker-compose.yml
`-- .env.example
```

## Setup

### Option A: Run locally

```bash
git clone <your-repo>
cd construction-qa-bot
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload
```

Then open `http://localhost:8000`.

### Option B: Docker Compose

```bash
cp .env.example .env
docker-compose up --build
```

Then open `http://localhost:8000`.

### Option C: Docker only

```bash
docker build -t construction-qa .
docker run -p 8000:8000 --env-file .env construction-qa
```

## API Reference

### `POST /api/upload`
Upload a PDF to ingest into ChromaDB.

```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@safety_manual.pdf"
```

### `POST /api/ask`
Ask a question about uploaded documents.

```bash
curl -X POST http://localhost:8000/api/ask \
  -H "Content-Type: application/json" \
  -d "{\"question\": \"What PPE is required on site?\"}"
```

### `GET /api/docs-list`
List all ingested documents.

### `DELETE /api/docs/{filename}`
Remove a document from the index.

### Swagger UI

Interactive docs: `http://localhost:8000/docs`

## Run Tests

```bash
pip install pytest
pytest tests/ -v
```

## How RAG Works

```text
User question
    |
    v
Embed question -> text-embedding-3-small
    |
    v
ChromaDB query -> cosine similarity search -> top 4 chunks
    |
    v
Build prompt -> system prompt + retrieved chunks + question
    |
    v
LLM call -> grounded answer
    |
    v
Return answer + source references
```

## Key Tunables

- `CHUNK_SIZE`: larger chunks give more context but less precision.
- `CHUNK_OVERLAP`: helps avoid cutting sentences at boundaries.
- `TOP_K_RESULTS`: controls how many chunks are retrieved.
- `temperature=0.2`: keeps answers more factual.

## Future Improvements

- Add conversation history for multi-turn chat
- Add reranking after retrieval
- Add answer logging and evaluation
- Support DOCX and Excel files
- Add authentication
- Deploy to a cloud platform
