"""
Database configuration — SQLite + SQLAlchemy
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

from app.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False},  # SQLite only
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# --- Models ---

class MoodSession(Base):
    __tablename__ = "mood_sessions"

    id            = Column(Integer, primary_key=True, index=True)
    session_id    = Column(String, unique=True, index=True)
    emotion       = Column(String, nullable=False)
    confidence    = Column(Float, nullable=False)
    all_scores    = Column(JSON)               # {emotion: score, ...}
    playlist_id   = Column(String)             # Spotify playlist ID
    playlist_name = Column(String)
    playlist_url  = Column(String)
    groq_message  = Column(String)             # AI-generated description
    image_path    = Column(String, nullable=True)
    created_at    = Column(DateTime, default=datetime.utcnow)


# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
