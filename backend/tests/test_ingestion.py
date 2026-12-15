from types import SimpleNamespace
from unittest.mock import MagicMock, patch
import pytest
from app.rag.ingestion import (
    BATCH_SIZE,
    calculate_content_hash,
    fetch_all_records,
    fetch_existing_documents,
    save_product_document,
    update_document_metadata,
    ingest_products,
)

def test_calculate_content_hash():
    content = "Product Name: NovaBook Pro 14"

    result = calculate_content_hash(content)

    assert isinstance(result, str)
    assert len(result) == 64

    # Same content must produce the same hash.
    assert result == calculate_content_hash(content)

    # Different content must produce a different hash.
    assert result != calculate_content_hash("Different product")

@patch("app.rag.ingestion.get_supabase_client")
def test_fetch_all_records_success(mock_get_supabase):
    products = [
        {"id": "LAP-001"},
        {"id": "LAP-002"},
    ]

    mock_supabase = MagicMock()
    mock_supabase.table.return_value.select.return_value.range.return_value.execute.return_value = (
        SimpleNamespace(data=products)
    )

    mock_get_supabase.return_value = mock_supabase

    result = fetch_all_records("products")

    assert result == products

    mock_supabase.table.assert_called_once_with("products")

@patch("app.rag.ingestion.get_supabase_client")
def test_fetch_all_records_empty_response(mock_get_supabase):
    mock_supabase = MagicMock()
    mock_supabase.table.return_value.select.return_value.range.return_value.execute.return_value = (
        SimpleNamespace(data=None)
    )

    mock_get_supabase.return_value = mock_supabase

    result = fetch_all_records("products")

    assert result == []

@patch("app.rag.ingestion.get_supabase_client")
def test_fetch_all_records_pagination(mock_get_supabase):
    first_batch = [
        {"id": f"LAP-{index:04d}"}
        for index in range(BATCH_SIZE)
    ]

    second_batch = [
        {"id": "LAP-1001"}
    ]

    mock_supabase = MagicMock()
    mock_query = MagicMock()

    mock_supabase.table.return_value = mock_query
    mock_query.select.return_value = mock_query
    mock_query.range.return_value = mock_query

    mock_query.execute.side_effect = [
        SimpleNamespace(data=first_batch),
        SimpleNamespace(data=second_batch),
    ]

    mock_get_supabase.return_value = mock_supabase

    result = fetch_all_records("products")

    assert len(result) == BATCH_SIZE + 1
    assert result[0] == first_batch[0]
    assert result[-1] == second_batch[0]

    assert mock_query.range.call_count == 2

    assert mock_query.range.call_args_list[0].args == (
        0,
        BATCH_SIZE - 1
    )

    assert mock_query.range.call_args_list[1].args == (
        BATCH_SIZE,
        (BATCH_SIZE * 2) - 1
    )

@patch("app.rag.ingestion.fetch_all_records")
def test_fetch_existing_documents(mock_fetch):
    documents = [
        {
            "product_id": "LAP-001",
            "content_hash": "hash-001"
        },
        {
            "product_id": "LAP-002",
            "content_hash": "hash-002"
        },
        {
            "content_hash": "missing-product-id"
        }
    ]

    mock_fetch.return_value = documents

    result = fetch_existing_documents()

    assert len(result) == 2
    assert result["LAP-001"]["content_hash"] == "hash-001"
    assert result["LAP-002"]["content_hash"] == "hash-002"

    mock_fetch.assert_called_once_with("product_documents")

@patch("app.rag.ingestion.get_supabase_client")
def test_save_product_document(mock_get_supabase):
    mock_supabase = MagicMock()
    mock_get_supabase.return_value = mock_supabase

    payload = {
        "product_id": "LAP-001",
        "content": "Laptop for programming",
        "metadata": {"category": "laptop"},
        "content_hash": "test-hash",
        "embedding": "[0.1,0.2,0.3]",
    }

    save_product_document(
        product_id="LAP-001",
        content="Laptop for programming",
        metadata={"category": "laptop"},
        content_hash="test-hash",
        embedding=[0.1, 0.2, 0.3],
    )

    mock_supabase.table.assert_called_once_with("product_documents")

    mock_supabase.table.return_value.upsert.assert_called_once_with(
        payload,
        on_conflict="product_id"
    )

