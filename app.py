import streamlit as st
import pandas as pd
from tidal_client import get_session, get_favorite_artists, get_favorite_tracks
from spotify_client import get_spotify_client, get_followed_artists, get_liked_tracks, search_track, add_liked_track

st.set_page_config(page_title="Tidal Waves", layout="wide")
st.title("Tidal Waves")


# --- Sessions ---
@st.cache_resource
def load_tidal_session():
    return get_session()


@st.cache_resource
def load_spotify_client():
    return get_spotify_client()


session = None
sp = None

try:
    session = load_tidal_session()
    display_name = f"{session.user.first_name} {session.user.last_name}".strip() or session.user.username
    st.success(f"Tidal: Connected as **{display_name}**")
except Exception as e:
    st.error(f"Could not connect to Tidal: {e}")

try:
    sp = load_spotify_client()
    spotify_user = sp.current_user()
    st.success(f"Spotify: Connected as **{spotify_user['display_name']}**")
except Exception as e:
    st.error(f"Could not connect to Spotify: {e}")

if not session and not sp:
    st.stop()


# --- Helpers ---
def _key_artist(a: dict) -> str:
    return a["name"].lower().strip()


def _key_track(t: dict) -> str:
    return f"{t['artist'].lower().strip()} - {t['name'].lower().strip()}"


def build_artist_comparison(tidal: list[dict], spotify: list[dict]) -> pd.DataFrame:
    tidal_map = {_key_artist(a): a["name"] for a in tidal}
    spotify_map = {_key_artist(a): a["name"] for a in spotify}

    matched_keys = sorted(k for k in tidal_map if k in spotify_map)
    tidal_only_keys = sorted(k for k in tidal_map if k not in spotify_map)
    spotify_only_keys = sorted(k for k in spotify_map if k not in tidal_map)

    rows = []
    for k in matched_keys:
        rows.append({"Tidal": tidal_map[k], "Spotify": spotify_map[k], "_section": "Match"})
    for k in tidal_only_keys:
        rows.append({"Tidal": tidal_map[k], "Spotify": "", "_section": "Tidal Only"})
    for k in spotify_only_keys:
        rows.append({"Tidal": "", "Spotify": spotify_map[k], "_section": "Spotify Only"})

    return pd.DataFrame(rows)


def build_track_comparison(tidal: list[dict], spotify: list[dict]) -> pd.DataFrame:
    tidal_map = {_key_track(t): t for t in tidal}
    spotify_map = {_key_track(t): t for t in spotify}

    matched_keys = sorted(k for k in tidal_map if k in spotify_map)
    tidal_only_keys = sorted(k for k in tidal_map if k not in spotify_map)
    spotify_only_keys = sorted(k for k in spotify_map if k not in tidal_map)

    rows = []
    for k in matched_keys:
        t, s = tidal_map[k], spotify_map[k]
        rows.append({
            "Tidal Artist": t["artist"], "Tidal Track": t["name"], "Tidal Album": t["album"],
            "Spotify Artist": s["artist"], "Spotify Track": s["name"], "Spotify Album": s["album"],
            "_section": "Match",
        })
    for k in tidal_only_keys:
        t = tidal_map[k]
        rows.append({
            "Tidal Artist": t["artist"], "Tidal Track": t["name"], "Tidal Album": t["album"],
            "Spotify Artist": "", "Spotify Track": "", "Spotify Album": "",
            "_section": "Tidal Only",
        })
    for k in spotify_only_keys:
        s = spotify_map[k]
        rows.append({
            "Tidal Artist": "", "Tidal Track": "", "Tidal Album": "",
            "Spotify Artist": s["artist"], "Spotify Track": s["name"], "Spotify Album": s["album"],
            "_section": "Spotify Only",
        })

    return pd.DataFrame(rows)


def show_section_header(label: str, count: int):
    st.markdown(f"**{label}** ({count})")


# --- Tabs ---
tab_artists, tab_tracks = st.tabs(["Favorite Artists", "Favorite Tracks"])

