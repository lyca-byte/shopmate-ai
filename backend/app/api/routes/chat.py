import logging
from fastapi import APIRouter, HTTPException
from app.agent.agent import generate_agent_response
from app.schemas.conversations import ChatRequest, ChatResponse
from app.schemas.conversations import MessageCreate
from app.services.conversation_service import ConversationService

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)

@router.post("", response_model=ChatResponse)
def chat(
    request: ChatRequest,
):
    conversation_service = ConversationService()

    try:
        # 1. Create or retrieve conversation
        if request.conversation_id is None:
            conversation = conversation_service.create_conversation(
                session_id=request.session_id
            )
        else:
            conversation = conversation_service.get_conversation(
                conversation_id=request.conversation_id,
                session_id=request.session_id,
            )

            if conversation is None:
                raise HTTPException(
                    status_code=404,
                    detail="Conversation not found.",
                )

        conversation_id = conversation["id"]

        # 2. Save user message
        conversation_service.create_message(
            MessageCreate(
                conversation_id=conversation_id,
                role="user",
                content=request.message,
            )
        )

        # 3. Generate AI response
        agent_result = generate_agent_response(
            user_message=request.message
        )

        answer = agent_result["answer"]

        # 4. Save assistant response
        conversation_service.create_message(
            MessageCreate(
                conversation_id=conversation_id,
                role="assistant",
                content=answer,
                metadata={
                    "tool_calls": agent_result.get("tool_calls", []),
                    "total_tool_calls": agent_result.get(
                        "total_tool_calls", 0
                    ),
                },
            )
        )

        # 5. Return response
        return ChatResponse(
            conversation_id=conversation_id,
            answer=answer,
            tool_calls=agent_result.get("tool_calls", []),
            total_tool_calls=agent_result.get("total_tool_calls", 0),
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception("Failed to process chat request.")

        raise HTTPException(
            status_code=500,
            detail="Failed to process chat request.",
        )