@patch("app.rag.ingestion.get_supabase_client")
def test_update_document_metadata(mock_get_supabase):
    mock_supabase = MagicMock()
    mock_get_supabase.return_value = mock_supabase

    metadata = {
        "name": "NovaBook Pro 14",
        "category": "laptop"
    }

    update_document_metadata(
        product_id="LAP-001",
        content="Updated product document",
        metadata=metadata,
    )

    mock_supabase.table.assert_called_once_with("product_documents")

    mock_supabase.table.return_value.update.assert_called_once_with({
        "content": "Updated product document",
        "metadata": metadata,
    })

    mock_supabase.table.return_value.update.return_value.eq.assert_called_once_with(
        "product_id",
        "LAP-001"
    )

@patch("app.rag.ingestion.fetch_existing_documents")
@patch("app.rag.ingestion.fetch_all_records")
def test_ingest_products_no_products(
    mock_fetch_products,
    mock_fetch_existing
):
    mock_fetch_products.return_value = []
    mock_fetch_existing.return_value = {}

    result = ingest_products()

    assert result == {
        "total": 0,
        "processed": 0,
        "skipped": 0,
        "failed": 0,
    }

    mock_fetch_existing.assert_not_called()

@patch("app.rag.ingestion.update_document_metadata")
@patch("app.rag.ingestion.generate_document_embedding")
@patch("app.rag.ingestion.fetch_existing_documents")
@patch("app.rag.ingestion.fetch_all_records")
def test_ingest_products_skips_unchanged_document(
    mock_fetch_products,
    mock_fetch_existing,
    mock_generate_embedding,
    mock_update_metadata,
):
    product = {
        "id": "LAP-001",
        "name": "NovaBook Pro 14",
        "brand": "NovaWorks",
        "category": "laptop",
        "price": 14999000,
        "description": "Laptop for programming.",
        "suitable_for": ["Programming"],
        "specifications": {"memory": "32GB"},
    }

    from app.rag.document_builder import build_product_document

    content = build_product_document(product)

    mock_fetch_products.return_value = [product]

    mock_fetch_existing.return_value = {
        "LAP-001": {
            "product_id": "LAP-001",
            "content_hash": calculate_content_hash(content),
        }
    }

    result = ingest_products()

    assert result == {
        "total": 1,
        "processed": 0,
        "skipped": 1,
        "failed": 0,
    }

    mock_update_metadata.assert_called_once()
    mock_generate_embedding.assert_not_called()


@patch("app.rag.ingestion.save_product_document")
@patch("app.rag.ingestion.generate_document_embedding")
@patch("app.rag.ingestion.fetch_existing_documents")
@patch("app.rag.ingestion.fetch_all_records")
def test_ingest_products_processes_new_document(
    mock_fetch_products,
    mock_fetch_existing,
    mock_generate_embedding,
    mock_save_document,
):
    product = {
        "id": "LAP-001",
        "name": "NovaBook Pro 14",
        "brand": "NovaWorks",
        "category": "laptop",
        "price": 14999000,
        "description": "Laptop for programming.",
        "suitable_for": ["Programming"],
        "specifications": {"memory": "32GB"},
    }

    mock_fetch_products.return_value = [product]
    mock_fetch_existing.return_value = {}
    mock_generate_embedding.return_value = [0.1, 0.2, 0.3]

    result = ingest_products()

    assert result == {
        "total": 1,
        "processed": 1,
        "skipped": 0,
        "failed": 0,
    }

    mock_generate_embedding.assert_called_once()
    mock_save_document.assert_called_once()

    save_kwargs = mock_save_document.call_args.kwargs

    assert save_kwargs["product_id"] == "LAP-001"
    assert save_kwargs["embedding"] == [0.1, 0.2, 0.3]
    assert save_kwargs["content_hash"]


@patch("app.rag.ingestion.generate_document_embedding")
@patch("app.rag.ingestion.fetch_existing_documents")
@patch("app.rag.ingestion.fetch_all_records")
def test_ingest_products_embedding_failure(
    mock_fetch_products,
    mock_fetch_existing,
    mock_generate_embedding,
):
    product = {
        "id": "LAP-001",
        "name": "NovaBook Pro 14",
        "brand": "NovaWorks",
        "category": "laptop",
        "price": 14999000,
        "description": "Laptop for programming.",
        "suitable_for": ["Programming"],
        "specifications": {"memory": "32GB"},
    }

    mock_fetch_products.return_value = [product]
    mock_fetch_existing.return_value = {}
    mock_generate_embedding.side_effect = RuntimeError(
        "Gemini embedding failed"
    )

    with pytest.raises(RuntimeError, match="Gemini embedding failed"):
        ingest_products()
