from pydantic import ValidationError

from app.agent.schemas import (
    SearchProductsInput,
    SemanticProductSearchInput,
    GetProductDetailsInput,
    CompareProductsInput,
    RecommendProductsInput,
)

def test_valid_inputs():
    print("TEST 1: Valid inputs")

    search = SearchProductsInput(
        query="laptop",
        category="laptop",
        min_price=10_000_000,
        max_price=20_000_000,
    )

    semantic = SemanticProductSearchInput(
        query="Laptop untuk desain grafis",
        match_count=5,
    )

    detail = GetProductDetailsInput(
        product_id="LAP-003"
    )

    comparison = CompareProductsInput(
        product_ids=["LAP-003", "LAP-017"]
    )

    recommendation = RecommendProductsInput(
        requirements="Laptop untuk programming",
        budget=20_000_000,
    )

    print("All valid inputs accepted.")
    print(f"Search query: {search.query}")
    print(f"Semantic query: {semantic.query}")
    print(f"Product ID: {detail.product_id}")
    print(f"Comparison IDs: {comparison.product_ids}")
    print(f"Recommendation: {recommendation.requirements}")

def test_invalid_inputs():
    print("\nTEST 2: Invalid inputs")

    invalid_cases = [
        (
            "Empty search query",
            lambda: SearchProductsInput(query="   "),
        ),
        (
            "Invalid price range",
            lambda: SearchProductsInput(
                query="laptop",
                min_price=20_000_000,
                max_price=10_000_000,
            ),
        ),
        (
            "Too many semantic results",
            lambda: SemanticProductSearchInput(
                query="laptop",
                match_count=20,
            ),
        ),
        (
            "Only one comparison product",
            lambda: CompareProductsInput(
                product_ids=["LAP-003"]
            ),
        ),
        (
            "Duplicate product IDs",
            lambda: CompareProductsInput(
                product_ids=["LAP-003", "LAP-003"]
            ),
        ),
    ]

    for name, test_function in invalid_cases:
        try:
            test_function()
            print(f"FAILED: {name}")
        except ValidationError:
            print(f"PASSED: {name} rejected")

if __name__ == "__main__":
    print("=" * 60)
    print("SHOPMATE AI - AGENT SCHEMA TEST")
    print("=" * 60)

    test_valid_inputs()
    test_invalid_inputs()

    print("\nSchema testing completed.")
