
import json
import math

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
        config=types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=768
        ),
    )

    return result.embeddings[0].values


def _find_artist(question, connection):
    artists = connection.execute(
        "SELECT id, name FROM artists ORDER BY LENGTH(name) DESC"
    ).fetchall()

    question_lower = question.casefold()

    for artist in artists:
        if artist["name"].casefold() in question_lower:
            return artist["id"], artist["name"]

    return None, None


def retrieve(question, client, embedding_model, top_k=4):
    query_vector = embed_text(
        client,
        question,
        embedding_model,
        "RETRIEVAL_QUERY"
    )

    with get_connection() as connection:
        artist_id, artist_name = _find_artist(question, connection)

        query = """
            SELECT
                chunks.id,
                chunks.chunk_text,
                chunks.embedding_json,
                documents.title,
                documents.source_name,
                documents.source_url,
                documents.artist_id
            FROM chunks
            JOIN documents
                ON documents.id = chunks.document_id
            WHERE chunks.embedding_json IS NOT NULL
        """

        params = []

        if artist_id is not None:
            query += " AND documents.artist_id = ?"
            params.append(artist_id)

        rows = connection.execute(query, params).fetchall()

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
            "artist_id": row["artist_id"],
            "matched_artist": artist_name,
        }
        for score, row in scored[:top_k]
    ]
