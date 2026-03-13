import os
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv

load_dotenv()

SCOPES = "user-follow-read user-library-read user-library-modify"


def get_spotify_client() -> spotipy.Spotify:
    """Return an authenticated Spotify client using OAuth."""
    return spotipy.Spotify(
        auth_manager=SpotifyOAuth(
            client_id=os.environ["SPOTIFY_CLIENT_ID"],
            client_secret=os.environ["SPOTIFY_CLIENT_SECRET"],
            redirect_uri=os.environ.get("SPOTIFY_REDIRECT_URI", "http://127.0.0.1:3000"),
            scope=SCOPES,
        )
    )


def get_followed_artists(sp: spotipy.Spotify) -> list[dict]:
    """Fetch all followed artists, returns list of {name, id} dicts."""
    artists = []
    after = None
    while True:
        result = sp.current_user_followed_artists(limit=50, after=after)
        page = result["artists"]
        for a in page["items"]:
            artists.append({"name": a["name"], "id": a["id"]})
        after = page["cursors"].get("after") if page.get("cursors") else None
        if not after or not page.get("next"):
            break
    return artists


def search_track(sp: spotipy.Spotify, artist: str, name: str) -> dict | None:
    """Search Spotify for a track by artist and name. Returns match dict or None."""
    result = sp.search(q=f"artist:{artist} track:{name}", type="track", limit=1)
    items = result["tracks"]["items"]
    if not items:
        return None
    t = items[0]
    return {
        "id": t["id"],
        "name": t["name"],
        "artist": t["artists"][0]["name"] if t["artists"] else "",
        "album": t["album"]["name"],
        "url": t["external_urls"]["spotify"],
    }


def add_liked_track(sp: spotipy.Spotify, track_id: str) -> None:
    """Add a track to the current user's Spotify liked tracks."""
    sp.current_user_saved_tracks_add([track_id])


def get_liked_tracks(sp: spotipy.Spotify) -> list[dict]:
    """Fetch all liked/saved tracks, returns list of {name, artist, album} dicts."""
    tracks = []
    offset = 0
    while True:
        result = sp.current_user_saved_tracks(limit=50, offset=offset)
        items = result["items"]
        for item in items:
            t = item["track"]
            tracks.append({
                "name": t["name"],
                "artist": t["artists"][0]["name"] if t["artists"] else "",
                "album": t["album"]["name"],
            })
        offset += len(items)
        if not result.get("next"):
            break
    return tracks
