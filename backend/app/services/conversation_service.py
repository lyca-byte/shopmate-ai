from typing import Any, Dict, List, Optional
from uuid import UUID
from app.core.supabase import get_supabase_client
from app.repositories.conversation_repository import ConversationRepository
from app.schemas.conversations import MessageCreate

class ConversationService:
    def __init__(
        self,
        repository: Optional[ConversationRepository] = None,
    ):
        self.repository = repository or ConversationRepository(
            get_supabase_client()
        )

    def create_conversation(
        self,
        session_id: UUID,
    ) -> Dict[str, Any]:
        """
        Create a new conversation for a session.
        """
        return self.repository.create_conversation(
            session_id=str(session_id)
        )

    def get_conversation(
        self,
        conversation_id: UUID,
        session_id: UUID,
    ) -> Optional[Dict[str, Any]]:
        """
        Retrieve a conversation belonging to a session.
        """
        return self.repository.get_conversation(
            conversation_id=str(conversation_id),
            session_id=str(session_id),
        )

    def get_conversations_by_session(
        self,
        session_id: UUID,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve all conversations belonging to a session.
        """
        return self.repository.get_conversations_by_session(
            session_id=str(session_id)
        )

    def create_message(
        self,
        message: MessageCreate,
    ) -> Dict[str, Any]:
        """
        Save a validated user or assistant message.
        """
        return self.repository.create_message(
            conversation_id=str(message.conversation_id),
            role=message.role,
            content=message.content,
            metadata=message.metadata,
        )

    def get_conversation_messages(
        self,
        conversation_id: UUID,
        session_id: UUID,
    ) -> Optional[List[Dict[str, Any]]]:
        """
        Retrieve messages after verifying conversation ownership.

        Returns None if the conversation does not belong to the session.
        """
        conversation = self.get_conversation(
            conversation_id=conversation_id,
            session_id=session_id,
        )

        if conversation is None:
            return None

        return self.repository.get_messages(
            conversation_id=str(conversation_id)
        )
