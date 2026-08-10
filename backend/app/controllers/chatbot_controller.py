"""Chatbot API controller layer."""

from fastapi import APIRouter, HTTPException, status

from app.schemas.chatbot_schema import ChatbotMessageRequest, ChatbotMessageResponse
from app.services.chatbot_intent_service import ChatbotIntentService

router = APIRouter(prefix="/chatbot", tags=["chatbot"])


@router.post("/message", response_model=ChatbotMessageResponse)
def chatbot_message(item: ChatbotMessageRequest):
    service = ChatbotIntentService.get_instance()
    try:
        result = service.generate_response(item.message)
        return ChatbotMessageResponse(**result)
    except FileNotFoundError as exc:
        # Keep chat usable even when local ML assets are missing.
        return ChatbotMessageResponse(
            intent="fallback_unavailable",
            confidence=0.0,
            response="Pulse AI tạm thời chưa sẵn sàng mô hình cục bộ. Bạn cứ hỏi, mình sẽ trả lời theo chế độ cơ bản.",
        )
    except RuntimeError as exc:
        return ChatbotMessageResponse(
            intent="fallback_unavailable",
            confidence=0.0,
            response="Pulse AI đang khởi tạo môi trường, nhưng bạn vẫn có thể tiếp tục hỏi. Mình sẽ trả lời theo dữ liệu thị trường hiện có và gợi ý ngắn gọn nhất.",
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chatbot error: {exc}",
        ) from exc
