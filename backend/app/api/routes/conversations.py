from typing import List
from uuid import UUID
from fastapi import APIRouter, HTTPException, Query
from app.schemas.conversations import (
    ConversationResponse,
    MessageResponse,
)
from app.services.conversation_service import ConversationService

router = APIRouter(
    prefix="/conversations",
    tags=["Conversations"],
)

@router.get("", response_model=List[ConversationResponse])
def get_conversations(
    session_id: UUID = Query(...),
):
    """
    Retrieve all conversations belonging to a session.
    """
    service = ConversationService()

    try:
        return service.get_conversations_by_session(
            session_id=session_id
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve conversations.",
        )

@router.get(
    "/{conversation_id}/messages",
    response_model=List[MessageResponse],
)
def get_conversation_messages(
    conversation_id: UUID,
    session_id: UUID = Query(...),
):
    """
    Retrieve messages from a conversation after checking ownership.
    """
    service = ConversationService()

    try:
        messages = service.get_conversation_messages(
            conversation_id=conversation_id,
            session_id=session_id,
        )

        if messages is None:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found.",
            )

        return messages

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve conversation messages.",
        )