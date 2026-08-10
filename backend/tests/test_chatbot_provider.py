from types import SimpleNamespace

import app.services.chatbot_intent_service as chatbot_service
from app.services.chatbot_intent_service import ChatbotIntentService


def test_generate_response_uses_openrouter_when_configured(monkeypatch):
    class FakeResponse:
        def __init__(self, payload, status_code=200):
            self._payload = payload
            self.status_code = status_code

        def raise_for_status(self):
            if self.status_code >= 400:
                raise RuntimeError("bad request")

        def json(self):
            return self._payload

    def fake_post(url, json=None, headers=None, timeout=None):
        assert url.endswith("/chat/completions")
        assert headers["Authorization"].startswith("Bearer ")
        return FakeResponse(
            {
                "choices": [
                    {
                        "message": {
                            "content": "Dựa trên xu hướng hiện tại, vàng vẫn cần theo dõi chặt chẽ."
                        }
                    }
                ]
            }
        )

    monkeypatch.setattr(chatbot_service, "httpx", SimpleNamespace(post=fake_post), raising=False)
    monkeypatch.setattr(chatbot_service.settings, "openrouter_api_key", "demo-key", raising=False)
    monkeypatch.setattr(chatbot_service.settings, "openrouter_model", "poolside/laguna-xs-2.1:free", raising=False)
    monkeypatch.setattr(chatbot_service.settings, "openrouter_base_url", "https://openrouter.ai/api/v1", raising=False)
    monkeypatch.setattr(ChatbotIntentService, "predict_intent", lambda self, message, threshold=0.35: None)

    service = ChatbotIntentService()
    result = service.generate_response("Vàng có nên mua hôm nay không?")

    assert result["intent"] == "llm_openrouter"
    assert "vàng" in result["response"].lower()
