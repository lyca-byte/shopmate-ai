from unittest.mock import MagicMock
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.api.routes import chat as chat_route

client = TestClient(app)

@pytest.fixture
def mock_chat_dependencies(monkeypatch):
    service = MagicMock()

    conversation_id = uuid4()

    service.create_conversation.return_value = {
        "id": str(conversation_id)
    }

    service.get_conversation.return_value = {
        "id": str(conversation_id)
    }

    agent_result = {
        "answer": "Berikut rekomendasi laptop untuk Anda.",
        "tool_calls": [
            {
                "name": "recommend_products",
                "arguments": {"category": "laptop"}
            }
        ],
        "total_tool_calls": 1
    }

    monkeypatch.setattr(
        chat_route,
        "ConversationService",
        lambda: service
    )

    monkeypatch.setattr(
        chat_route,
        "generate_agent_response",
        MagicMock(return_value=agent_result)
    )

    return {
        "service": service,
        "conversation_id": conversation_id,
        "agent_result": agent_result
    }

def test_chat_creates_new_conversation(mock_chat_dependencies):
    dependencies = mock_chat_dependencies
    service = dependencies["service"]
    conversation_id = dependencies["conversation_id"]

    session_id = uuid4()

    response = client.post(
        "/api/v1/chat",
        json={
            "session_id": str(session_id),
            "message": "Rekomendasikan laptop untuk programming."
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["conversation_id"] == str(conversation_id)
    assert data["answer"] == "Berikut rekomendasi laptop untuk Anda."
    assert data["total_tool_calls"] == 1
    assert len(data["tool_calls"]) == 1

    service.create_conversation.assert_called_once_with(
        session_id=session_id
    )

    assert service.create_message.call_count == 2

def test_chat_uses_existing_conversation(mock_chat_dependencies):
    dependencies = mock_chat_dependencies
    service = dependencies["service"]
    conversation_id = dependencies["conversation_id"]

    session_id = uuid4()

    response = client.post(
        "/api/v1/chat",
        json={
            "session_id": str(session_id),
            "conversation_id": str(conversation_id),
            "message": "Bandingkan dua laptop."
        }
    )

    assert response.status_code == 200

    service.get_conversation.assert_called_once_with(
        conversation_id=conversation_id,
        session_id=session_id
    )

    service.create_conversation.assert_not_called()
    assert service.create_message.call_count == 2

def test_chat_conversation_not_found(mock_chat_dependencies):
    dependencies = mock_chat_dependencies
    service = dependencies["service"]

    service.get_conversation.return_value = None

    response = client.post(
        "/api/v1/chat",
        json={
            "session_id": str(uuid4()),
            "conversation_id": str(uuid4()),
            "message": "Halo."
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Conversation not found."

    service.create_message.assert_not_called()

def test_chat_saves_assistant_response_metadata(mock_chat_dependencies):
    dependencies = mock_chat_dependencies
    service = dependencies["service"]
    conversation_id = dependencies["conversation_id"]

    response = client.post(
        "/api/v1/chat",
        json={
            "session_id": str(uuid4()),
            "message": "Cari laptop."
        }
    )

    assert response.status_code == 200

    assistant_message = service.create_message.call_args_list[1].args[0]

    assert assistant_message.role == "assistant"
    assert assistant_message.content == (
        "Berikut rekomendasi laptop untuk Anda."
    )
    assert assistant_message.metadata["total_tool_calls"] == 1
    assert len(assistant_message.metadata["tool_calls"]) == 1

def test_chat_agent_failure_returns_500(
    mock_chat_dependencies,
    monkeypatch
):
    service = mock_chat_dependencies["service"]

    monkeypatch.setattr(
        chat_route,
        "generate_agent_response",
        MagicMock(side_effect=RuntimeError("Agent failure"))
    )

    response = client.post(
        "/api/v1/chat",
        json={
            "session_id": str(uuid4()),
            "message": "Rekomendasikan laptop."
        }
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Failed to process chat request."
    )

    # Only the user message should be saved.
    assert service.create_message.call_count == 1

def test_chat_rejects_empty_message():
    response = client.post(
        "/api/v1/chat",
        json={
            "session_id": str(uuid4()),
            "message": "   "
        }
    )

    assert response.status_code == 422

def test_chat_rejects_missing_session_id():
    response = client.post(
        "/api/v1/chat",
        json={
            "message": "Halo."
        }
    )

    assert response.status_code == 422
