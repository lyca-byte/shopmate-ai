from types import SimpleNamespace
from unittest.mock import MagicMock
import pytest
from app.repositories.product_repository import ProductRepository

@pytest.fixture
def mock_supabase():
    supabase = MagicMock()
    query = MagicMock()

    supabase.table.return_value = query

    # Configure Supabase query chaining.
    query.select.return_value = query
    query.ilike.return_value = query
    query.or_.return_value = query
    query.gte.return_value = query
    query.lte.return_value = query
    query.eq.return_value = query
    query.order.return_value = query
    query.range.return_value = query
    query.limit.return_value = query

    return supabase, query

@pytest.fixture
def repository(mock_supabase):
    supabase, query = mock_supabase
    return ProductRepository(supabase)

def test_get_products_success(mock_supabase, repository):
    supabase, query = mock_supabase

    products = [
        {"id": "LAP-001", "name": "NovaBook Pro 14"},
        {"id": "LAP-002", "name": "QuantumBook Dev 14"}
    ]

    query.execute.return_value = SimpleNamespace(
        data=products,
        count=2
    )

    result = repository.get_products(
        page=1,
        page_size=10
    )

    assert result["items"] == products
    assert result["total"] == 2

    supabase.table.assert_called_once_with("products")
    query.select.assert_called_once_with("*", count="exact")
    query.order.assert_called_once_with("name")
    query.range.assert_called_once_with(0, 9)

def test_get_products_with_filters(mock_supabase, repository):
    _, query = mock_supabase

    query.execute.return_value = SimpleNamespace(
        data=[],
        count=0
    )

    result = repository.get_products(
        category="laptop",
        min_price=10000000,
        max_price=20000000,
        page=2,
        page_size=5
    )

    assert result == {
        "items": [],
        "total": 0
    }

    query.ilike.assert_called_once_with("category", "laptop")
    query.gte.assert_called_once_with("price", 10000000)
    query.lte.assert_called_once_with("price", 20000000)
    query.range.assert_called_once_with(5, 9)


def test_search_products_success(mock_supabase, repository):
    _, query = mock_supabase

    products = [
        {"id": "LAP-001", "name": "NovaBook Pro 14"}
    ]

    query.execute.return_value = SimpleNamespace(
        data=products,
        count=1
    )

    result = repository.search_products(
        query_text="NovaBook",
        page=1,
        page_size=10
    )

    assert result["items"] == products
    assert result["total"] == 1

    query.or_.assert_called_once_with(
        "name.ilike.%NovaBook%,"
        "brand.ilike.%NovaBook%,"
        "category.ilike.%NovaBook%,"
        "description.ilike.%NovaBook%"
    )

    query.range.assert_called_once_with(0, 9)


def test_get_product_by_id_success(mock_supabase, repository):
    _, query = mock_supabase

    product = {
        "id": "LAP-001",
        "name": "NovaBook Pro 14"
    }

    query.execute.return_value = SimpleNamespace(
        data=[product]
    )

    result = repository.get_product_by_id("LAP-001")

    assert result == product

    query.eq.assert_called_once_with("id", "LAP-001")
    query.limit.assert_called_once_with(1)

def test_get_product_by_id_not_found(mock_supabase, repository):
    _, query = mock_supabase

    query.execute.return_value = SimpleNamespace(
        data=[]
    )

    result = repository.get_product_by_id("UNKNOWN")

    assert result is None

def test_get_categories_success(mock_supabase, repository):
    _, query = mock_supabase

    query.execute.return_value = SimpleNamespace(
        data=[
            {"category": "laptop"},
            {"category": "smartphone"},
            {"category": "laptop"},
            {"category": "accessories"},
            {"category": None}
        ]
    )

    result = repository.get_categories()

    assert result == [
        "accessories",
        "laptop",
        "smartphone"
    ]

def test_get_products_handles_empty_response(mock_supabase, repository):
    _, query = mock_supabase

    query.execute.return_value = SimpleNamespace(
        data=None,
        count=None
    )

    result = repository.get_products()

    assert result == {
        "items": [],
        "total": 0
    }