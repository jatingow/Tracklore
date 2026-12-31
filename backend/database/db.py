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
    connection.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS idx_artists_musicbrainz_id
    ON artists(musicbrainz_id)
    WHERE musicbrainz_id IS NOT NULL
    """)



def _add_column_if_missing(connection, table, column, definition):
    columns = {
        row["name"]
        for row in connection.execute(f"PRAGMA table_info({table})")
    }

    if column not in columns:
        connection.execute(
            f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
        )


def init_db():
    schema = (
        BASE_DIR / "database" / "schema.sql"
    ).read_text(encoding="utf-8")

    with get_connection() as connection:
        connection.executescript(schema)

        # Document metadata
        _add_column_if_missing(
            connection, "documents",
            "source_type",
            "TEXT NOT NULL DEFAULT 'web'"
        )

        _add_column_if_missing(
            connection, "documents",
            "published_at",
            "TEXT"
        )

        _add_column_if_missing(
            connection, "documents",
            "accessed_at",
            "TEXT"
        )

        # Chunk metadata
        _add_column_if_missing(
            connection, "chunks",
            "chunk_index",
            "INTEGER NOT NULL DEFAULT 0"
        )
        _add_column_if_missing(
            connection,
            "artists",
            "musicbrainz_id",
            "TEXT"
        )

def seed_db():
    from ingestion.seed import seed_db as run_seed
    run_seed()