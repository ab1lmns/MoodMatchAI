"""
Groq Service — generates personalized music mood explanations via LLaMA 3.
Falls back to templated messages in mock mode.
"""

import httpx
import random
from typing import Dict

from app.config import settings

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

# Template fallbacks when Groq API is not configured
MOCK_MESSAGES = {
    "happy": [
        "Your bright smile and joyful energy called for something equally electric! These upbeat tracks mirror the dopamine rush written all over your face — pure, unfiltered joy deserves a soundtrack that keeps it going.",
        "Joy is contagious, and so is great music. Your expression is practically glowing, so I matched you with tracks that celebrate exactly that feeling — high energy, warm melodies, and pure good vibes.",
    ],
    "sad": [
        "Sometimes the most healing thing is music that truly understands you. These melancholic, introspective tracks won't pretend everything is fine — they'll sit with you in the feeling and gently remind you you're not alone.",
        "Your expression carries a quiet weight. Instead of forcing cheer, this playlist leans into the beauty of sadness — because some emotions deserve to be felt fully before they can pass.",
    ],
    "angry": [
        "That fire in your eyes needed a match. These high-intensity tracks give your frustration somewhere powerful to go — because sometimes you need music that doesn't ask you to calm down, just to channel it.",
        "Raw, unfiltered energy like yours deserves a soundtrack that keeps up. These aggressive beats and distorted guitars validate exactly what you're feeling without asking you to suppress it.",
    ],
    "fear": [
        "When anxiety creeps in, sometimes silence makes it worse. These atmospheric, ambient tracks create a sonic shelter — something steady and enveloping to quiet the nervous system and remind you: you're safe.",
        "Your expression signals a need for calm. This dark, ambient playlist wraps around you like a sound cocoon — not cheerful, not loud, just steady and present. A musical anchor.",
    ],
    "surprise": [
        "That look of wonder is begging to be matched with something unexpected! These eclectic, energy-shifting tracks mirror the unpredictable excitement on your face — because surprise deserves music that keeps you guessing.",
        "You look like someone who just discovered something amazing — so I found a playlist with that same 'what comes next?' energy. Expect the unexpected, just like your current mood.",
    ],
    "disgust": [
        "There's something raw and authentic about your expression that called for music with equal honesty. No polished pop here — these tracks have an edge that matches your current unfiltered state.",
        "When everything feels a bit off, you need music that doesn't pretend otherwise. This grungy, alternative playlist embraces imperfection and turns it into art — just like the best bad moods do.",
    ],
    "neutral": [
        "Your calm, balanced state is actually the perfect condition for deep listening. This lo-fi playlist won't disrupt your equilibrium — it'll slide seamlessly into your mental background, enhancing focus without demanding attention.",
        "Neutral doesn't mean empty — it means open. This chill, ambient collection gives your clear headspace a gentle soundtrack. Perfect for thinking, creating, or just existing without pressure.",
    ],
}


class GroqService:
    async def generate_description(self, emotion: str, playlist_name: str, confidence: float) -> str:
        if settings.MOCK_MODE or not settings.GROQ_API_KEY:
            return random.choice(MOCK_MESSAGES.get(emotion, MOCK_MESSAGES["neutral"]))

        try:
            return await self._call_groq(emotion, playlist_name, confidence)
        except Exception as e:
            print(f"[Groq] Error: {e} — using template")
            return random.choice(MOCK_MESSAGES.get(emotion, MOCK_MESSAGES["neutral"]))

    async def _call_groq(self, emotion: str, playlist_name: str, confidence: float) -> str:
        prompt = f"""You are a music therapist and emotional intelligence expert.

A user's facial expression was analyzed and detected as: **{emotion}** (confidence: {confidence:.0%}).
The system selected the playlist: **"{playlist_name}"**

Write a warm, insightful 2-3 sentence explanation of WHY this playlist matches their current emotional state.
Be specific about the emotional-musical connection. Use second person ("you", "your").
Avoid generic phrases. Sound genuinely empathetic and knowledgeable.
Do not include any markdown formatting or headers — plain text only."""

        headers = {
            "Authorization": f"Bearer {settings.GROQ_API_KEY}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": settings.GROQ_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 200,
            "temperature": 0.8,
        }

        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(GROQ_API_URL, headers=headers, json=payload)
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"].strip()


groq_service = GroqService()
