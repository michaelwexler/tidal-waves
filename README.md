# Tidal Waves

A Streamlit app that connects to both Tidal and Spotify to display and compare your favorite/followed artists and liked tracks.

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) for dependency management
- A [Tidal](https://tidal.com) account
- A [Spotify Developer app](https://developer.spotify.com/dashboard) with a configured Redirect URI

## Setup

### 1. Install dependencies

```bash
uv sync
```

### 2. Configure Spotify credentials

Create a `.env` file in the project root (use `.env.example` as a template):

```bash
cp .env.example .env  # Windows CMD woud use copy
```

Fill in your Spotify app credentials:

```
SPOTIFY_CLIENT_ID=your_client_id_here
SPOTIFY_CLIENT_SECRET=your_client_secret_here
SPOTIFY_REDIRECT_URI=http://127.0.0.1:3000
```

To get these values:
1. Go to [developer.spotify.com/dashboard](https://developer.spotify.com/dashboard)
2. Create an app (or use an existing one)
3. Add your redirect URI (e.g. `http://127.0.0.1:3000`) under **Edit Settings → Redirect URIs**
4. Copy the Client ID and Client Secret

### 3. Run the app

```bash
uv run streamlit run app.py
```

## Authentication

**Tidal:** On first run, the app will print an OAuth URL to the terminal. Visit it in your browser to authenticate. The session is saved to `tidal_session.json` for subsequent runs.

**Spotify:** On first run, a browser window will open for OAuth. The token is cached in a `.cache` file for subsequent runs.

## Features

- **Favorite Artists** tab: side-by-side comparison of Tidal and Spotify followed artists, grouped by matched, Tidal-only, and Spotify-only
- **Favorite Tracks** tab: side-by-side comparison of liked tracks (with artist and album), grouped the same way
