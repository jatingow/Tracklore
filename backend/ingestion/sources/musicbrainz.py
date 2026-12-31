
import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://musicbrainz.org/ws/2"
USER_AGENT = "Sonora/0.1.0"


class MusicBrainzError(Exception):
    """Raised when a MusicBrainz API request fails."""


def _get_headers():
    contact = os.getenv("SONORA_CONTACT")

    if not contact:
        raise MusicBrainzError(
            "SONORA_CONTACT is missing. Add your email or project URL "
            "to backend/.env."
        )

    return {
        "User-Agent": f"{USER_AGENT} ({contact})",
        "Accept": "application/json",
    }


def _request(endpoint, params):
    url = f"{BASE_URL}/{endpoint}?{urlencode(params)}"
    request = Request(url, headers=_get_headers())

    try:
        with urlopen(request, timeout=15) as response:
            return json.loads(response.read().decode("utf-8"))

    except HTTPError as error:
        raise MusicBrainzError(
            f"MusicBrainz returned HTTP {error.code}"
        ) from error

    except URLError as error:
        raise MusicBrainzError(
            f"Could not connect to MusicBrainz: {error.reason}"
        ) from error

    except TimeoutError as error:
        raise MusicBrainzError("MusicBrainz request timed out.") from error


def _normalize_artist(artist):
    """Convert MusicBrainz artist data into Sonora's format."""

    life_span = artist.get("life-span") or {}
    area = artist.get("area") or {}

    return {
        "mbid": artist.get("id"),
        "name": artist.get("name"),
        "sort_name": artist.get("sort-name"),
        "type": artist.get("type"),
        "country": artist.get("country"),
        "area": area.get("name"),
        "begin_date": life_span.get("begin"),
        "end_date": life_span.get("end"),
        "ended": life_span.get("ended", False),
        "disambiguation": artist.get("disambiguation"),
        "score": artist.get("score"),
        "source": "MusicBrainz",
        "source_url": (
            f"https://musicbrainz.org/artist/{artist['id']}"
            if artist.get("id")
            else None
        ),
    }


def search_artists(name, limit=5):
    """
    Search MusicBrainz for artists.

    Returns a list of normalized artist dictionaries.
    """

    if not name or not name.strip():
        raise ValueError("Artist name cannot be empty.")

    limit = max(1, min(limit, 100))

    data = _request(
        "artist",
        {
            "query": f'artist:"{name.strip()}"',
            "fmt": "json",
            "limit": limit,
        },
    )

    return [
        _normalize_artist(artist)
        for artist in data.get("artists", [])
    ]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Usage: python -m ingestion.sources.musicbrainz "Artist Name"')
        raise SystemExit(1)

    artist_name = " ".join(sys.argv[1:])

    try:
        results = search_artists(artist_name)

        if not results:
            print("No matching artists found.")
        else:
            print(json.dumps(results, indent=2, ensure_ascii=False))

    except (MusicBrainzError, ValueError) as error:
        print(f"Error: {error}")
        raise SystemExit(1)


def get_artist(mbid):
    """
    Fetch a specific artist using their MusicBrainz ID.
    """

    if not mbid:
        raise ValueError("MusicBrainz ID cannot be empty.")

    data = _request(
        f"artist/{mbid}",
        {
            "fmt": "json",
        },
    )

    return _normalize_artist(data)


def get_artist_release_groups(mbid, limit=100, offset=0):
    """
    Fetch an artist's release groups (albums, EPs, singles).

    Uses pagination because an artist may have more than
    100 release groups.
    """

    if not mbid:
        raise ValueError("MusicBrainz ID cannot be empty.")

    limit = max(1, min(limit, 100))
    offset = max(0, offset)

    data = _request(
        "release-group",
        {
            "artist": mbid,
            "fmt": "json",
            "limit": limit,
            "offset": offset,
        },
    )

    release_groups = []

    for item in data.get("release-groups", []):
        release_groups.append({
            "mbid": item.get("id"),
            "title": item.get("title"),
            "first_release_date": item.get("first-release-date"),
            "primary_type": item.get("primary-type"),
            "secondary_types": item.get("secondary-types", []),
            "source": "MusicBrainz",
            "source_url": (
                f"https://musicbrainz.org/release-group/{item['id']}"
                if item.get("id")
                else None
            ),
        })

    return {
        "count": data.get("release-group-count", len(release_groups)),
        "offset": offset,
        "results": release_groups,
    }
