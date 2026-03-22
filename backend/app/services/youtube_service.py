"""
YouTube Service — популярные треки по эмоции
"""

import httpx
import random
from typing import Dict, List
from app.config import settings

# Популярные запросы по эмоциям — конкретные исполнители и треки
EMOTION_QUERIES = {
    "happy": [
        "Pharrell Williams Happy official",
        "Dua Lipa Levitating official video",
        "Justin Timberlake Can't Stop the Feeling official",
        "Katy Perry Roar official",
        "Bruno Mars Uptown Funk official",
    ],
    "sad": [
        "Lewis Capaldi Someone You Loved official",
        "Billie Eilish when the party's over official",
        "Adele Someone Like You official",
        "The Weeknd Call Out My Name official",
        "Ed Sheeran The A Team official",
    ],
    "angry": [
        "Linkin Park In The End official",
        "Eminem Lose Yourself official",
        "System of a Down Chop Suey official",
        "Rage Against the Machine Killing in the Name official",
        "Slipknot Psychosocial official",
    ],
    "fear": [
        "Billie Eilish bury a friend official",
        "Radiohead Creep official",
        "Nine Inch Nails Hurt official",
        "Portishead Glory Box official",
        "Massive Attack Teardrop official",
    ],
    "surprise": [
        "David Bowie Heroes official",
        "Queen Bohemian Rhapsody official",
        "Daft Punk Get Lucky official",
        "The Killers Mr Brightside official",
        "Arctic Monkeys Do I Wanna Know official",
    ],
    "disgust": [
        "Nirvana Smells Like Teen Spirit official",
        "Green Day Basket Case official",
        "Foo Fighters Best of You official",
        "Pearl Jam Alive official",
        "Soundgarden Black Hole Sun official",
    ],
    "neutral": [
        "Lofi Girl lofi hip hop radio beats to relax",
        "Chillhop Music cafe lofi beats",
        "The xx On Hold official",
        "Bon Iver Skinny Love official",
        "Nils Frahm Says official",
    ],
}

# Мок видео на случай если API не работает
MOCK_VIDEOS = {
    "happy":    {"id": "ZbZSe6N_BXs", "title": "Pharrell Williams - Happy", "channel": "Pharrell Williams", "thumbnail": "https://i.ytimg.com/vi/ZbZSe6N_BXs/mqdefault.jpg"},
    "sad":      {"id": "bwmSjveL3Lc", "title": "Lewis Capaldi - Someone You Loved", "channel": "Lewis Capaldi", "thumbnail": "https://i.ytimg.com/vi/bwmSjveL3Lc/mqdefault.jpg"},
    "angry":    {"id": "eVTXPUF4Oz4", "title": "Linkin Park - In The End", "channel": "Linkin Park", "thumbnail": "https://i.ytimg.com/vi/eVTXPUF4Oz4/mqdefault.jpg"},
    "fear":     {"id": "25OJ7yFdNl0", "title": "Billie Eilish - bury a friend", "channel": "Billie Eilish", "thumbnail": "https://i.ytimg.com/vi/25OJ7yFdNl0/mqdefault.jpg"},
    "surprise": {"id": "dQw4w9WgXcQ", "title": "Queen - Bohemian Rhapsody", "channel": "Queen Official", "thumbnail": "https://i.ytimg.com/vi/dQw4w9WgXcQ/mqdefault.jpg"},
    "disgust":  {"id": "hTWKbfoikeg", "title": "Nirvana - Smells Like Teen Spirit", "channel": "Nirvana", "thumbnail": "https://i.ytimg.com/vi/hTWKbfoikeg/mqdefault.jpg"},
    "neutral":  {"id": "jfKfPfyJRdk", "title": "Lofi Hip Hop Radio", "channel": "Lofi Girl", "thumbnail": "https://i.ytimg.com/vi/jfKfPfyJRdk/mqdefault.jpg"},
}


class YouTubeService:
    async def get_playlist_for_emotion(self, emotion: str) -> Dict:
        if not settings.YOUTUBE_API_KEY:
            return MOCK_VIDEOS.get(emotion, MOCK_VIDEOS["neutral"])

        try:
            return await self._search_youtube(emotion)
        except Exception as e:
            print(f"[YouTube] Error: {e} — using mock")
            return MOCK_VIDEOS.get(emotion, MOCK_VIDEOS["neutral"])

    async def _search_youtube(self, emotion: str) -> Dict:
        queries = EMOTION_QUERIES.get(emotion, EMOTION_QUERIES["neutral"])
        query = random.choice(queries)  # рандомим чтобы каждый раз разный трек

        async with httpx.AsyncClient() as client:
            resp = await client.get(
                "https://www.googleapis.com/youtube/v3/search",
                params={
                    "part": "snippet",
                    "q": query,
                    "type": "video",
                    "maxResults": 5,
                    "videoCategoryId": "10",
                    "videoEmbeddable": "true",
                    "videoDefinition": "high",
                    "key": settings.YOUTUBE_API_KEY,
                },
                timeout=10.0,
            )
            resp.raise_for_status()
            items = resp.json().get("items", [])

            if not items:
                return MOCK_VIDEOS.get(emotion, MOCK_VIDEOS["neutral"])

            video = items[0]
            vid_id = video["id"]["videoId"]
            return {
                "id": vid_id,
                "title": video["snippet"]["title"],
                "channel": video["snippet"]["channelTitle"],
                "thumbnail": f"https://i.ytimg.com/vi/{vid_id}/mqdefault.jpg",
            }


youtube_service = YouTubeService()