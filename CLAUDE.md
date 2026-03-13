# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Tidal Waves is a Streamlit web app that connects to the TIDAL music service via OAuth and displays a user's favorite artists and tracks.

## Commands

```bash
# Install dependencies
uv sync

# Run the Streamlit app
uv run streamlit run app.py

# Run main.py entry point
uv run main.py
```

## Architecture

- **`tidal_client.py`** — All TIDAL API interactions. Handles OAuth session management (persisted to `tidal_session.json`) and data fetching. First run triggers an OAuth flow via printed URL; subsequent runs load from the session file.
- **`app.py`** — Streamlit UI. Calls `tidal_client` functions and renders results. Session is cached with `@st.cache_resource`.
- **`main.py`** — Minimal CLI entry point (currently a placeholder).

## Spotify Setup

Requires a Spotify Developer app at [developer.spotify.com](https://developer.spotify.com). Set these env vars before running:

```
SPOTIFY_CLIENT_ID=...
SPOTIFY_CLIENT_SECRET=...
SPOTIFY_REDIRECT_URI=http://localhost:3000   # must match app's Redirect URI setting
```

Spotipy caches the OAuth token in a `.cache` file in the working directory.

## Auth Flow

On first run (or when `tidal_session.json` is missing/expired), `get_session()` calls `session.login_oauth_simple()`, which prints a URL for the user to visit in a browser. The session is then saved to `tidal_session.json` for reuse. This file should not be committed.
