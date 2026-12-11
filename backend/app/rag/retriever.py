
from typing import Any, Optional

from app.core.supabase import get_supabase_client
from app.rag.embedding import generate_query_embedding


def semantic_search_products(
    query: str,
    match_count: int = 5,
    filter_category: Optional[str] = None,
) -> list[dict[str, Any]]:
    """
    Search product documents using semantic similarity.

    Args:
        query: Natural language search query.
        match_count: Maximum number of results.
        filter_category: Optional product category filter.

    Returns:
        List of matching product documents with similarity scores.
    """
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if match_count < 1:
        raise ValueError("match_count must be at least 1.")

    query_embedding = generate_query_embedding(query.strip())

    supabase = get_supabase_client()

    embedding_value = (
        "[" + ",".join(str(value) for value in query_embedding) + "]"
    )

    response = supabase.rpc(
        "match_product_documents",
        {
            "query_embedding": embedding_value,
            "match_count": match_count,
            "filter_category": filter_category,
        },
    ).execute()

    results = response.data or []

    return [
        {
            "product_id": item["product_id"],
            "content": item["content"],
            "metadata": item["metadata"],
            "similarity": float(item["similarity"]),
        }
        for item in results
    ]
