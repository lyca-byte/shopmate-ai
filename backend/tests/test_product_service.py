from unittest.mock import MagicMock
import pytest
from app.services.product_service import ProductService

@pytest.fixture
def mock_repository():
    return MagicMock()

@pytest.fixture
def service(mock_repository):
    return ProductService(mock_repository)

def test_get_products_success(mock_repository, service):
    products = [
        {"id": "LAP-001", "name": "NovaBook Pro 14"},
        {"id": "LAP-002", "name": "QuantumBook Dev 14"}
    ]

    mock_repository.get_products.return_value = {
        "items": products,
        "total": 12
    }

    result = service.get_products(
        page=2,
        page_size=5
    )

    assert result["items"] == products
    assert result["total"] == 12
    assert result["page"] == 2
    assert result["page_size"] == 5
    assert result["total_pages"] == 3

    mock_repository.get_products.assert_called_once_with(
        category=None,
        min_price=None,
        max_price=None,
        page=2,
        page_size=5
    )

def test_get_products_empty_result(mock_repository, service):
    mock_repository.get_products.return_value = {
        "items": [],
        "total": 0
    }
    result = service.get_products()
    assert result["items"] == []
    assert result["total"] == 0
    assert result["total_pages"] == 0

def test_get_products_invalid_price_range(mock_repository, service):
    with pytest.raises(ValueError):
        service.get_products(
            min_price=20000000,
            max_price=10000000
        )
    mock_repository.get_products.assert_not_called()

def test_get_product_by_id(mock_repository, service):
    product = {
        "id": "LAP-001",
        "name": "NovaBook Pro 14"
    }
    mock_repository.get_product_by_id.return_value = product
    result = service.get_product_by_id("LAP-001")
    assert result == product
    mock_repository.get_product_by_id.assert_called_once_with(
        "LAP-001"
    )

def test_search_products_success(mock_repository, service):
    products = [
        {"id": "LAP-001", "name": "NovaBook Pro 14"}
    ]

    mock_repository.search_products.return_value = {
        "items": products,
        "total": 11
    }

    result = service.search_products(
        query_text="NovaBook",
        page=1,
        page_size=5
    )

    assert result["items"] == products
    assert result["total"] == 11
    assert result["page"] == 1
    assert result["page_size"] == 5
    assert result["total_pages"] == 3

    mock_repository.search_products.assert_called_once_with(
        query_text="NovaBook",
        page=1,
        page_size=5
    )

def test_get_categories(mock_repository, service):
    categories = [
        "accessories",
        "headphones",
        "laptop",
        "smartphone"
    ]
    mock_repository.get_categories.return_value = categories
    result = service.get_categories()

    assert result == {
        "categories": categories,
        "total": 4
    }

    mock_repository.get_categories.assert_called_once()