# Weii World Encyclopedia — RAG API

A RAG-powered encyclopedia API for **Weii**, an imaginary world. Ask questions in natural language and get answers grounded in the world's lore — powered by FastAPI, OpenAI embeddings, and in-memory vector search.

## Features
- `/health` — check service status and number of loaded chunks
- `/ask` — ask any question about Weii; returns an answer, source files, and retrieved context

## RAG Flow
```
User question → OpenAI Embedding → Cosine similarity search → Top-K chunks retrieved → LLM answers with context
```

## Project Structure
```
ai_rag_backend_project/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI routes
│   └── rag_service.py    # Embedding, retrieval, LLM call
├── data/
│   ├── world_overview.md
│   ├── population.md
│   ├── races.md
│   ├── politics.md
│   ├── geography.md
│   ├── history.md
│   └── culture.md
├── .env.example
├── requirements.txt
└── README.md
```

## Setup
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set your `OPENAI_API_KEY`.

## Start
```bash
uvicorn app.main:app --reload
```

## Interactive API Docs
Open in your browser after starting the server:
```
http://127.0.0.1:8000/docs
```
This gives you a full interactive UI to test all endpoints without writing any code.

## Example Requests

**Health check:**
```bash
curl http://127.0.0.1:8000/health
```

**Ask a question:**
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What races live in Weii?", "top_k": 3}'
```

**Example response:**
```json
{
  "question": "What races live in Weii?",
  "answer": "Weii is home to five major races: the Ashborn, Stonewarden, Silvenveil, Dustwalker, and Ironblood...",
  "retrieved_chunks": ["..."],
  "sources": ["races.md", "population.md"]
}
```

## Adding World Lore
All knowledge lives in the `data/` folder as `.md` or `.txt` files. To add new topics:
1. Create a new file, e.g. `data/economy.md`
2. Write content in plain English using `##` headings
3. Restart the server — it auto-loads all files on startup

## Notes
- Retrieval uses OpenAI embeddings + cosine similarity (in-memory, no vector DB required)
- Each chunk returned includes its source filename so answers are traceable
- Adding more detail to `data/` files directly improves answer quality
