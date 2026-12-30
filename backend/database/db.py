import json
import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = Path(os.getenv("DATABASE_PATH", BASE_DIR / "data" / "music_intelligence.db"))
if not DB_PATH.is_absolute():
    DB_PATH = (BASE_DIR / DB_PATH).resolve()


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    schema = (BASE_DIR / "database" / "schema.sql").read_text(encoding="utf-8")
    with get_connection() as connection:
        connection.executescript(schema)


def seed_db():
    seed_path = BASE_DIR / "data" / "seed_documents.json"
    records = json.loads(seed_path.read_text(encoding="utf-8"))
    with get_connection() as connection:
        for record in records:
            connection.execute(
                "INSERT OR IGNORE INTO artists(name, slug, description) VALUES (?, ?, ?)",
                (record["artist"], record["slug"], record["description"]),
            )
            artist = connection.execute(
                "SELECT id FROM artists WHERE slug = ?", (record["slug"],)
            ).fetchone()
            existing = connection.execute(
                "SELECT id FROM documents WHERE title = ? AND source_url = ?",
                (record["title"], record["source_url"]),
            ).fetchone()
            if not existing:
                cursor = connection.execute(
                    """INSERT INTO documents(title, artist_id, source_name, source_url, content)
                       VALUES (?, ?, ?, ?, ?)""",
                    (record["title"], artist["id"], record["source_name"],
                     record["source_url"], record["content"]),
                )
                connection.execute(
                    "INSERT INTO chunks(document_id, chunk_text) VALUES (?, ?)",
                    (cursor.lastrowid, record["content"]),
                )
