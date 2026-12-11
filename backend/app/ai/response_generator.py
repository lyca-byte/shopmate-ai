# Combining retrieval result with llm to generate answer

from typing import Any
from app.ai.llm_client import generate_response
from app.ai.prompts import SHOPMATE_SYSTEM_PROMPT
from app.rag.retriever import semantic_search_products

def format_retrieved_context(
    products: list[dict[str, Any]],
) -> str:
    """
    Format retrieved product documents into LLM context.
    """
    if not products:
        return ""

    context_parts = []

    for index, product in enumerate(products, start=1):
        context_parts.append(
            f"""
Product Result {index}
Product ID: {product["product_id"]}
Similarity: {product["similarity"]:.4f}

{product["content"]}
""".strip()
        )

    return "\n\n---\n\n".join(context_parts)


def generate_shopmate_response(
    user_message: str,
    match_count: int = 5,
    filter_category: str | None = None,
) -> dict[str, Any]:
    """
    Retrieve relevant products and generate a grounded response.
    """
    if not isinstance(user_message, str) or not user_message.strip():
        raise ValueError("User message cannot be empty.")

    # Step 1: Retrieve relevant product documents.
    retrieved_products = semantic_search_products(
        query=user_message.strip(),
        match_count=match_count,
        filter_category=filter_category,
    )

    # Step 2: Format retrieved products.
    context = format_retrieved_context(retrieved_products)

    # Step 3: Generate response using Gemini.
    answer = generate_response(
        system_prompt=SHOPMATE_SYSTEM_PROMPT,
        user_message=user_message.strip(),
        context=context,
    )

    return {
        "answer": answer,
        "retrieved_products": retrieved_products,
        "total_retrieved": len(retrieved_products),
    }

# - semantic_search_products() search products based on user's request/query
# - format_retrieved_context() Compile search result into "context" that easy to read for Gemini
# - generate_response() create answer using the system prompt that has been created.
# - The function return answer as well as the product being retrieved so that the retrieval process can be checked.
