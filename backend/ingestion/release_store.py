
import json

from database.db import get_connection


def save_release_groups(artist_id, release_groups):
    """
    Save MusicBrainz release groups for an existing Sonora artist.

    Existing release groups are updated using their MusicBrainz ID.
    """

    saved_count = 0

    with get_connection() as connection:
        artist = connection.execute(
            "SELECT id FROM artists WHERE id = ?",
            (artist_id,),
        ).fetchone()

        if not artist:
            raise ValueError(f"Artist ID {artist_id} does not exist.")

        for release in release_groups:
            mbid = release.get("mbid")
            title = release.get("title")

            if not mbid or not title:
                continue

            connection.execute(
                """
                INSERT INTO release_groups (
                    artist_id,
                    musicbrainz_id,
                    title,
                    first_release_date,
                    primary_type,
                    secondary_types_json,
                    source,
                    source_url
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)

                ON CONFLICT(musicbrainz_id)
                DO UPDATE SET
                    artist_id = excluded.artist_id,
                    title = excluded.title,
                    first_release_date = excluded.first_release_date,
                    primary_type = excluded.primary_type,
                    secondary_types_json = excluded.secondary_types_json,
                    source = excluded.source,
                    source_url = excluded.source_url
                """,
                (
                    artist_id,
                    mbid,
                    title,
                    release.get("first_release_date"),
                    release.get("primary_type"),
                    json.dumps(release.get("secondary_types", [])),
                    release.get("source", "MusicBrainz"),
                    release.get("source_url"),
                ),
            )

            saved_count += 1

    return saved_count
