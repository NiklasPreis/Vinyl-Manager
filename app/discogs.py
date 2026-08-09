import os

import requests

DISCOGS_API_BASE = "https://api.discogs.com"
USER_AGENT = "VinylSammlung/1.0 +https://github.com/"


def is_configured() -> bool:
    return bool(os.environ.get("DISCOGS_TOKEN"))


def _headers():
    token = os.environ.get("DISCOGS_TOKEN", "")
    return {
        "User-Agent": USER_AGENT,
        "Authorization": f"Discogs token={token}",
    }


def search_releases(query: str, per_page: int = 15):
    """Sucht Releases über die Discogs-API und gibt eine vereinfachte Trefferliste zurück."""
    if not is_configured():
        raise RuntimeError("DISCOGS_TOKEN ist nicht konfiguriert")

    response = requests.get(
        f"{DISCOGS_API_BASE}/database/search",
        params={"q": query, "type": "release", "per_page": per_page},
        headers=_headers(),
        timeout=10,
    )
    response.raise_for_status()
    data = response.json()

    results = []
    for item in data.get("results", []):
        results.append(
            {
                "discogs_id": item.get("id"),
                "title": item.get("title"),
                "year": item.get("year"),
                "thumb": item.get("thumb") or item.get("cover_image"),
                "format": ", ".join(item.get("format", []) or []),
                "label": ", ".join(item.get("label", []) or []),
                "genre": ", ".join(item.get("genre", []) or []),
                "style": ", ".join(item.get("style", []) or []),
                "catno": item.get("catno"),
            }
        )
    return results


def get_release(discogs_id):
    """Lädt die Detailinformationen zu einem Release."""
    if not is_configured():
        raise RuntimeError("DISCOGS_TOKEN ist nicht konfiguriert")

    response = requests.get(
        f"{DISCOGS_API_BASE}/releases/{discogs_id}",
        headers=_headers(),
        timeout=10,
    )
    response.raise_for_status()
    data = response.json()

    artists = data.get("artists") or []
    artist_name = ", ".join(a.get("name", "") for a in artists) if artists else ""

    tracklist_lines = []
    for track in data.get("tracklist", []) or []:
        position = track.get("position", "")
        title = track.get("title", "")
        duration = track.get("duration", "")
        line = f"{position}\t{title}"
        if duration:
            line += f"\t({duration})"
        tracklist_lines.append(line)

    labels = data.get("labels") or []
    label_name = labels[0].get("name", "") if labels else ""
    catno = labels[0].get("catno", "") if labels else ""

    images = data.get("images") or []
    cover_url = images[0].get("uri") if images else data.get("thumb", "")

    return {
        "discogs_id": data.get("id"),
        "artist": artist_name,
        "title": data.get("title", ""),
        "year": data.get("year"),
        "format": ", ".join(f.get("name", "") for f in (data.get("formats") or [])),
        "genre": ", ".join(data.get("genres") or []),
        "style": ", ".join(data.get("styles") or []),
        "label": label_name,
        "catalog_number": catno,
        "cover_url": cover_url,
        "tracklist": "\n".join(tracklist_lines),
    }
