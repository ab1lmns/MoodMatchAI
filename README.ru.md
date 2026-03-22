# AI Music Mood Matcher 🎵

> **Подбор музыки на основе анализа эмоций в реальном времени**
>
> EfficientNet-B0 обучен на FER2013 · Spotify Web API · Groq LLaMA 3 · FastAPI · React

---

## О проекте

AI Music Mood Matcher — полноценное ML-приложение, которое анализирует эмоциональное состояние пользователя через веб-камеру и автоматически подбирает плейлист в Spotify под текущее настроение — с персональным AI-объяснением эмоционально-музыкальной связи.

Система выполняет инференс с частотой ~1.5 FPS через дообученный классификатор **EfficientNet-B0**, затем передаёт определённую эмоцию в **Spotify search pipeline** и **Groq LLaMA 3** для генерации рекомендации и описания.

```
Кадр с камеры → EfficientNet-B0 → Эмоция (7 классов)
                                          ↓
                               Spotify Web API → Плейлист
                                          ↓
                                Groq LLaMA 3 → Объяснение
                                          ↓
                                SQLite → История сессий
```

---

## Поддерживаемые эмоции

| Эмоция   | Emoji | Жанровый запрос в Spotify          | Цвет UI   |
|----------|-------|------------------------------------|-----------|
| happy    | 😄    | happy upbeat pop                   | `#FFD93D` |
| sad      | 😢    | sad melancholic indie              | `#6C9BCF` |
| angry    | 😠    | intense metal rock aggressive      | `#FF4D4D` |
| fear     | 😨    | ambient dark atmospheric           | `#9B59B6` |
| surprise | 😮    | electro pop energetic unexpected   | `#FF8C42` |
| disgust  | 🤢    | grunge alternative raw             | `#27AE60` |
| neutral  | 😐    | lo-fi chill study focus            | `#95A5A6` |

---

## Технологический стек

| Слой       | Технология                              |
|------------|-----------------------------------------|
| ML-модель  | EfficientNet-B0 (torchvision), FER2013  |
| Backend    | Python 3.11, FastAPI, SQLAlchemy        |
| База данных | SQLite (dev), совместимо с PostgreSQL  |
| AI-генерация | Groq API — LLaMA 3 70B               |
| Music API  | Spotify Web API (Client Credentials)    |
| Frontend   | React 18, Vite, Zustand, Framer Motion  |
| CV         | OpenCV (захват камеры), Pillow          |

---

## Структура проекта

```
ai-music-mood-matcher/
│
├── backend/
│   ├── app/
│   │   ├── main.py               # Точка входа FastAPI
│   │   ├── config.py             # Настройки (env-переменные, маппинг эмоция→плейлист)
│   │   ├── database.py           # SQLAlchemy модели + фабрика сессий
│   │   ├── api/
│   │   │   ├── emotions.py       # POST /api/emotions/detect
│   │   │   ├── playlists.py      # POST /api/playlists/match (полный пайплайн)
│   │   │   └── sessions.py       # GET/DELETE /api/sessions
│   │   ├── services/
│   │   │   ├── emotion_service.py  # Инференс EfficientNet + mock-режим
│   │   │   ├── spotify_service.py  # Spotify Client Credentials + mock
│   │   │   └── groq_service.py     # Groq LLM + шаблонные тексты
│   │   └── ml/
│   │       └── weights/            # Положить .pth файл сюда
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Header.jsx / .css
│   │   │   ├── CameraView.jsx / .css   # Камера + live-опрос эмоций
│   │   │   ├── EmotionMeter.jsx / .css # Анимированные бары вероятностей
│   │   │   ├── ResultCard.jsx / .css   # Плейлист + объяснение от Groq
│   │   │   └── HistoryPanel.jsx / .css # История сессий + статистика
│   │   ├── hooks/
│   │   │   └── useCamera.js       # getUserMedia, captureFrame
│   │   ├── services/
│   │   │   └── api.js             # Axios API-слой
│   │   ├── store/
│   │   │   └── index.js           # Глобальное состояние Zustand
│   │   ├── App.jsx / .css
│   │   ├── main.jsx
│   │   └── index.css
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── notebooks/
│   └── train_efficientnet_fer2013.py  # Скрипт обучения для Google Colab
│
└── README.md
```

---

## Быстрый старт

### Требования
- Python 3.10+
- Node.js 18+
- (Опционально) Аккаунт Spotify Developer
- (Опционально) API-ключ Groq

### 1. Клонировать и настроить backend

```bash
git clone https://github.com/yourusername/ai-music-mood-matcher
cd ai-music-mood-matcher/backend

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env            # Заполнить своими ключами
```

### 2. Запустить backend (Mock Mode — модель не нужна)

```bash
# По умолчанию MOCK_MODE=True в .env
uvicorn app.main:app --reload --port 8000
```

Документация API: http://localhost:8000/docs

### 3. Запустить frontend

```bash
cd ../frontend
npm install
npm run dev
```

Приложение: http://localhost:5173

---

## API Endpoints

### Определение эмоции
```
POST /api/emotions/detect
Content-Type: multipart/form-data
Body: file (image/jpeg или image/png)

Ответ: {
  "emotion": "happy",
  "confidence": 0.82,
  "scores": {"happy": 0.82, "sad": 0.04, ...},
  "mock": true
}
```

