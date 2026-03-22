"""
AI Music Mood Matcher — FastAPI Backend
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.database import engine, Base
from app.api import emotions, playlists, sessions
from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables
    Base.metadata.create_all(bind=engine)
    yield
    # Shutdown: cleanup


app = FastAPI(
    title="AI Music Mood Matcher",
    description="Emotion-aware music recommendation system using EfficientNet-B0 + Spotify API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(emotions.router, prefix="/api/emotions", tags=["Emotions"])
app.include_router(playlists.router, prefix="/api/playlists", tags=["Playlists"])
app.include_router(sessions.router, prefix="/api/sessions", tags=["Sessions"])


@app.get("/health")
async def health_check():
    return {"status": "ok", "version": "1.0.0"}
