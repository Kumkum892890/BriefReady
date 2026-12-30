from fastapi import APIRouter, HTTPException

from schemas.assistant import AssistantChatRequest, AssistantChatResponse
from services.ai_service import generate_ai_response


router = APIRouter(
    prefix="/assistant",
    tags=["AI Assistant"]
)


@router.post("/chat", response_model=AssistantChatResponse)
def chat_with_assistant(data: AssistantChatRequest) -> AssistantChatResponse:
    conversation = "\n".join(
        f"{message.role.capitalize()}: {message.content}"
        for message in data.messages
    )
    prompt = f"""
You are BriefReady, a helpful AI assistant for freelancers.
Answer questions about freelance work, project planning, client
communication, briefs, budgets, timelines and proposals.
Be practical, concise and clear. If information is missing, ask a
focused follow-up question. Do not claim to access saved projects or
perform actions unless the user provides the relevant information.

Conversation:
{conversation}

Assistant:
"""

    try:
        reply = generate_ai_response(prompt)
    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail="AI assistant is currently unavailable. Please try again."
        ) from error

    if not reply:
        raise HTTPException(
            status_code=502,
            detail="AI assistant returned an empty response."
        )

    return AssistantChatResponse(reply=reply)
