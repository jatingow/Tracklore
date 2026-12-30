import json
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from database.db import get_connection, init_db, seed_db

load_dotenv()


def main():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("GEMINI_API_KEY is missing. Add it to backend/.env first.")

    init_db()
    seed_db()
    client = genai.Client(api_key=api_key)
    model = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")

    with get_connection() as connection:
        rows = connection.execute(
            "SELECT id, chunk_text FROM chunks WHERE embedding_json IS NULL"
        ).fetchall()
        for index, row in enumerate(rows, start=1):
            result = client.models.embed_content(
                model=model,
                contents=row["chunk_text"],
                config=types.EmbedContentConfig(
                    task_type="RETRIEVAL_DOCUMENT", output_dimensionality=768
                ),
            )
            vector = result.embeddings[0].values
            connection.execute(
                "UPDATE chunks SET embedding_json = ? WHERE id = ?",
                (json.dumps(vector), row["id"]),
            )
            print(f"Embedded {index}/{len(rows)} chunks")

    client.close()
    print("Knowledge base is ready.")


if __name__ == "__main__":
    main()
