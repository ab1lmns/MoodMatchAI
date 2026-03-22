"""
Configuration — loaded from environment variables / .env
"""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # App
    APP_ENV: str = "development"
    MOCK_MODE: bool = True  # True = skip real ML model & Spotify

    # Spotify
    SPOTIFY_CLIENT_ID: str = ""
    SPOTIFY_CLIENT_SECRET: str = ""
    YOUTUBE_API_KEY: str = ""
    # Groq
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama3-70b-8192"

    # ML Model
    MODEL_PATH: str = "app/ml/weights/efficientnet_fer2013.pth"
    CONFIDENCE_THRESHOLD: float = 0.45

    # YouTube
    YOUTUBE_API_KEY: str = ""

    # Database
    DATABASE_URL: str = "sqlite:///./mood_matcher.db"

    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()


# Emotion → Spotify search query mapping
EMOTION_PLAYLIST_MAP = {
    "happy":    {"query": "happy upbeat pop", "energy": "high",   "valence": "high",  "color": "#FFD93D"},
    "sad":      {"query": "sad melancholic indie", "energy": "low",  "valence": "low",   "color": "#6C9BCF"},
    "angry":    {"query": "intense metal rock aggressive", "energy": "very_high", "valence": "low", "color": "#FF4D4D"},
    "fear":     {"query": "ambient dark atmospheric", "energy": "medium", "valence": "low", "color": "#9B59B6"},
    "surprise": {"query": "electro pop energetic unexpected", "energy": "high", "valence": "medium", "color": "#FF8C42"},
    "disgust":  {"query": "grunge alternative raw", "energy": "high", "valence": "low", "color": "#27AE60"},
    "neutral":  {"query": "lo-fi chill study focus", "energy": "low", "valence": "medium", "color": "#95A5A6"},
}
