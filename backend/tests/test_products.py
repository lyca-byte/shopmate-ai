from datetime import datetime, timezone
from unittest.mock import MagicMock
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.api.routes.products import get_product_service

client = TestClient(app)

@pytest.fixture
def mock_product_service():
    service = MagicMock()

    service.get_products.return_value = {
        "items": [],
        "total": 0,
        "page": 1,
        "page_size": 10,
        "total_pages": 0
    }

    service.search_products.return_value = {
        "items": [],
        "total": 0,
        "page": 1,
        "page_size": 10,
        "total_pages": 0
    }

    service.get_categories.return_value = {
        "categories": ["accessories", "headphones", "laptop", "smartphone"],
        "total": 4
    }

    service.get_product_by_id.return_value = None

    app.dependency_overrides[get_product_service] = lambda: service

    yield service

    app.dependency_overrides.clear()

@pytest.fixture
def sample_product():
    now = datetime.now(timezone.utc).isoformat()

    return {
        "id": "LAP-001",
        "name": "NovaBook Pro 14",
        "slug": "novabook-pro-14",
        "brand": "NovaWorks",
        "category": "laptop",
        "price": 14999000,
        "description": "Laptop for software development.",
        "image_url": None,
        "specifications": {
            "processor": "Intel Core i7",
            "ram": "16GB"
        },
        "suitable_for": ["Programming", "Productivity"],
        "created_at": now,
        "updated_at": now
    }

def test_get_products_success(mock_product_service):
    response = client.get("/api/v1/products")

    assert response.status_code == 200
    assert response.json()["items"] == []
    assert response.json()["total"] == 0

    mock_product_service.get_products.assert_called_once_with(
        category=None,
        min_price=None,
        max_price=None,
        page=1,
        page_size=10
    )

def test_get_products_with_filters(mock_product_service):
    response = client.get(
        "/api/v1/products",
        params={
            "category": "laptop",
            "min_price": 10000000,
            "max_price": 20000000,
            "page": 2,
            "page_size": 5
        }
    )

    assert response.status_code == 200

    mock_product_service.get_products.assert_called_once_with(
        category="laptop",
        min_price=10000000,
        max_price=20000000,
        page=2,
        page_size=5
    )

def test_get_products_invalid_price_range(mock_product_service):
    mock_product_service.get_products.side_effect = ValueError(
        "min_price cannot be greater than max_price."
    )

    response = client.get(
        "/api/v1/products",
        params={
            "min_price": 20000000,
            "max_price": 10000000
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "min_price cannot be greater than max_price."
    )

def test_get_products_invalid_pagination(mock_product_service):
    response = client.get(
        "/api/v1/products",
        params={
            "page": 0,
            "page_size": 101
        }
    )

    assert response.status_code == 422
    mock_product_service.get_products.assert_not_called()

def test_search_products_success(mock_product_service):
    response = client.get(
        "/api/v1/products/search",
        params={"q": "NovaBook"}
    )

    assert response.status_code == 200
    assert response.json()["items"] == []

    mock_product_service.search_products.assert_called_once_with(
        query_text="NovaBook",
        page=1,
        page_size=10
    )

def test_search_products_invalid_query(mock_product_service):
    response = client.get(
        "/api/v1/products/search",
        params={"q": ""}
    )

    assert response.status_code == 422
    mock_product_service.search_products.assert_not_called()

def test_get_product_by_id_success(
    mock_product_service,
    sample_product
):
    mock_product_service.get_product_by_id.return_value = sample_product

    response = client.get("/api/v1/products/LAP-001")

    assert response.status_code == 200
    assert response.json()["id"] == "LAP-001"
    assert response.json()["name"] == "NovaBook Pro 14"

def test_get_product_by_id_not_found(mock_product_service):
    mock_product_service.get_product_by_id.return_value = None

    response = client.get("/api/v1/products/UNKNOWN")

    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found."

def test_get_categories_success(mock_product_service):
    response = client.get("/api/v1/categories")

    assert response.status_code == 200
    assert response.json() == {
        "categories": [
            "accessories",
            "headphones",
            "laptop",
            "smartphone"
        ],
        "total": 4
    }

    mock_product_service.get_categories.assert_called_once()