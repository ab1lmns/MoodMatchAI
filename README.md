# AI Music Mood Matcher 🎵

> **Emotion-aware music curation via real-time facial expression analysis**
>
> EfficientNet-B0 trained on FER2013 · Spotify Web API · Groq LLaMA 3 · FastAPI · React

---

## Overview

AI Music Mood Matcher is a full-stack ML application that analyses a user's emotional state through their webcam in real time and automatically curates a Spotify playlist matched to their current mood — accompanied by an AI-generated explanation of the emotional-musical connection.

The system performs inference at ~1.5 FPS via a fine-tuned **EfficientNet-B0** classifier, then routes the detected emotion through a **Spotify search pipeline** and a **Groq LLaMA 3** generation step to produce both a playlist recommendation and a personalized description.

```
Webcam frame → EfficientNet-B0 → Emotion (7 classes)
                                       ↓
                              Spotify Web API → Playlist
                                       ↓
                               Groq LLaMA 3 → Explanation
                                       ↓
                               SQLite → Session history
```

---

## Emotions Supported

| Emotion   | Emoji | Spotify Genre Mapping              | UI Color  |
|-----------|-------|------------------------------------|-----------|
| happy     | 😄    | happy upbeat pop                   | `#FFD93D` |
| sad       | 😢    | sad melancholic indie               | `#6C9BCF` |
| angry     | 😠    | intense metal rock aggressive      | `#FF4D4D` |
| fear      | 😨    | ambient dark atmospheric           | `#9B59B6` |
| surprise  | 😮    | electro pop energetic unexpected   | `#FF8C42` |
| disgust   | 🤢    | grunge alternative raw             | `#27AE60` |
| neutral   | 😐    | lo-fi chill study focus            | `#95A5A6` |

---

## Tech Stack

| Layer      | Technology                              |
|------------|-----------------------------------------|
| ML Model   | EfficientNet-B0 (torchvision), FER2013  |
| Backend    | Python 3.11, FastAPI, SQLAlchemy        |
| Database   | SQLite (dev), PostgreSQL-ready          |
| AI Gen     | Groq API — LLaMA 3 70B                  |
| Music API  | Spotify Web API (Client Credentials)    |
| Frontend   | React 18, Vite, Zustand, Framer Motion  |
| CV         | OpenCV (webcam capture), Pillow         |

---

## Project Structure

```
ai-music-mood-matcher/
│
├── backend/
│   ├── app/
│   │   ├── main.py               # FastAPI app entry
│   │   ├── config.py             # Settings (env vars, emotion→playlist map)
│   │   ├── database.py           # SQLAlchemy models + session factory
│   │   ├── api/
│   │   │   ├── emotions.py       # POST /api/emotions/detect
│   │   │   ├── playlists.py      # POST /api/playlists/match (full pipeline)
│   │   │   └── sessions.py       # GET/DELETE /api/sessions
│   │   ├── services/
│   │   │   ├── emotion_service.py  # EfficientNet inference + mock
│   │   │   ├── spotify_service.py  # Spotify Client Credentials + mock
│   │   │   └── groq_service.py     # Groq LLM + templated fallback
│   │   └── ml/
│   │       └── weights/            # Place .pth file here
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Header.jsx / .css
│   │   │   ├── CameraView.jsx / .css   # Webcam + live emotion polling
│   │   │   ├── EmotionMeter.jsx / .css # Animated probability bars
│   │   │   ├── ResultCard.jsx / .css   # Playlist + Groq explanation
│   │   │   └── HistoryPanel.jsx / .css # Session history + stats
│   │   ├── hooks/
│   │   │   └── useCamera.js       # getUserMedia, captureFrame
│   │   ├── services/
│   │   │   └── api.js             # Axios API layer
│   │   ├── store/
│   │   │   └── index.js           # Zustand global state
│   │   ├── App.jsx / .css
│   │   ├── main.jsx
│   │   └── index.css
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── notebooks/
│   └── train_efficientnet_fer2013.py  # Google Colab training script
│
└── README.md
```

---

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- (Optional) Spotify Developer account
- (Optional) Groq API key

### 1. Clone & setup backend

```bash
git clone https://github.com/yourusername/ai-music-mood-matcher
cd ai-music-mood-matcher/backend

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env            # Edit with your API keys
```

### 2. Run backend (Mock Mode — no model needed)

```bash
# Default: MOCK_MODE=True in .env
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### 3. Run frontend

```bash
cd ../frontend
npm install
npm run dev
```

App: http://localhost:5173

---

## API Endpoints

### Emotion Detection
```
POST /api/emotions/detect
Content-Type: multipart/form-data
Body: file (image/jpeg or image/png)

Response: {
  "emotion": "happy",
  "confidence": 0.82,
  "scores": {"happy": 0.82, "sad": 0.04, ...},
  "mock": true
}
```

### Full Mood Match Pipeline
```
POST /api/playlists/match
Content-Type: multipart/form-data
Body: file (image/jpeg)

