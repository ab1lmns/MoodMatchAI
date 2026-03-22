"""
/api/playlists — Full mood-to-music pipeline
Emotion → YouTube + Groq → saves session
"""

import uuid
from fastapi import APIRouter, UploadFile, File, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Dict

from app.services.emotion_service import detector
from app.services.youtube_service import youtube_service
from app.services.groq_service import groq_service
from app.database import get_db, MoodSession
from app.config import EMOTION_PLAYLIST_MAP

router = APIRouter()


class VideoInfo(BaseModel):
    id: str
    title: str
    channel: str


class MoodMatchResponse(BaseModel):
    session_id: str
    emotion: str
    confidence: float
    scores: Dict[str, float]
    color: str
    video: VideoInfo
    groq_message: str
    mock: bool


@router.post("/match", response_model=MoodMatchResponse)
async def match_mood_to_playlist(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    image_bytes = await file.read()
    session_id = str(uuid.uuid4())

    # Эмоция
    emotion_result = detector.predict_from_bytes(image_bytes)
    emotion = emotion_result["emotion"]
    confidence = emotion_result["confidence"]

    # YouTube видео
    video_data = await youtube_service.get_playlist_for_emotion(emotion)

    # Groq объяснение
    groq_message = await groq_service.generate_description(
        emotion, video_data["title"], confidence
    )

    # Сохраняем сессию
    session = MoodSession(
        session_id=session_id,
        emotion=emotion,
        confidence=confidence,
        all_scores=emotion_result["scores"],
        playlist_id=video_data["id"],
        playlist_name=video_data["title"],
        playlist_url=f"https://youtube.com/watch?v={video_data['id']}",
        groq_message=groq_message,
    )
    db.add(session)
    db.commit()

    return MoodMatchResponse(
        session_id=session_id,
        emotion=emotion,
        confidence=confidence,
        scores=emotion_result["scores"],
        color=EMOTION_PLAYLIST_MAP[emotion]["color"],
        video=VideoInfo(**video_data),
        groq_message=groq_message,
        mock=emotion_result["mock"],
    )