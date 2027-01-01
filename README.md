# Tracklore — Music Intelligence prototype

A small full-stack starter: React/Vite frontend, Flask API, SQLite knowledge store, Gemini embeddings and Gemini answer generation.

## Prerequisites
- Python 3.10+
- Node.js 20+
- A Gemini Developer API key from https://aistudio.google.com/app/apikey

## 1. Backend setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
```

Put your API key in `backend/.env`:

```env
GEMINI_API_KEY=your_real_key
GEMINI_MODEL=gemini-3.8-flash
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
```

Create the starter database and embed the seed notes:

```bash
python -m ingestion.embed
```

Start Flask:

```bash
python app.py
```

The API should respond at http://localhost:5000/api/health.

## 2. Frontend setup

Open a second terminal:

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open http://localhost:5173.

## 3. First test

Ask: `What is distinctive about the early mixtape era of The Weeknd?`

The backend embeds the question, ranks stored chunks by cosine similarity, passes the retrieved evidence to Gemini, and returns an answer with source references.

## Important data note

The bundled JSON is only a tiny demo corpus to verify the pipeline. It is not a publication-ready music reference library. Its MusicBrainz links are search pages, not individual source records. Before using this as an internship portfolio demonstration, replace or expand these notes with researched, claim-level sources (interviews, liner notes, label/artist pages, and verified database records). The model is instructed to answer only from retrieved material, but retrieval-grounded output is not automatically guaranteed to be factually correct.

## API endpoints
- `GET /api/health`
- `GET /api/artists?q=weeknd`
- `GET /api/artists/the-weeknd`
- `POST /api/research/ask` with `{ "question": "..." }`

## Current limitations
- Simple cosine search over a small SQLite-stored vector set; no reranker yet.
- One chunk per seed note; chunking and ingestion UI are next steps.
- Relationship graph and artist detail page are not implemented yet.
- Do not commit `.env` or expose your API key in frontend code.
