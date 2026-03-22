"""
/api/emotions — Emotion detection endpoint
Accepts: image file (JPEG/PNG) from webcam capture
Returns: detected emotion + scores
"""

import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import Dict

from app.services.emotion_service import detector

router = APIRouter()


class EmotionResponse(BaseModel):
    emotion: str
    confidence: float
    scores: Dict[str, float]
    mock: bool


@router.post("/detect", response_model=EmotionResponse)
async def detect_emotion(file: UploadFile = File(...)):
    """
    Accepts a webcam frame (image/jpeg or image/png).
    Returns detected emotion with confidence scores.
    """
    if file.content_type not in ("image/jpeg", "image/png", "image/webp"):
        raise HTTPException(status_code=400, detail="Image must be JPEG, PNG, or WebP")

    image_bytes = await file.read()
    if len(image_bytes) > 5 * 1024 * 1024:  # 5 MB max
        raise HTTPException(status_code=413, detail="Image too large (max 5MB)")

    result = detector.predict_from_bytes(image_bytes)
    return EmotionResponse(**result)
