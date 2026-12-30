
import json

from database.db import BASE_DIR, get_connection
from ingestion.chunker import chunk_text


def seed_db():
    """
    Populate the database with seed artists and documents,
    then split documents into chunks.
    """

    seed_path = BASE_DIR / "data" / "seed_documents.json"

    if not seed_path.exists():
        raise FileNotFoundError(
            f"Seed file not found: {seed_path}"
        )

    records = json.loads(
        seed_path.read_text(encoding="utf-8")
    )

    with get_connection() as connection:

        for record in records:

            # 1. Insert artist if it doesn't exist.
            connection.execute(
                """
                INSERT OR IGNORE INTO artists
                (name, slug, description)
                VALUES (?, ?, ?)
                """,
                (
                    record["artist"],
                    record["slug"],
                    record["description"]
                )
            )

            artist = connection.execute(
                """
                SELECT id FROM artists
                WHERE slug = ?
                """,
                (record["slug"],)
            ).fetchone()

            # 2. Check whether document already exists.
            document = connection.execute(
                """
                SELECT id, content FROM documents
                WHERE title = ? AND source_url = ?
                """,
                (
                    record["title"],
                    record["source_url"]
                )
            ).fetchone()

            if document:
                document_id = document["id"]
            else:
                cursor = connection.execute(
                    """
                    INSERT INTO documents
                    (title, artist_id, source_name, source_url, content)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        record["title"],
                        artist["id"],
                        record["source_name"],
                        record["source_url"],
                        record["content"]
                    )
                )

                document_id = cursor.lastrowid

            # 3. Check whether chunks already exist.
            existing_chunks = connection.execute(
                """
                SELECT id, chunk_text
                FROM chunks
                WHERE document_id = ?
                ORDER BY id
                """,
                (document_id,)
            ).fetchall()

            # Replace the original single full-document chunk
            # created by the previous seed_db implementation.
            if (
                len(existing_chunks) == 1
                and existing_chunks[0]["chunk_text"] == document["content"]
                if document else False
            ):
                connection.execute(
                    "DELETE FROM chunks WHERE document_id = ?",
                    (document_id,)
                )
                existing_chunks = []

            # 4. Create chunks only if none exist.
            if not existing_chunks:
                chunks = chunk_text(record["content"])

                for index, chunk in enumerate(chunks):
                    connection.execute(
                        """
                        INSERT INTO chunks
                        (document_id, chunk_text, chunk_index)
                        VALUES (?, ?, ?)
                        """,
                        (document_id, chunk, index)
                    )

    print("Database seeding completed.")

if __name__ == "__main__":
    seed_db()