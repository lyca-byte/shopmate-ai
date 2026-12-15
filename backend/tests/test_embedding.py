
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from app.rag.embedding import (
    EMBEDDING_DIMENSION,
    EMBEDDING_MODEL,
    generate_document_embedding,
    generate_embedding,
    generate_query_embedding,
    get_genai_client,
)


@pytest.fixture
def mock_genai_client():
    client = MagicMock()

    embedding_values = [0.1] * EMBEDDING_DIMENSION

    client.models.embed_content.return_value = SimpleNamespace(
        embeddings=[
            SimpleNamespace(values=embedding_values)
        ]
    )

    return client


def test_generate_embedding_success(mock_genai_client):
    with patch(
        "app.rag.embedding.get_genai_client",
        return_value=mock_genai_client
    ):
        result = generate_embedding(
            text="Laptop untuk desain grafis",
            task_type="RETRIEVAL_QUERY"
        )

    assert isinstance(result, list)
    assert len(result) == EMBEDDING_DIMENSION
    assert all(isinstance(value, float) for value in result)

    mock_genai_client.models.embed_content.assert_called_once()

    call_args = mock_genai_client.models.embed_content.call_args

    assert call_args.kwargs["model"] == EMBEDDING_MODEL
    assert call_args.kwargs["contents"] == "Laptop untuk desain grafis"
    assert call_args.kwargs["config"].task_type == "RETRIEVAL_QUERY"
    assert (
        call_args.kwargs["config"].output_dimensionality
        == EMBEDDING_DIMENSION
    )


@pytest.mark.parametrize(
    "invalid_text",
    [
        "",
        "   ",
        None,
        123,
        [],
    ]
)
def test_generate_embedding_invalid_text(invalid_text):
    with pytest.raises(ValueError, match="Input text cannot be empty"):
        generate_embedding(invalid_text)


def test_generate_embedding_unsupported_task_type():
    with pytest.raises(ValueError, match="Unsupported task type"):
        generate_embedding(
            text="Laptop untuk programming",
            task_type="CLASSIFICATION"
        )


def test_generate_embedding_empty_response(mock_genai_client):
    mock_genai_client.models.embed_content.return_value = SimpleNamespace(
        embeddings=[]
    )

    with patch(
        "app.rag.embedding.get_genai_client",
        return_value=mock_genai_client
    ):
        with pytest.raises(
            RuntimeError,
            match="Gemini returned an empty embedding response"
        ):
            generate_embedding("Laptop gaming")


def test_generate_embedding_empty_vector(mock_genai_client):
    mock_genai_client.models.embed_content.return_value = SimpleNamespace(
        embeddings=[
            SimpleNamespace(values=[])
        ]
    )

    with patch(
        "app.rag.embedding.get_genai_client",
        return_value=mock_genai_client
    ):
        with pytest.raises(
            RuntimeError,
            match="Gemini returned an empty embedding vector"
        ):
            generate_embedding("Laptop gaming")


def test_generate_embedding_invalid_dimension(mock_genai_client):
    mock_genai_client.models.embed_content.return_value = SimpleNamespace(
        embeddings=[
            SimpleNamespace(values=[0.1] * 100)
        ]
    )

    with patch(
        "app.rag.embedding.get_genai_client",
        return_value=mock_genai_client
    ):
        with pytest.raises(
            RuntimeError,
            match="Expected 768 dimensions"
        ):
            generate_embedding("Laptop gaming")


def test_generate_document_embedding(mock_genai_client):
    with patch(
        "app.rag.embedding.generate_embedding",
        return_value=[0.1] * EMBEDDING_DIMENSION
    ) as mock_generate:
        result = generate_document_embedding("Product document")

    assert len(result) == EMBEDDING_DIMENSION

    mock_generate.assert_called_once_with(
        text="Product document",
        task_type="RETRIEVAL_DOCUMENT"
    )


def test_generate_query_embedding(mock_genai_client):
    with patch(
        "app.rag.embedding.generate_embedding",
        return_value=[0.1] * EMBEDDING_DIMENSION
    ) as mock_generate:
        result = generate_query_embedding("Laptop untuk AI")

    assert len(result) == EMBEDDING_DIMENSION

    mock_generate.assert_called_once_with(
        text="Laptop untuk AI",
        task_type="RETRIEVAL_QUERY"
    )


def test_get_genai_client_missing_api_key():
    with patch(
        "app.rag.embedding.os.getenv",
        return_value=None
    ):
        with pytest.raises(
            RuntimeError,
            match="GEMINI_API_KEY is missing"
        ):
            get_genai_client()
