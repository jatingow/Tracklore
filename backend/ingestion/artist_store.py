
from database.db import get_connection


def save_artist(artist_data):
    """
    Save a MusicBrainz artist to Sonora's database.

    Uses MusicBrainz ID to identify existing artists and
    prevents duplicate records.
    """

    mbid = artist_data.get("mbid")
    name = artist_data.get("name")

    if not mbid or not name:
        raise ValueError("Artist data must contain an MBID and name.")

    slug = name.lower().strip().replace(" ", "-")

    description = artist_data.get("disambiguation") or ""

    with get_connection() as connection:
        existing = connection.execute(
            """
            SELECT id
            FROM artists
            WHERE musicbrainz_id = ?
            """,
            (mbid,),
        ).fetchone()

        if existing:
            connection.execute(
                """
                UPDATE artists
                SET name = ?,
                    description = ?
                WHERE id = ?
                """,
                (name, description, existing["id"]),
            )

            return existing["id"]

        # Check whether an artist with this name already exists.
        existing = connection.execute(
            """
            SELECT id
            FROM artists
            WHERE name = ?
            """,
            (name,),
        ).fetchone()

        if existing:
            connection.execute(
                """
                UPDATE artists
                SET musicbrainz_id = ?,
                    description = ?
                WHERE id = ?
                """,
                (mbid, description, existing["id"]),
            )

            return existing["id"]

        cursor = connection.execute(
            """
            INSERT INTO artists (
                name,
                slug,
                description,
                musicbrainz_id
            )
            VALUES (?, ?, ?, ?)
            """,
            (name, slug, description, mbid),
        )

        return cursor.lastrowid
