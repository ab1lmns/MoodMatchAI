"""
/api/sessions — Session history CRUD
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from app.database import get_db, MoodSession

router = APIRouter()


class SessionOut(BaseModel):
    session_id: str
    emotion: str
    confidence: float
    playlist_name: Optional[str]
    playlist_url: Optional[str]
    groq_message: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


@router.get("/", response_model=List[SessionOut])
def get_sessions(limit: int = 20, skip: int = 0, db: Session = Depends(get_db)):
    """Return recent mood sessions, newest first."""
    return (
        db.query(MoodSession)
        .order_by(MoodSession.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get("/{session_id}", response_model=SessionOut)
def get_session(session_id: str, db: Session = Depends(get_db)):
    session = db.query(MoodSession).filter(MoodSession.session_id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.delete("/{session_id}")
def delete_session(session_id: str, db: Session = Depends(get_db)):
    session = db.query(MoodSession).filter(MoodSession.session_id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    db.delete(session)
    db.commit()
    return {"deleted": session_id}


@router.get("/stats/summary")
def get_stats(db: Session = Depends(get_db)):
    """Emotion distribution across all sessions."""
    sessions = db.query(MoodSession).all()
    if not sessions:
        return {"total": 0, "emotions": {}}

    emotion_counts = {}
    for s in sessions:
        emotion_counts[s.emotion] = emotion_counts.get(s.emotion, 0) + 1

    return {
        "total": len(sessions),
        "emotions": emotion_counts,
        "most_common": max(emotion_counts, key=emotion_counts.get),
    }
