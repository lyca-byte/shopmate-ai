from unittest.mock import MagicMock
from app.repositories.conversation_repository import ConversationRepository

def create_mock_supabase():
    supabase = MagicMock()
    query = MagicMock()

    supabase.table.return_value = query
    query.insert.return_value = query
    query.select.return_value = query
    query.eq.return_value = query
    query.limit.return_value = query
    query.order.return_value = query
    query.single.return_value = query

    return supabase, query

def test_create_conversation():
    supabase, query = create_mock_supabase()

    expected_data = {"id": "conversation-123"}
    query.execute.return_value.data = expected_data

    repository = ConversationRepository(supabase)

    result = repository.create_conversation(
        session_id="session-123"
    )

    assert result == expected_data

    supabase.table.assert_called_once_with("conversations")
    query.insert.assert_called_once_with({
        "session_id": "session-123"
    })
    query.select.assert_called_once_with("*")
    query.single.assert_called_once()
    query.execute.assert_called_once()


def test_get_conversation_success():
    supabase, query = create_mock_supabase()

    expected_data = [{"id": "conversation-123"}]
    query.execute.return_value.data = expected_data

    repository = ConversationRepository(supabase)

    result = repository.get_conversation(
        conversation_id="conversation-123",
        session_id="session-123"
    )

    assert result == expected_data[0]

    supabase.table.assert_called_once_with("conversations")
    assert query.eq.call_count == 2
    query.limit.assert_called_once_with(1)


def test_get_conversation_not_found():
    supabase, query = create_mock_supabase()
    query.execute.return_value.data = []

    repository = ConversationRepository(supabase)

    result = repository.get_conversation(
        conversation_id="conversation-123",
        session_id="session-123"
    )

    assert result is None


def test_get_conversations_by_session():
    supabase, query = create_mock_supabase()

    expected_data = [
        {"id": "conversation-123"},
        {"id": "conversation-456"}
    ]
    query.execute.return_value.data = expected_data

    repository = ConversationRepository(supabase)

    result = repository.get_conversations_by_session(
        session_id="session-123"
    )

    assert result == expected_data

    supabase.table.assert_called_once_with("conversations")
    query.eq.assert_called_once_with(
        "session_id",
        "session-123"
    )
    query.order.assert_called_once_with(
        "created_at",
        desc=True
    )


def test_get_conversations_by_session_empty():
    supabase, query = create_mock_supabase()
    query.execute.return_value.data = None

    repository = ConversationRepository(supabase)

    result = repository.get_conversations_by_session(
        session_id="session-123"
    )

    assert result == []


def test_create_message():
    supabase, query = create_mock_supabase()

    expected_data = {"id": "message-123"}
    query.execute.return_value.data = expected_data

    repository = ConversationRepository(supabase)

    result = repository.create_message(
        conversation_id="conversation-123",
        role="user",
        content="Halo ShopMate AI",
        metadata={"source": "test"}
    )

    assert result == expected_data

    supabase.table.assert_called_once_with("messages")
    query.insert.assert_called_once_with({
        "conversation_id": "conversation-123",
        "role": "user",
        "content": "Halo ShopMate AI",
        "metadata": {"source": "test"}
    })


def test_create_message_default_metadata():
    supabase, query = create_mock_supabase()
    query.execute.return_value.data = {"id": "message-123"}

    repository = ConversationRepository(supabase)

    repository.create_message(
        conversation_id="conversation-123",
        role="assistant",
        content="Halo."
    )

    query.insert.assert_called_once_with({
        "conversation_id": "conversation-123",
        "role": "assistant",
        "content": "Halo.",
        "metadata": {}
    })


def test_get_messages():
    supabase, query = create_mock_supabase()

    expected_data = [
        {"role": "user", "content": "Halo"},
        {"role": "assistant", "content": "Halo juga"}
    ]
    query.execute.return_value.data = expected_data

    repository = ConversationRepository(supabase)

    result = repository.get_messages(
        conversation_id="conversation-123"
    )

    assert result == expected_data

    supabase.table.assert_called_once_with("messages")
    query.eq.assert_called_once_with(
        "conversation_id",
        "conversation-123"
    )
    query.order.assert_called_once_with(
        "created_at",
        desc=False
    )

def test_get_messages_empty():
    supabase, query = create_mock_supabase()
    query.execute.return_value.data = None

    repository = ConversationRepository(supabase)

    result = repository.get_messages(
        conversation_id="conversation-123"
    )

    assert result == []