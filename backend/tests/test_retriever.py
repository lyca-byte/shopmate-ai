from types import SimpleNamespace
from unittest.mock import MagicMock, patch
import pytest
from app.rag.retriever import semantic_search_products

@patch("app.rag.retriever.get_supabase_client")
@patch("app.rag.retriever.generate_query_embedding")
def test_semantic_search_products_success(
    mock_generate_embedding,
    mock_get_supabase
):
    embedding = [0.1, 0.2, 0.3]

    products = [
        {
            "product_id": "LAP-001",
            "content": "Laptop for programming",
            "metadata": {"category": "laptop"},
            "similarity": 0.92
        }
    ]

    mock_generate_embedding.return_value = embedding

    mock_supabase = MagicMock()
    mock_supabase.rpc.return_value.execute.return_value = SimpleNamespace(
        data=products
    )
    mock_get_supabase.return_value = mock_supabase

    result = semantic_search_products(
        query="Laptop for programming",
        match_count=5
    )

    assert result == [
        {
            "product_id": "LAP-001",
            "content": "Laptop for programming",
            "metadata": {"category": "laptop"},
            "similarity": 0.92
        }
    ]

    mock_generate_embedding.assert_called_once_with(
        "Laptop for programming"
    )

    mock_supabase.rpc.assert_called_once_with(
        "match_product_documents",
        {
            "query_embedding": "[0.1,0.2,0.3]",
            "match_count": 5,
            "filter_category": None
        }
    )

@pytest.mark.parametrize(
    "query",
    [
        "",
        "   ",
        None,
        123,
        []
    ]
)
def test_semantic_search_products_invalid_query(query):
    with pytest.raises(ValueError, match="Search query cannot be empty"):
        semantic_search_products(query=query)

@pytest.mark.parametrize(
    "match_count",
    [
        0,
        -1
    ]
)
def test_semantic_search_products_invalid_match_count(match_count):
    with pytest.raises(ValueError, match="match_count must be at least 1"):
        semantic_search_products(
            query="Laptop for programming",
            match_count=match_count
        )

@patch("app.rag.retriever.get_supabase_client")
@patch("app.rag.retriever.generate_query_embedding")

def test_semantic_search_products_with_category_filter(
    mock_generate_embedding,
    mock_get_supabase
):
    mock_generate_embedding.return_value = [0.1, 0.2]

    mock_supabase = MagicMock()
    mock_supabase.rpc.return_value.execute.return_value = SimpleNamespace(
        data=[]
    )
    mock_get_supabase.return_value = mock_supabase

    result = semantic_search_products(
        query="Laptop for programming",
        match_count=3,
        filter_category="laptop"
    )

    assert result == []

    mock_supabase.rpc.assert_called_once_with(
        "match_product_documents",
        {
            "query_embedding": "[0.1,0.2]",
            "match_count": 3,
            "filter_category": "laptop"
        }
    )


@patch("app.rag.retriever.get_supabase_client")
@patch("app.rag.retriever.generate_query_embedding")
def test_semantic_search_products_empty_response(
    mock_generate_embedding,
    mock_get_supabase
):
    mock_generate_embedding.return_value = [0.1, 0.2]

    mock_supabase = MagicMock()
    mock_supabase.rpc.return_value.execute.return_value = SimpleNamespace(
        data=None
    )
    mock_get_supabase.return_value = mock_supabase

    result = semantic_search_products(
        query="Laptop"
    )

    assert result == []

@patch("app.rag.retriever.get_supabase_client")
@patch("app.rag.retriever.generate_query_embedding")
def test_semantic_search_products_converts_similarity_to_float(
    mock_generate_embedding,
    mock_get_supabase
):
    mock_generate_embedding.return_value = [0.1, 0.2]

    products = [
        {
            "product_id": "LAP-001",
            "content": "Laptop for programming",
            "metadata": {},
            "similarity": "0.85"
        }
    ]

    mock_supabase = MagicMock()
    mock_supabase.rpc.return_value.execute.return_value = SimpleNamespace(
        data=products
    )
    mock_get_supabase.return_value = mock_supabase

    result = semantic_search_products(
        query="Laptop"
    )

    assert result[0]["similarity"] == 0.85
    assert isinstance(result[0]["similarity"], float)