### Полный пайплайн подбора плейлиста
```
POST /api/playlists/match
Content-Type: multipart/form-data
Body: file (image/jpeg)

Ответ: {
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
  "groq_message": "Твоя яркая улыбка требовала чего-то такого же заряженного...",
  "mock": true
}
```

### История сессий
```
GET    /api/sessions/?limit=20     # Список сессий (новые первыми)
GET    /api/sessions/{id}          # Сессия по ID
DELETE /api/sessions/{id}          # Удалить сессию
GET    /api/sessions/stats/summary # Распределение эмоций по всем сессиям
```

---

## ML-модель — EfficientNet-B0 на FER2013

### Датасет
[FER2013](https://www.kaggle.com/datasets/msambare/fer2013) — 35 887 чёрно-белых изображений лиц 48×48 пикселей по 7 классам эмоций.

| Выборка | Примеров |
|---------|----------|
| Train   | 28 709   |
| Test    | 7 178    |

**Известный дисбаланс классов:** disgust (547 примеров) сильно недопредставлен по сравнению с happy (8 989). Решение — label smoothing (0.1).

### Архитектура

```
EfficientNet-B0 предобученный на ImageNet
  └── MBConv блоки (заморожены в Фазе 1)
  └── Global Average Pooling
  └── Dropout(0.4) [кастомный]
  └── Linear(1280 → 7) [кастомная голова]
```

### Протокол обучения (Google Colab, GPU T4)

**Фаза 1 — Прогрев классификатора (5 эпох)**
- Backbone заморожен, обучается только классификатор
- Adam, lr=1e-3, CosineAnnealing
- Цель: не сломать предобученные веса на старте

**Фаза 2 — Полное дообучение (10 эпох)**
- Все слои разморожены
- AdamW, lr=5e-5, weight_decay=1e-4
- CosineAnnealing, label_smoothing=0.1

**Аугментация данных:** HorizontalFlip, RandomRotation(15°), ColorJitter

### Ожидаемые метрики

| Метрика                    | Значение  |
|----------------------------|-----------|
| Общая точность             | ~65–68%   |
| Лучший класс (happy), F1   | ~85%      |
| Худший класс (disgust), F1 | ~40%      |
| Время обучения (T4)        | ~45 мин   |

*FER2013 — один из сложнейших публичных бенчмарков. Точность человека ≈ 65%.*

---

## Конфигурация

| Переменная              | По умолчанию  | Описание                           |
|-------------------------|---------------|------------------------------------|
| `MOCK_MODE`             | `True`        | Отключить реальную модель + Spotify |
| `SPOTIFY_CLIENT_ID`     | —             | С developer.spotify.com            |
| `SPOTIFY_CLIENT_SECRET` | —             | С developer.spotify.com            |
| `GROQ_API_KEY`          | —             | С console.groq.com                 |
| `GROQ_MODEL`            | `llama3-70b-8192` | Модель Groq                    |
| `MODEL_PATH`            | `app/ml/weights/efficientnet_fer2013.pth` | Путь к весам |
| `DATABASE_URL`          | `sqlite:///./mood_matcher.db` | Путь к SQLite |
| `CONFIDENCE_THRESHOLD`  | `0.45`        | Мин. уверенность для принятия предсказания |

---

## Включение реального режима

1. **Обучить модель** — запустить `notebooks/train_efficientnet_fer2013.py` в Google Colab
2. **Скачать** `efficientnet_fer2013.pth` и положить в `backend/app/ml/weights/`
3. **Настроить Spotify** — создать приложение на [developer.spotify.com](https://developer.spotify.com), скопировать Client ID и Secret
4. **Настроить Groq** — получить API-ключ на [console.groq.com](https://console.groq.com)
5. **Обновить `.env`** — установить `MOCK_MODE=False`, заполнить все ключи
6. **Установить ML-зависимости** — раскомментировать строки с torch в `requirements.txt`

---

## Заметки по разработке

### Mock Mode
Все три внешних сервиса (EfficientNet, Spotify, Groq) имеют graceful fallback:
- **Эмоция**: случайное реалистичное распределение вероятностей
- **Spotify**: готовые захардкоженные плейлисты на каждую эмоцию
- **Groq**: написанные вручную шаблонные тексты на каждую эмоцию

Это позволяет полноценно разрабатывать и демонстрировать UI без единого API-ключа и обученных весов.

### Миграции базы данных
SQLAlchemy создаёт таблицы автоматически при старте через `Base.metadata.create_all()`. Для изменений схемы в production — использовать Alembic.

---

## Roadmap

- [ ] Предфильтр через MediaPipe — отклонять кадры без лица
- [ ] Temporal smoothing — скользящее среднее по последним N кадрам
- [ ] Spotify OAuth — доступ к собственным плейлистам пользователя
- [ ] Экспорт истории сессий в CSV
- [ ] Docker Compose деплой
- [ ] График трендов эмоций (Recharts) во вкладке истории

---

## Лицензия

MIT — см. [LICENSE](LICENSE)

---

*Портфолио-проект, демонстрирующий сквозное проектирование ML-системы: пайплайн данных → обучение модели → API-сервис → production frontend.*
