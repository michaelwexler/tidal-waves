import tidalapi
from pathlib import Path

SESSION_FILE = Path("tidal_session.json")


def get_session() -> tidalapi.Session:
    """Return an authenticated Tidal session, loading from file or triggering OAuth."""
    session = tidalapi.Session()

    if SESSION_FILE.exists():
        try:
            session.load_session_from_file(SESSION_FILE)
            if session.check_login():
                return session
        except Exception:
            pass  # Session expired or invalid -- fall through to re-auth

    # OAuth login: prints a URL for the user to visit
    session.login_oauth_simple()
    session.save_session_to_file(SESSION_FILE)
    return session


def get_favorite_artists(session: tidalapi.Session) -> list[dict]:
    """Fetch all favorite artists, returns list of {name, id} dicts."""
    artists = session.user.favorites.artists_paginated()
    return [{"name": a.name, "id": str(a.id)} for a in artists]


def get_favorite_tracks(session: tidalapi.Session) -> list[dict]:
    """Fetch all favorite tracks, returns list of {name, artist, album} dicts."""
    tracks = session.user.favorites.tracks_paginated()
    return [
        {
            "name": t.name,
            "artist": t.artist.name,
            "album": t.album.name,
        }
        for t in tracks
    ]
