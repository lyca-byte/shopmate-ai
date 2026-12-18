from unittest.mock import MagicMock
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.api.routes import conversations as conversation_route

client = TestClient(app)

@pytest.fixture
def mock_conversation_service(monkeypatch):
    service = MagicMock()

    service.get_conversations_by_session.return_value = []
    service.get_conversation_messages.return_value = []

    monkeypatch.setattr(
        conversation_route,
        "ConversationService",
        lambda: service
    )

    return service

def test_get_conversations_success(mock_conversation_service):
    service = mock_conversation_service
    session_id = uuid4()

    response = client.get(
        "/api/v1/conversations",
        params={"session_id": str(session_id)}
    )

    assert response.status_code == 200
    assert response.json() == []

    service.get_conversations_by_session.assert_called_once_with(
        session_id=session_id
    )

def test_get_conversations_service_failure(
    mock_conversation_service
):
    service = mock_conversation_service
    service.get_conversations_by_session.side_effect = RuntimeError(
        "Database failure"
    )

    response = client.get(
        "/api/v1/conversations",
        params={"session_id": str(uuid4())}
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Failed to retrieve conversations."
    )

def test_get_conversations_missing_session_id():
    response = client.get("/api/v1/conversations")

    assert response.status_code == 422

def test_get_conversation_messages_success(
    mock_conversation_service
):
    service = mock_conversation_service
    conversation_id = uuid4()
    session_id = uuid4()

    response = client.get(
        f"/api/v1/conversations/{conversation_id}/messages",
        params={"session_id": str(session_id)}
    )

    assert response.status_code == 200
    assert response.json() == []

    service.get_conversation_messages.assert_called_once_with(
        conversation_id=conversation_id,
        session_id=session_id
    )

def test_get_conversation_messages_not_found(
    mock_conversation_service
):
    service = mock_conversation_service
    service.get_conversation_messages.return_value = None

    response = client.get(
        f"/api/v1/conversations/{uuid4()}/messages",
        params={"session_id": str(uuid4())}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Conversation not found."

def test_get_conversation_messages_service_failure(
    mock_conversation_service
):
    service = mock_conversation_service
    service.get_conversation_messages.side_effect = RuntimeError(
        "Database failure"
    )

    response = client.get(
        f"/api/v1/conversations/{uuid4()}/messages",
        params={"session_id": str(uuid4())}
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Failed to retrieve conversation messages."
    )

def test_get_conversation_messages_missing_session_id():
    response = client.get(
        f"/api/v1/conversations/{uuid4()}/messages"
    )

    assert response.status_code == 422

def test_get_conversation_messages_invalid_uuid():
    response = client.get(
        "/api/v1/conversations/invalid-id/messages",
        params={"session_id": str(uuid4())}
    )

    assert response.status_code == 422