with tab_artists:
    if st.button("Refresh", key="refresh_artists"):
        st.session_state.pop("tidal_artists", None)
        st.session_state.pop("spotify_artists", None)
        st.rerun()

    if "tidal_artists" not in st.session_state:
        if session:
            with st.spinner("Loading Tidal artists..."):
                st.session_state.tidal_artists = get_favorite_artists(session)
        else:
            st.session_state.tidal_artists = []

    if "spotify_artists" not in st.session_state:
        if sp:
            with st.spinner("Loading Spotify artists..."):
                st.session_state.spotify_artists = get_followed_artists(sp)
        else:
            st.session_state.spotify_artists = []

    df = build_artist_comparison(st.session_state.tidal_artists, st.session_state.spotify_artists)

    for section, label in [("Match", "Matched"), ("Tidal Only", "Tidal Only"), ("Spotify Only", "Spotify Only")]:
        subset = df[df["_section"] == section][["Tidal", "Spotify"]].reset_index(drop=True)
        if not subset.empty:
            show_section_header(label, len(subset))
            st.dataframe(subset, width='stretch', hide_index=True)

with tab_tracks:
    if st.button("Refresh", key="refresh_tracks"):
        st.session_state.pop("tidal_tracks", None)
        st.session_state.pop("spotify_tracks", None)
        st.session_state.pop("track_search_results", None)
        st.session_state.pop("tracks_added", None)
        st.rerun()

    if "tidal_tracks" not in st.session_state:
        if session:
            with st.spinner("Loading Tidal tracks..."):
                st.session_state.tidal_tracks = get_favorite_tracks(session)
        else:
            st.session_state.tidal_tracks = []

    if "spotify_tracks" not in st.session_state:
        if sp:
            with st.spinner("Loading Spotify tracks..."):
                st.session_state.spotify_tracks = get_liked_tracks(sp)
        else:
            st.session_state.spotify_tracks = []

    df = build_track_comparison(st.session_state.tidal_tracks, st.session_state.spotify_tracks)

    # Matched and Spotify Only — standard table display
    for section, label in [("Match", "Matched"), ("Spotify Only", "Spotify Only")]:
        cols = ["Tidal Artist", "Tidal Track", "Tidal Album", "Spotify Artist", "Spotify Track", "Spotify Album"]
        subset = df[df["_section"] == section][cols].reset_index(drop=True)
        if not subset.empty:
            show_section_header(label, len(subset))
            st.dataframe(subset, width='stretch', hide_index=True)

    # Tidal Only — search Spotify and show Add buttons
    tidal_only = df[df["_section"] == "Tidal Only"].reset_index(drop=True)
    if not tidal_only.empty:
        show_section_header("Tidal Only", len(tidal_only))

        if "track_search_results" not in st.session_state:
            st.session_state.track_search_results = {}
        if "tracks_added" not in st.session_state:
            st.session_state.tracks_added = set()

        header = st.columns([2, 2, 2, 3, 1])
        for col, label in zip(header, ["Artist", "Track", "Album", "Spotify Match", ""]):
            col.markdown(f"**{label}**")
        st.divider()

        for _, row in tidal_only.iterrows():
            track = {"artist": row["Tidal Artist"], "name": row["Tidal Track"], "album": row["Tidal Album"]}
            key = _key_track(track)

            if key not in st.session_state.track_search_results:
                if sp:
                    st.session_state.track_search_results[key] = search_track(sp, track["artist"], track["name"])
                else:
                    st.session_state.track_search_results[key] = None

            match = st.session_state.track_search_results[key]
            cols = st.columns([2, 2, 2, 3, 1])
            cols[0].write(track["artist"])
            cols[1].write(track["name"])
            cols[2].write(track["album"])

            if match:
                cols[3].markdown(f"[{match['artist']} — {match['name']} ({match['album']})]({match['url']})")
                if key in st.session_state.tracks_added:
                    cols[4].write("✓ Added")
                elif cols[4].button("Add", key=f"add_{key}"):
                    add_liked_track(sp, match["id"])
                    st.session_state.tracks_added.add(key)
                    st.rerun()
            else:
                cols[3].write("No match found")
