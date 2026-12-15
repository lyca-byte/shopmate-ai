from unittest.mock import MagicMock, patch
import pytest
from pydantic import ValidationError
from app.agent.tools import (
    normalize_category,
    search_products,
    semantic_product_search,
    get_product_details,
    compare_products,
    recommend_products,
)

# NORMALIZE CATEGORY
@pytest.mark.parametrize(
    "category, expected",
    [
        ("Laptop", "laptop"),
        ("Laptops", "laptop"),
        ("Smartphone", "smartphone"),
        ("Smartphones", "smartphone"),
        ("Headphone", "headphones"),
        ("Headphones", "headphones"),
        ("Accessory", "accessories"),
        ("Accessories", "accessories"),
        ("  LAPTOP  ", "laptop"),
        (None, None),
        ("Tablet", "tablet"),
    ],
)
def test_normalize_category(category, expected):
    assert normalize_category(category) == expected

# SEARCH PRODUCTS
@patch("app.agent.tools.get_supabase_client")
def test_search_products_success(mock_get_supabase):
    expected_products = [
        {"id": "LAP-001", "name": "NovaBook Pro 14"}
    ]

    mock_supabase = MagicMock()
    mock_get_supabase.return_value = mock_supabase

    mock_supabase.table.return_value.select.return_value.ilike.return_value.order.return_value.limit.return_value.execute.return_value.data = (
        expected_products
    )

    result = search_products(query="NovaBook")
    assert result == expected_products
    mock_supabase.table.assert_called_once_with("products")


@patch("app.agent.tools.get_supabase_client")
def test_search_products_with_filters(mock_get_supabase):
    expected_products = [
        {"id": "LAP-001", "name": "NovaBook Pro 14"}
    ]

    mock_supabase = MagicMock()
    mock_get_supabase.return_value = mock_supabase

    table = mock_supabase.table.return_value
    select = table.select.return_value

    name_filter = select.ilike.return_value
    category_filter = name_filter.ilike.return_value
    min_price_filter = category_filter.gte.return_value
    max_price_filter = min_price_filter.lte.return_value

    max_price_filter.order.return_value.limit.return_value.execute.return_value.data = (
        expected_products
    )

    result = search_products(
        query="NovaBook",
        category="Laptops",
        min_price=10_000_000,
        max_price=20_000_000,
    )

    assert result == expected_products

    mock_supabase.table.assert_called_once_with("products")
    select.ilike.assert_called_once_with("name", "%NovaBook%")
    name_filter.ilike.assert_called_once_with("category", "laptop")
    category_filter.gte.assert_called_once_with("price", 10_000_000)
    min_price_filter.lte.assert_called_once_with("price", 20_000_000)


@patch("app.agent.tools.get_supabase_client")
def test_search_products_empty_result(mock_get_supabase):
    mock_supabase = MagicMock()
    mock_get_supabase.return_value = mock_supabase
    mock_supabase.table.return_value.select.return_value.ilike.return_value.order.return_value.limit.return_value.execute.return_value.data = None
    result = search_products(query="UnknownProduct")
    assert result == []

@patch("app.agent.tools.get_supabase_client")
def test_search_products_invalid_query(mock_get_supabase):
    with pytest.raises(ValidationError):
        search_products(query="   ")
    mock_get_supabase.assert_not_called()

@patch("app.agent.tools.get_supabase_client")
def test_search_products_invalid_price_range(mock_get_supabase):
    with pytest.raises(ValidationError):
        search_products(
            query="NovaBook",
            min_price=20_000_000,
            max_price=10_000_000,
        )
    mock_get_supabase.assert_not_called()

# SEMANTIC PRODUCT SEARCH
@patch("app.agent.tools.semantic_search_products")
def test_semantic_product_search_success(mock_semantic_search):
    expected_products = [
        {"id": "LAP-003", "name": "NovaBook Creator 16"}
    ]
    mock_semantic_search.return_value = expected_products
    result = semantic_product_search(
        query="laptop untuk desain grafis",
        match_count=5,
        filter_category="Laptops",
    )
    assert result == expected_products
    mock_semantic_search.assert_called_once_with(
        query="laptop untuk desain grafis",
        match_count=5,
        filter_category="laptop",
    )

@patch("app.agent.tools.semantic_search_products")
def test_semantic_product_search_default_parameters(mock_semantic_search):
    mock_semantic_search.return_value = []

    result = semantic_product_search(
        query="laptop untuk programming"
    )

    assert result == []

    mock_semantic_search.assert_called_once_with(
        query="laptop untuk programming",
        match_count=5,
        filter_category=None,
    )

def test_semantic_product_search_invalid_match_count():
    with pytest.raises(ValidationError):
        semantic_product_search(
            query="laptop",
            match_count=0,
        )

