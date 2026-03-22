"""
Emotion Detection Service
OpenCV face detection + EfficientNet-B0 + Temporal smoothing + Zoom
"""

import io
import random
import numpy as np
from typing import Dict
from collections import deque
from PIL import Image

from app.config import settings

EMOTIONS = ["angry", "disgust", "fear", "happy", "neutral", "sad", "surprise"]
SMOOTHING_WINDOW = 3


class EmotionDetector:
    def __init__(self):
        self.model = None
        self.transform = None
        self.face_cascade = None
        self._loaded = False
        self._history = deque(maxlen=SMOOTHING_WINDOW)

        if not settings.MOCK_MODE:
            self._load_model()
            self._load_face_detector()

    def _load_face_detector(self):
        try:
            import cv2
            self.face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
            )
            print("[EmotionDetector] OpenCV face detector loaded ✓")
        except Exception as e:
            print(f"[EmotionDetector] Face detector failed: {e}")
            self.face_cascade = None

    def _load_model(self):
        try:
            import torch
            import torchvision.transforms as T
            from torchvision.models import efficientnet_b0
            import torch.nn as nn

            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

            model = efficientnet_b0(weights=None)
            model.classifier[1] = nn.Sequential(
                nn.Dropout(0.4),
                nn.Linear(1280, len(EMOTIONS)),
            )
            model.load_state_dict(torch.load(settings.MODEL_PATH, map_location=self.device))
            model.eval()

            self.model = model.to(self.device)
            self.transform = T.Compose([
                T.Resize((224, 224)),
                T.Grayscale(num_output_channels=3),
                T.ToTensor(),
                T.Normalize(mean=[0.485, 0.456, 0.406],
                            std=[0.229, 0.224, 0.225]),
            ])
            self._loaded = True
            print(f"[EmotionDetector] Model loaded on {self.device}")
        except Exception as e:
            print(f"[EmotionDetector] Failed to load model: {e}. Falling back to mock.")
            settings.MOCK_MODE = True

    def _detect_and_crop_face(self, pil_image: Image.Image) -> Image.Image:
        """Детектирует лицо и возвращает кроп с отступом."""
        if self.face_cascade is None:
            return pil_image
        try:
            import cv2
            img_array = np.array(pil_image.convert("RGB"))
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            gray = cv2.equalizeHist(gray)  # улучшаем контраст

            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.05,
                minNeighbors=3,
                minSize=(30, 30),
            )

            if len(faces) == 0:
                # Лицо не найдено — центральный квадрат
                w, h = pil_image.size
                side = min(w, h)
                left = (w - side) // 2
                top = (h - side) // 2
                return pil_image.crop((left, top, left + side, top + side))

            # Берём самое большое лицо
            x, y, fw, fh = max(faces, key=lambda f: f[2] * f[3])
            w, h = pil_image.size

            # Паддинг 40% — захватываем больше лица
            pad_x = int(fw * 0.4)
            pad_y = int(fh * 0.4)
            x1 = max(0, x - pad_x)
            y1 = max(0, y - pad_y)
            x2 = min(w, x + fw + pad_x)
            y2 = min(h, y + fh + pad_y)

            return pil_image.crop((x1, y1, x2, y2))

        except Exception as e:
            print(f"[FaceDetect] Error: {e}")
            return pil_image

    def _smooth_scores(self, scores: Dict) -> Dict:
        self._history.append(scores)
        if len(self._history) < 2:
            return scores
        smoothed = {}
        for emotion in EMOTIONS:
            smoothed[emotion] = sum(h[emotion] for h in self._history) / len(self._history)
        total = sum(smoothed.values())
        return {e: round(v / total, 4) for e, v in smoothed.items()}

    def predict_from_bytes(self, image_bytes: bytes) -> Dict:
        if settings.MOCK_MODE:
            return self._mock_predict()
        return self._real_predict(image_bytes)

    def _real_predict(self, image_bytes: bytes) -> Dict:
        import torch
        import torch.nn.functional as F

        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

        # Шаг 1: центральный зум — берём 65% центра кадра
        w, h = image.size
        crop_w = int(w * 0.65)
        crop_h = int(h * 0.65)
        left = (w - crop_w) // 2
        top = (h - crop_h) // 2
        image = image.crop((left, top, left + crop_w, top + crop_h))

        # Шаг 2: детектируем и кропаем лицо
        face_image = self._detect_and_crop_face(image)

        # Шаг 3: прогоняем через модель
        tensor = self.transform(face_image).unsqueeze(0).to(self.device)

        with torch.no_grad():
            logits = self.model(tensor)
            probs = F.softmax(logits, dim=1).squeeze().cpu().numpy()

        raw_scores = {e: round(float(p), 4) for e, p in zip(EMOTIONS, probs)}
        scores = self._smooth_scores(raw_scores)
        top_emotion = max(scores, key=scores.get)

        return {
            "emotion": top_emotion,
            "confidence": scores[top_emotion],
            "scores": scores,
            "mock": False,
        }

    def _mock_predict(self) -> Dict:
        dominant = random.choice(EMOTIONS)
        dominant_score = random.uniform(0.55, 0.88)
        remaining = 1.0 - dominant_score
        other_emotions = [e for e in EMOTIONS if e != dominant]
        splits = sorted(random.random() for _ in range(len(other_emotions) - 1))
        splits = [0] + splits + [1]
        other_scores = [remaining * (splits[i+1] - splits[i]) for i in range(len(other_emotions))]
        scores = {dominant: round(dominant_score, 4)}
        for e, s in zip(other_emotions, other_scores):
            scores[e] = round(s, 4)
        return {
            "emotion": dominant,
            "confidence": dominant_score,
            "scores": scores,
            "mock": True,
        }


# Singleton
detector = EmotionDetector()