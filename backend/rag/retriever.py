import json
import math
from google import genai
from google.genai import types
from database.db import get_connection


def _cosine_similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0


def embed_text(client, text, model, task_type):
    result = client.models.embed_content(
        model=model,
        contents=text,
        config=types.EmbedContentConfig(task_type=task_type, output_dimensionality=768),
    )
    return result.embeddings[0].values


def retrieve(question, client, embedding_model, top_k=4):
    query_vector = embed_text(client, question, embedding_model, "RETRIEVAL_QUERY")
    with get_connection() as connection:
        rows = connection.execute(
            """SELECT chunks.id, chunks.chunk_text, documents.title, chunks.embedding_json,
                      documents.title, documents.source_name, documents.source_url
               FROM chunks 
               JOIN documents ON documents.id = chunks.document_id
               WHERE chunks.embedding_json IS NOT NULL"""
        ).fetchall()

    scored = []
    for row in rows:
        vector = json.loads(row["embedding_json"])
        score = _cosine_similarity(query_vector, vector)
        scored.append((score, row))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [
        {
            "score": round(score, 4),
            "text": row["chunk_text"],
            "title": row["title"],
            "source_name": row["source_name"],
            "source_url": row["source_url"],
        }
        for score, row in scored[:top_k]
    ]
