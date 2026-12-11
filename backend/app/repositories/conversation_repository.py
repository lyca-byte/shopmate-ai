
from typing import Any, Dict, List, Optional
from supabase import Client


class ConversationRepository:
    def __init__(self, supabase: Client):
        self.supabase = supabase

    def create_conversation(self, session_id: str) -> Dict[str, Any]:
        """
        Create a new conversation for a session.
        """
        response = (
            self.supabase.table("conversations")
            .insert({
                "session_id": session_id,
            })
            .select("*")
            .single()
            .execute()
        )

        return response.data

    def get_conversation(
        self,
        conversation_id: str,
        session_id: str,
    ) -> Optional[Dict[str, Any]]:
        """
        Retrieve a conversation by ID and session ID.
        """
        response = (
            self.supabase.table("conversations")
            .select("*")
            .eq("id", conversation_id)
            .eq("session_id", session_id)
            .limit(1)
            .execute()
        )

        if not response.data:
            return None

        return response.data[0]

    def get_conversations_by_session(
        self,
        session_id: str,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve all conversations belonging to a session.
        """
        response = (
            self.supabase.table("conversations")
            .select("*")
            .eq("session_id", session_id)
            .order("created_at", desc=True)
            .execute()
        )

        return response.data or []

    def create_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Save a user or assistant message.
        """
        response = (
            self.supabase.table("messages")
            .insert({
                "conversation_id": conversation_id,
                "role": role,
                "content": content,
                "metadata": metadata or {},
            })
            .select("*")
            .single()
            .execute()
        )

        return response.data

    def get_messages(
        self,
        conversation_id: str,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve messages from a conversation in chronological order.
        """
        response = (
            self.supabase.table("messages")
            .select("*")
            .eq("conversation_id", conversation_id)
            .order("created_at", desc=False)
            .execute()
        )

        return response.data or []