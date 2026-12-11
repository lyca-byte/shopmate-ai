from typing import Any

from app.core.supabase import get_supabase_client
from app.rag.retriever import semantic_search_products
from app.agent.schemas import (
    SearchProductsInput,
    SemanticProductSearchInput,
    GetProductDetailsInput,
    CompareProductsInput,
    RecommendProductsInput,
)

def normalize_category(category: str | None) -> str | None:
    if category is None:
        return None

    normalized = category.strip().lower()

    category_aliases = {
        "laptops": "laptop",
        "laptop": "laptop",
        "smartphones": "smartphone",
        "smartphone": "smartphone",
        "headphone": "headphones",
        "headphones": "headphones",
        "accessory": "accessories",
        "accessories": "accessories",
    }

    return category_aliases.get(normalized, normalized)

def search_products(
    query: str,
    category: str | None = None,
    min_price: int | None = None,
    max_price: int | None = None,
) -> list[dict[str, Any]]:
    """Search products using product name and optional filters."""

    params = SearchProductsInput(
        query=query,
        category=category,
        min_price=min_price,
        max_price=max_price,
    )

    supabase = get_supabase_client()

    request = (
        supabase.table("products")
        .select("*")
        .ilike("name", f"%{params.query}%")
    )

    normalized_category = normalize_category(params.category)
    if normalized_category:
        request = request.ilike("category", normalized_category)

    if params.min_price is not None:
        request = request.gte("price", params.min_price)

    if params.max_price is not None:
        request = request.lte("price", params.max_price)

    response = request.order("name").limit(10).execute()

    return response.data or []

def semantic_product_search(
    query: str,
    match_count: int = 5,
    filter_category: str | None = None,
) -> list[dict[str, Any]]:
    """Search products using semantic similarity."""

    params = SemanticProductSearchInput(
        query=query,
        match_count=match_count,
        filter_category=filter_category,
    )

    return semantic_search_products(
        query=params.query,
        match_count=params.match_count,
        filter_category=normalize_category(params.filter_category),
    )

def get_product_details(
    product_id: str,
) -> dict[str, Any] | None:
    """Retrieve product details using its product ID."""

    params = GetProductDetailsInput(product_id=product_id)

    supabase = get_supabase_client()

    response = (
        supabase.table("products")
        .select("*")
        .eq("id", params.product_id)
        .limit(1)
        .execute()
    )

    if not response.data:
        return None

    return response.data[0]

def compare_products(
    product_ids: list[str],
) -> list[dict[str, Any]]:
    """Retrieve multiple products for comparison."""

    params = CompareProductsInput(product_ids=product_ids)

    supabase = get_supabase_client()

    response = (
        supabase.table("products")
        .select("*")
        .in_("id", params.product_ids)
        .execute()
    )

    products = response.data or []

    # Preserve the order of the requested product IDs.
    product_map = {
        product["id"]: product
        for product in products
    }

    return [
        product_map[product_id]
        for product_id in params.product_ids
        if product_id in product_map
    ]

def recommend_products(
    requirements: str,
    budget: int | None = None,
    category: str | None = None,
    match_count: int = 5,
) -> list[dict[str, Any]]:
    """Recommend products based on user requirements and budget."""

    params = RecommendProductsInput(
        requirements=requirements,
        budget=budget,
        category=category,
        match_count=match_count,
    )

    results = semantic_search_products(
        query=params.requirements,
        match_count=10 if params.budget is not None else params.match_count,
        filter_category=normalize_category(params.category),
)

    if params.budget is not None:
        results = [
            item
            for item in results
            if item.get("metadata", {}).get("price") is not None
            and item["metadata"]["price"] <= params.budget
        ]

    return results[:params.match_count]