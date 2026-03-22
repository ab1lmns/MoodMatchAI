"""
Spotify Service — fetches real playlists by emotion via Spotify Web API.
Falls back to curated mock playlists in MOCK_MODE.
"""

import httpx
import base64
from typing import Dict, Optional

from app.config import settings, EMOTION_PLAYLIST_MAP

# Curated fallback playlists per emotion (mock mode)
MOCK_PLAYLISTS = {
    "happy": {
        "id": "37i9dQZF1DXdPec7aLTmlC",
        "name": "Happy Hits!",
        "description": "Hits to boost your mood and make you smile 😄",
        "url": "https://open.spotify.com/playlist/37i9dQZF1DXdPec7aLTmlC",
        "image": "https://i.scdn.co/image/ab67706f00000003bd0e19e810bb4b55ab164a95",
        "tracks_total": 80,
        "owner": "Spotify",
    },
    "sad": {
        "id": "37i9dQZF1DX3YSRoSdA634",
        "name": "Life Sucks",
        "description": "Sometimes you just need to feel it.",
        "url": "https://open.spotify.com/playlist/37i9dQZF1DX3YSRoSdA634",
        "image": "https://i.scdn.co/image/ab67706f00000003820bf4f55da9d9624afba508",
        "tracks_total": 50,
        "owner": "Spotify",
    },
    "angry": {
        "id": "37i9dQZF1EIgNZCaOGb0Mi",
        "name": "Rage Beats",
        "description": "Channel that energy. Let it out.",
        "url": "https://open.spotify.com/playlist/37i9dQZF1EIgNZCaOGb0Mi",
        "image": "https://i.scdn.co/image/ab67706f000000033ced0e6e7ca8823dcd0eed70",
        "tracks_total": 60,
        "owner": "Spotify",
    },
    "fear": {
        "id": "37i9dQZF1DX6VdMW310YC7",
        "name": "Dark & Stormy",
        "description": "Atmospheric sounds for uneasy minds.",
        "url": "https://open.spotify.com/playlist/37i9dQZF1DX6VdMW310YC7",
        "image": "https://i.scdn.co/image/ab67706f00000003e8e28219724c2423afa4d320",
        "tracks_total": 45,
        "owner": "Spotify",
    },
    "surprise": {
        "id": "37i9dQZF1DX4JAvHpjipBk",
        "name": "New Music Friday",
        "description": "The best new music, right when it drops.",
        "url": "https://open.spotify.com/playlist/37i9dQZF1DX4JAvHpjipBk",
        "image": "https://i.scdn.co/image/ab67706f00000003e8e28219724c2423afa4d320",
        "tracks_total": 50,
        "owner": "Spotify",
    },
    "disgust": {
        "id": "37i9dQZF1DX9GRpeH4CL0S",
        "name": "Grunge Revival",
        "description": "Raw. Unfiltered. Real.",
        "url": "https://open.spotify.com/playlist/37i9dQZF1DX9GRpeH4CL0S",
        "image": "https://i.scdn.co/image/ab67706f000000034d8a5b7d5a29ff21b02a6836",
        "tracks_total": 40,
        "owner": "Spotify",
    },
    "neutral": {
        "id": "37i9dQZF1DWWQRwui0ExPn",
        "name": "Lo-Fi Beats",
        "description": "Chill beats to relax / study to.",
        "url": "https://open.spotify.com/playlist/37i9dQZF1DWWQRwui0ExPn",
        "image": "https://i.scdn.co/image/ab67706f00000003108ead0e3564c4c3e52ae9e5",
        "tracks_total": 100,
        "owner": "Spotify",
    },
}


class SpotifyService:
    def __init__(self):
        self._token: Optional[str] = None

    async def _get_token(self) -> str:
        """Client Credentials OAuth flow."""
        credentials = f"{settings.SPOTIFY_CLIENT_ID}:{settings.SPOTIFY_CLIENT_SECRET}"
        encoded = base64.b64encode(credentials.encode()).decode()

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://accounts.spotify.com/api/token",
                headers={"Authorization": f"Basic {encoded}"},
                data={"grant_type": "client_credentials"},
            )
            resp.raise_for_status()
            self._token = resp.json()["access_token"]
            return self._token

    async def get_playlist_for_emotion(self, emotion: str) -> Dict:
        if settings.MOCK_MODE or not settings.SPOTIFY_CLIENT_ID:
            return MOCK_PLAYLISTS.get(emotion, MOCK_PLAYLISTS["neutral"])

        try:
            return await self._search_spotify(emotion)
        except Exception as e:
            print(f"[Spotify] Error: {e} — using mock playlist")
            return MOCK_PLAYLISTS.get(emotion, MOCK_PLAYLISTS["neutral"])

    async def _search_spotify(self, emotion: str) -> Dict:
        token = await self._get_token()
        query = EMOTION_PLAYLIST_MAP[emotion]["query"]

        async with httpx.AsyncClient() as client:
            resp = await client.get(
                "https://api.spotify.com/v1/search",
                headers={"Authorization": f"Bearer {token}"},
                params={"q": query, "type": "playlist", "limit": 5, "market": "US"},
            )
            resp.raise_for_status()
            items = resp.json()["playlists"]["items"]

            if not items:
                return MOCK_PLAYLISTS.get(emotion, MOCK_PLAYLISTS["neutral"])

            pl = items[0]
            return {
                "id": pl["id"],
                "name": pl["name"],
                "description": pl.get("description", ""),
                "url": pl["external_urls"]["spotify"],
                "image": pl["images"][0]["url"] if pl.get("images") else "",
                "tracks_total": pl["tracks"]["total"],
                "owner": pl["owner"]["display_name"],
            }


spotify_service = SpotifyService()