Response: {
  "session_id": "uuid",
  "emotion": "happy",
  "confidence": 0.82,
  "scores": {...},
  "color": "#FFD93D",
  "playlist": {
    "id": "...",
    "name": "Happy Hits!",
    "url": "https://open.spotify.com/...",
    "image": "...",
    "tracks_total": 80,
    "owner": "Spotify"
  },
  "groq_message": "Your bright smile called for something electric...",
  "mock": true
}
```

### Session History
```
GET  /api/sessions/?limit=20     # List sessions (newest first)
GET  /api/sessions/{id}          # Get session by ID
DELETE /api/sessions/{id}        # Delete session
GET  /api/sessions/stats/summary # Emotion distribution stats
```

---

## ML Model — EfficientNet-B0 on FER2013

### Dataset
[FER2013](https://www.kaggle.com/datasets/msambare/fer2013) — 35,887 48×48 grayscale facial images across 7 emotion classes.

| Split | Samples |
|-------|---------|
| Train | 28,709  |
| Test  | 7,178   |

**Known class imbalance:** disgust (547) is severely underrepresented vs. happy (8,989). Handled via label smoothing (0.1).

### Architecture

```
ImageNet pretrained EfficientNet-B0
  └── MBConv blocks (frozen in Phase 1)
  └── Global Average Pooling
  └── Dropout(0.4) [custom]
  └── Linear(1280 → 7) [custom head]
```

### Training Protocol (Google Colab, T4 GPU)

**Phase 1 — Classifier warmup (5 epochs)**
- Backbone frozen; only classifier trained
- Adam, lr=1e-3, CosineAnnealing
- Purpose: prevent early gradient damage to pre-trained features

**Phase 2 — Full fine-tuning (10 epochs)**
- All layers unfrozen
- AdamW, lr=5e-5, weight_decay=1e-4
- CosineAnnealing, label_smoothing=0.1

**Data augmentation:** HorizontalFlip, RandomRotation(15°), ColorJitter

### Expected Performance

| Metric             | Value         |
|--------------------|---------------|
| Overall accuracy   | ~65–68%       |
| Best class (happy) | ~85% F1       |
| Worst class (disgust) | ~40% F1   |
| Training time (T4) | ~45 min       |

*FER2013 is a notoriously difficult benchmark. Human-level performance ≈ 65%.*

---

## Configuration

| Variable              | Default       | Description                        |
|-----------------------|---------------|------------------------------------|
| `MOCK_MODE`           | `True`        | Skip real model + Spotify          |
| `SPOTIFY_CLIENT_ID`   | —             | From developer.spotify.com         |
| `SPOTIFY_CLIENT_SECRET` | —           | From developer.spotify.com         |
| `GROQ_API_KEY`        | —             | From console.groq.com              |
| `GROQ_MODEL`          | `llama3-70b-8192` | Groq model to use              |
| `MODEL_PATH`          | `app/ml/weights/efficientnet_fer2013.pth` | Weights location |
| `DATABASE_URL`        | `sqlite:///./mood_matcher.db` | SQLite path |
| `CONFIDENCE_THRESHOLD` | `0.45`       | Min confidence to accept prediction |

---

## Enabling Real Mode

1. **Train the model** — run `notebooks/train_efficientnet_fer2013.py` in Google Colab
2. **Download** `efficientnet_fer2013.pth` and place in `backend/app/ml/weights/`
3. **Set up Spotify** — create an app at [developer.spotify.com](https://developer.spotify.com), copy Client ID + Secret
4. **Set up Groq** — get API key at [console.groq.com](https://console.groq.com)
5. **Update `.env`** — set `MOCK_MODE=False`, fill in all keys
6. **Install ML deps** — uncomment torch lines in `requirements.txt`

---

## Development Notes

### Mock Mode
All three external services (EfficientNet, Spotify, Groq) have graceful fallbacks:
- **Emotion**: randomized realistic probability distribution
- **Spotify**: curated hardcoded playlists per emotion
- **Groq**: pre-written templates per emotion

This allows full UI development and demonstration without any API credentials or trained weights.

### Database Migrations
SQLAlchemy creates tables automatically on startup via `Base.metadata.create_all()`. For schema changes in production, use Alembic.

---

## Roadmap

- [ ] Face detection pre-filter (MediaPipe) to reject frames with no face
- [ ] Temporal smoothing — rolling average over last N frames
- [ ] Spotify OAuth user flow (access user's own playlists)
- [ ] Export session history to CSV
- [ ] Docker Compose deployment
- [ ] Emotion trend chart (Recharts) in history view

---

## License

MIT — see [LICENSE](LICENSE)

---

*Built as a portfolio project demonstrating end-to-end ML system design: data pipeline → model training → API service → production frontend.*
