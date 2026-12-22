from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse

from app.models.chat import ChatRequest, ChatResponse
from app.services.portfolio_service import get_portfolio
from app.services.llm_service import (
    generate_response_with_tools,
    stream_response
)
from app.services.database import (
    get_conversation_history,
    save_conversation_history,
    delete_conversation_history
)

from app.services.rate_limiter import limiter


router = APIRouter(prefix="/chat", tags=["Chat"])

# Maximum number of previous conversation messages
MAX_HISTORY_MESSAGES = 10


def get_recent_history(history):
    """
    Keep only the most recent 10 messages.
    """
    return history[-MAX_HISTORY_MESSAGES:]


# Normal chat endpoint
@router.post("/", response_model=ChatResponse)
@limiter.limit("10/minute")
def chat(request: Request, chat_request: ChatRequest):

    portfolio = get_portfolio()

    # 1. Load saved conversation history
    stored_history = get_conversation_history(
        chat_request.user_id
    )

    # Use frontend history only if no saved history exists
    history = stored_history if stored_history else chat_request.history

    # 2. Keep the latest 10 messages
    recent_history = get_recent_history(history)

    # 3. Generate AI response
    ai_response = generate_response_with_tools(
        user_message=chat_request.message,
        portfolio=portfolio,
        history=recent_history
    )

    # 4. Update conversation history
    updated_history = [
        *[message.model_dump() if hasattr(message, "model_dump") else message
          for message in recent_history],
        {
            "role": "user",
            "content": chat_request.message
        },
        {
            "role": "assistant",
            "content": ai_response.answer
        }
    ]

    # 5. Keep only the latest 10 messages
    updated_history = updated_history[-MAX_HISTORY_MESSAGES:]

    # 6. Save history in SQLite
    save_conversation_history(
        chat_request.user_id,
        updated_history
    )

    # 7. Return response
    return {
        **ai_response.model_dump(),
        "history": updated_history
    }


# Streaming chat endpoint
@router.post("/stream")
@limiter.limit("5/minute")
def chat_stream(request: Request, chat_request: ChatRequest):
    portfolio = get_portfolio()

    stored_history = get_conversation_history(chat_request.user_id)

    history = stored_history if stored_history else chat_request.history

    recent_history = get_recent_history(history)

    return StreamingResponse(
        stream_response(
            user_message=chat_request.message,
            portfolio=portfolio,
            history=recent_history,
            user_id=chat_request.user_id
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@router.get("/history/{user_id}")
def get_chat_history(user_id: str):
    history = get_conversation_history(user_id)

    return {
        "user_id": user_id,
        "history": history
    }


@router.delete("/history/{user_id}")
def clear_chat_history(user_id: str):
    delete_conversation_history(user_id)

    return {
        "message": "Conversation history cleared successfully",
        "user_id": user_id
    }















# from fastapi import APIRouter

# from app.models.chat import ChatRequest
# from app.services.portfolio_service import get_portfolio
# from app.services.llm_service import generate_response


# router = APIRouter(
#     prefix="/chat",
#     tags=["Chat"]
# )


# @router.post("/")
# def chat(request: ChatRequest):

#     # Load portfolio
#     portfolio = get_portfolio()

#     # Convert portfolio to JSON
#     portfolio_context = portfolio.model_dump_json(
#         indent=2
#     )

#     # Generate response with conversation history
#     answer = generate_response(
#         user_message=request.message,
#         portfolio_context=portfolio_context,
#         history=request.history
#     )

#     return {
#         "user_message": request.message,
#         "answer": answer,
#         "history": [
#             *[
#                 message.model_dump()
#                 for message in request.history
#             ],
#             {
#                 "role": "user",
#                 "content": request.message
#             },
#             {
#                 "role": "assistant",
#                 "content": answer
#             }
#         ],
#         "status": "success"
#     }
