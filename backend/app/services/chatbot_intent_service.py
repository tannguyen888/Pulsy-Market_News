"""TensorFlow chatbot intent inference service (singleton loader)."""

from __future__ import annotations

import pickle
import random
import re
from pathlib import Path
from threading import Lock
from typing import Any

import httpx
import numpy as np

from app.core.settings import settings

IGNORE_WORDS = {"?", "!", ".", ",", ":", ";", "'", '"'}


class ChatbotIntentService:
    _instance: "ChatbotIntentService | None" = None
    _instance_lock = Lock()

    def __init__(self) -> None:
        app_root = Path(__file__).resolve().parents[1]
        self.model_path = app_root / "dataProcession" / "chatbot_model.keras"
        self.metadata_path = app_root / "dataProcession" / "chatbot_metadata.pkl"

        self.model: Any | None = None
        self.words: list[str] = []
        self.classes: list[str] = []
        self.intents_payload: dict = {"intents": []}

        self._load_lock = Lock()

    @classmethod
    def get_instance(cls) -> "ChatbotIntentService":
        with cls._instance_lock:
            if cls._instance is None:
                cls._instance = cls()
            return cls._instance

    def _ensure_loaded(self) -> None:
        with self._load_lock:
            if self.model is not None:
                return

            try:
                from tensorflow import keras
            except Exception as exc:  # noqa: BLE001
                raise RuntimeError(
                    "TensorFlow runtime is not installed. Use Python 3.10/3.11 and install tensorflow."
                ) from exc

            if not self.model_path.exists() or not self.metadata_path.exists():
                raise FileNotFoundError(
                    "Chatbot model not found. Run: python app/dataProcession/MLTraining.py"
                )

            self.model = keras.models.load_model(self.model_path)
            with self.metadata_path.open("rb") as f:
                metadata = pickle.load(f)

            self.words = metadata.get("words", [])
            self.classes = metadata.get("classes", [])
            self.intents_payload = metadata.get("intents", {"intents": []})

    def _tokenize(self, text: str) -> list[str]:
        tokens = re.findall(r"[A-Za-z0-9_]+", text.lower())
        return [token for token in tokens if token not in IGNORE_WORDS]

    def _bow(self, text: str) -> np.ndarray:
        sentence_words = self._tokenize(text)
        bag = [1 if word in sentence_words else 0 for word in self.words]
        return np.array([bag], dtype=np.float32)

    def predict_intent(self, message: str, threshold: float = 0.35) -> tuple[str, float] | None:
        self._ensure_loaded()
        if self.model is None:
            return None

        pred = self.model.predict(self._bow(message), verbose=0)[0]
        idx = int(np.argmax(pred))
        confidence = float(pred[idx])
        if confidence < threshold:
            return None

        return self.classes[idx], confidence

    def _call_openrouter(self, message: str) -> dict:
        api_key = settings.effective_openrouter_api_key.strip()
        if not api_key:
            raise RuntimeError("OpenRouter API key not configured")

        payload = {
            "model": settings.openrouter_model,
            "messages": [
                {
                    "role": "system",
                    "content": "Bạn là Pulse AI, trợ lý tư vấn tài chính tiếng Việt. Trả lời ngắn gọn, thực tế, và có thể đề cập đến thị trường VN, vàng, forex, cổ phiếu, crypto.",
                },
                {"role": "user", "content": message},
            ],
            "temperature": 0.7,
        }

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": settings.openrouter_app_url or "https://example.com",
            "X-Title": settings.openrouter_app_name or "MarketPulse",
        }

        response = httpx.post(
            f"{settings.openrouter_base_url.rstrip('/')}/chat/completions",
            json=payload,
            headers=headers,
            timeout=30,
        )
        response.raise_for_status()

        data = response.json()
        content = ""
        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            content = str(data)

        return {
            "intent": "llm_openrouter",
            "confidence": 1.0,
            "response": content.strip() or "Không có phản hồi từ mô hình.",
        }

    def generate_response(self, message: str) -> dict:
        api_key = settings.effective_openrouter_api_key.strip()
        if api_key:
            try:
                return self._call_openrouter(message)
            except Exception as exc:  # noqa: BLE001
                # Fall back to local intent model if OpenRouter is unavailable.
                print(f"OpenRouter unavailable, falling back: {exc}")

        prediction = self.predict_intent(message)
        if prediction is None:
            return {
                "intent": "fallback_unknown",
                "confidence": 0.0,
                "response": "I did not fully understand. Try asking about market update or buy/sell signal.",
            }

        intent_tag, confidence = prediction
        for intent in self.intents_payload.get("intents", []):
            if intent.get("tag") == intent_tag:
                responses = intent.get("responses", [])
                reply = random.choice(responses) if responses else "No response configured."
                return {
                    "intent": intent_tag,
                    "confidence": round(confidence, 4),
                    "response": reply,
                }

        return {
            "intent": "fallback_unknown",
            "confidence": round(confidence, 4),
            "response": "I understood your message but no response is configured for that intent.",
        }
