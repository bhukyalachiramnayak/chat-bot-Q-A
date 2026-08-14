# 🏗 Construction Document Q&A Bot

A RAG (Retrieval-Augmented Generation) chatbot that lets you ask natural language questions about construction documents — specs, safety manuals, contracts, and more.

Built for the **My Home Constructions GET – AI Engineer** role.

---

## What it does

1. **Upload** construction PDFs (specifications, safety manuals, contracts)
2. **Chunks + embeds** them and stores in ChromaDB (vector database)
3. **You ask** a question in plain English
4. It **retrieves** the most relevant document sections
5. An **LLM generates** a grounded answer with source + page references

---

## Tech Stack

| Layer | Tool |
|---|---|
| LLM | Groq (free Llama 3) or OpenAI GPT |
| Embeddings | OpenAI `text-embedding-3-small` |
| Vector DB | ChromaDB (local, persistent) |
| RAG framework | LangChain |
| Backend API | FastAPI + Uvicorn |
| Frontend | Vanilla HTML/CSS/JS |
| Container | Docker + Docker Compose |

---

## Project Structure

```
construction-qa-bot/
├── main.py              # FastAPI app entry point
├── app/
│   ├── config.py        # Environment config
│   ├── ingestion.py     # PDF → chunks → ChromaDB (Step 1)
│   ├── rag.py           # Retrieve + LLM answer (Step 2)
│   └── routes.py        # API endpoints
├── frontend/
│   └── index.html       # Chat UI
├── tests/
│   └── test_api.py      # Basic API tests
├── data/
│   ├── docs/            # (optional) drop PDFs here
│   └── chroma_db/       # ChromaDB persists here
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

---

## Setup (3 ways)

### Option A — Run locally (quickest)

**1. Clone and install dependencies**
```bash
git clone <your-repo>
cd construction-qa-bot
pip install -r requirements.txt
```

**2. Set up your API key**
```bash
cp .env.example .env
# Edit .env and add your Groq or OpenAI API key
```

Get a **free** Groq key at https://console.groq.com (no credit card needed).

**3. Start the server**
```bash
uvicorn main:app --reload
```

**4. Open the app**

Go to http://localhost:8000 in your browser.

---

### Option B — Docker Compose (recommended for demo)

```bash
cp .env.example .env
# Add your API key to .env

docker-compose up --build
```

Open http://localhost:8000

---

### Option C — Docker only

```bash
docker build -t construction-qa .
docker run -p 8000:8000 --env-file .env construction-qa
```

---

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
  -d '{"question": "What PPE is required on site?"}'
```

### `GET /api/docs-list`
List all ingested documents.

### `DELETE /api/docs/{filename}`
Remove a document from the index.

### Swagger UI
Interactive docs at: http://localhost:8000/docs

---

## Run Tests

```bash
pip install pytest
pytest tests/ -v
```

---

## How RAG works (for interviews)

```
User question
     │
     ▼
Embed question  ──► text-embedding-3-small
     │
     ▼
ChromaDB query  ──► cosine similarity search → top 4 chunks
     │
     ▼
Build prompt    ──► System prompt + retrieved chunks + question
     │
     ▼
LLM call        ──► Llama 3 / GPT generates grounded answer
     │
     ▼
Return answer + source references (filename + page number)
```

Key parameters to tune:
- `CHUNK_SIZE` — larger = more context per chunk, but less precise retrieval
- `CHUNK_OVERLAP` — helps avoid cutting sentences at boundaries
- `TOP_K_RESULTS` — how many chunks to retrieve (more = richer context, but longer prompt)
- `temperature=0.2` — low = more factual answers

---

## Improvements to add (for bonus points in interviews)

- [ ] Add conversation history (multi-turn chat)
- [ ] Add a re-ranking step (cross-encoder) after retrieval
- [ ] Evaluation: log questions + answers to a CSV and score with an LLM judge
- [ ] Support multiple file types (DOCX, Excel)
- [ ] Add authentication to the API
- [ ] Deploy to AWS/GCP/Azure (Cloud Run is easiest)
