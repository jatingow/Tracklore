import os
from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
from google import genai
from database.db import get_connection, init_db, seed_db
from rag.retriever import retrieve
from rag.generator import generate_answer

load_dotenv()
app = Flask(__name__)
CORS(app, origins=[os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")])

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
EMBEDDING_MODEL = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")

init_db()
seed_db()


def get_client():
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not configured. Add it to backend/.env.")
    return genai.Client(api_key=GEMINI_API_KEY)


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "service": "music-intelligence-api"})


@app.get("/api/artists")
def artists():
    query = request.args.get("q", "").strip()
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT id, name, slug, description FROM artists WHERE name LIKE ? ORDER BY name",
            (f"%{query}%",),
        ).fetchall()
    return jsonify([dict(row) for row in rows])


@app.get("/api/artists/<slug>")
def artist_detail(slug):
    with get_connection() as connection:
        artist = connection.execute(
            "SELECT id, name, slug, description FROM artists WHERE slug = ?", (slug,)
        ).fetchone()
        if not artist:
            return jsonify({"error": "Artist not found"}), 404
        docs = connection.execute(
            "SELECT title, source_name, source_url FROM documents WHERE artist_id = ? ORDER BY title",
            (artist["id"],),
        ).fetchall()
    return jsonify({"artist": dict(artist), "documents": [dict(row) for row in docs]})


@app.post("/api/research/ask")
def ask_research():
    body = request.get_json(silent=True) or {}
    question = (body.get("question") or "").strip()
    if not question:
        return jsonify({"error": "Please provide a question."}), 400
    if len(question) > 1200:
        return jsonify({"error": "Question is too long (max 1200 characters)."}), 400

    client = None
    try:
        client = get_client()
        evidence = retrieve(question, client, EMBEDDING_MODEL, top_k=4)
        answer = generate_answer(client, GEMINI_MODEL, question, evidence)
        sources = [
            {"id": index, "title": item["title"], "source_name": item["source_name"],
             "url": item["source_url"], "score": item["score"]}
            for index, item in enumerate(evidence, start=1)
        ]
        return jsonify({"answer": answer, "sources": sources})
    except Exception as error:
        app.logger.exception("Research request failed")
        return jsonify({"error": str(error)}), 500
    finally:
        if client:
            client.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
