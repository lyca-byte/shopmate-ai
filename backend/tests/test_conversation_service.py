from unittest.mock import MagicMock
from uuid import uuid4
from app.services.conversation_service import ConversationService
from app.schemas.conversations import MessageCreate

def test_create_conversation():
    repository = MagicMock()
    repository.create_conversation.return_value = {
        "id": "conversation-123"
    }

    service = ConversationService(repository=repository)
    session_id = uuid4()

    result = service.create_conversation(session_id)

    assert result["id"] == "conversation-123"

    repository.create_conversation.assert_called_once_with(
        session_id=str(session_id)
    )


def test_get_conversation():
    repository = MagicMock()
    repository.get_conversation.return_value = {
        "id": "conversation-123"
    }

    service = ConversationService(repository=repository)
    conversation_id = uuid4()
    session_id = uuid4()

    result = service.get_conversation(
        conversation_id=conversation_id,
        session_id=session_id
    )

    assert result["id"] == "conversation-123"

    repository.get_conversation.assert_called_once_with(
        conversation_id=str(conversation_id),
        session_id=str(session_id)
    )

def test_get_conversation_not_found():
    repository = MagicMock()
    repository.get_conversation.return_value = None

    service = ConversationService(repository=repository)

    result = service.get_conversation(
        conversation_id=uuid4(),
        session_id=uuid4()
    )

    assert result is None

def test_get_conversations_by_session():
    repository = MagicMock()
    repository.get_conversations_by_session.return_value = [
        {"id": "conversation-123"},
        {"id": "conversation-456"}
    ]

    service = ConversationService(repository=repository)
    session_id = uuid4()

    result = service.get_conversations_by_session(session_id)

    assert len(result) == 2

    repository.get_conversations_by_session.assert_called_once_with(
        session_id=str(session_id)
    )

def test_create_message():
    repository = MagicMock()
    repository.create_message.return_value = {
        "id": "message-123"
    }

    service = ConversationService(repository=repository)

    message = MessageCreate(
        conversation_id=uuid4(),
        role="user",
        content="  Halo ShopMate AI  "
    )

    result = service.create_message(message)

    assert result["id"] == "message-123"

    repository.create_message.assert_called_once_with(
        conversation_id=str(message.conversation_id),
        role="user",
        content="Halo ShopMate AI",
        metadata={}
    )

def test_get_conversation_messages():
    repository = MagicMock()
    repository.get_conversation.return_value = {
        "id": "conversation-123"
    }
    repository.get_messages.return_value = [
        {"role": "user", "content": "Halo"},
        {"role": "assistant", "content": "Halo juga"}
    ]

    service = ConversationService(repository=repository)
    conversation_id = uuid4()
    session_id = uuid4()

    result = service.get_conversation_messages(
        conversation_id=conversation_id,
        session_id=session_id
    )

    assert len(result) == 2

    repository.get_messages.assert_called_once_with(
        conversation_id=str(conversation_id)
    )

def test_get_conversation_messages_not_found():
    repository = MagicMock()
    repository.get_conversation.return_value = None

    service = ConversationService(repository=repository)

    result = service.get_conversation_messages(
        conversation_id=uuid4(),
        session_id=uuid4()
    )

    assert result is None
    repository.get_messages.assert_not_called()