# GET PRODUCT DETAILS
@patch("app.agent.tools.get_supabase_client")
def test_get_product_details_success(mock_get_supabase):
    expected_product = {
        "id": "LAP-001",
        "name": "NovaBook Pro 14",
    }

    mock_supabase = MagicMock()
    mock_get_supabase.return_value = mock_supabase
    mock_supabase.table.return_value.select.return_value.eq.return_value.limit.return_value.execute.return_value.data = [
        expected_product
    ]

    result = get_product_details("LAP-001")
    assert result == expected_product
    mock_supabase.table.assert_called_once_with("products")

@patch("app.agent.tools.get_supabase_client")
def test_get_product_details_not_found(mock_get_supabase):
    mock_supabase = MagicMock()
    mock_get_supabase.return_value = mock_supabase
    mock_supabase.table.return_value.select.return_value.eq.return_value.limit.return_value.execute.return_value.data = []
    result = get_product_details("LAP-999")
    assert result is None

def test_get_product_details_invalid_id():
    with pytest.raises(ValidationError):
        get_product_details("")

# COMPARE PRODUCTS
@patch("app.agent.tools.get_supabase_client")
def test_compare_products_success(mock_get_supabase):
    product_1 = {"id": "LAP-001", "name": "NovaBook Pro 14"}
    product_2 = {"id": "LAP-002", "name": "QuantumBook Dev 14"}

    mock_supabase = MagicMock()
    mock_get_supabase.return_value = mock_supabase

    # Supabase can return records in a different order.
    mock_supabase.table.return_value.select.return_value.in_.return_value.execute.return_value.data = [
        product_2,
        product_1,
    ]

    result = compare_products(
        ["LAP-001", "LAP-002"]
    )

    assert result == [product_1, product_2]

@patch("app.agent.tools.get_supabase_client")
def test_compare_products_unknown_id(mock_get_supabase):
    product_1 = {"id": "LAP-001", "name": "NovaBook Pro 14"}

    mock_supabase = MagicMock()
    mock_get_supabase.return_value = mock_supabase

    mock_supabase.table.return_value.select.return_value.in_.return_value.execute.return_value.data = [
        product_1
    ]

    result = compare_products(
        ["LAP-001", "LAP-999"]
    )

    assert result == [product_1]

def test_compare_products_invalid_number_of_ids():
    with pytest.raises(ValidationError):
        compare_products(["LAP-001"])

def test_compare_products_duplicate_ids():
    with pytest.raises(ValidationError):
        compare_products(["LAP-001", "LAP-001"])

# RECOMMEND PRODUCTS
@patch("app.agent.tools.semantic_search_products")
def test_recommend_products_with_budget(mock_semantic_search):
    mock_semantic_search.return_value = [
        {
            "id": "LAP-001",
            "metadata": {"price": 12_000_000},
        },
        {
            "id": "LAP-002",
            "metadata": {"price": 18_000_000},
        },
        {
            "id": "LAP-003",
            "metadata": {"price": 22_000_000},
        },
        {
            "id": "LAP-004",
            "metadata": {},
        },
    ]

    result = recommend_products(
        requirements="laptop untuk programming",
        budget=20_000_000,
        category="Laptops",
        match_count=5,
    )

    assert [item["id"] for item in result] == [
        "LAP-001",
        "LAP-002",
    ]

    mock_semantic_search.assert_called_once_with(
        query="laptop untuk programming",
        match_count=10,
        filter_category="laptop",
    )

@patch("app.agent.tools.semantic_search_products")
def test_recommend_products_without_budget(mock_semantic_search):
    expected_products = [
        {"id": "LAP-001"},
        {"id": "LAP-002"},
    ]

    mock_semantic_search.return_value = expected_products

    result = recommend_products(
        requirements="laptop untuk programming",
        match_count=2,
    )

    assert result == expected_products

    mock_semantic_search.assert_called_once_with(
        query="laptop untuk programming",
        match_count=2,
        filter_category=None,
    )

@patch("app.agent.tools.semantic_search_products")
def test_recommend_products_respects_match_count(mock_semantic_search):
    mock_semantic_search.return_value = [
        {"id": "LAP-001", "metadata": {"price": 10_000_000}},
        {"id": "LAP-002", "metadata": {"price": 12_000_000}},
        {"id": "LAP-003", "metadata": {"price": 14_000_000}},
    ]

    result = recommend_products(
        requirements="laptop untuk programming",
        budget=20_000_000,
        match_count=2,
    )

    assert len(result) == 2

def test_recommend_products_invalid_budget():
    with pytest.raises(ValidationError):
        recommend_products(
            requirements="laptop untuk programming",
            budget=-1,
        )

def test_recommend_products_invalid_match_count():
    with pytest.raises(ValidationError):
        recommend_products(
            requirements="laptop untuk programming",
            match_count=0,
        )