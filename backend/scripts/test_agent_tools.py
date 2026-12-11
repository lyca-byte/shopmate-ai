from app.agent.tools import (
    search_products,
    semantic_product_search,
    get_product_details,
    compare_products,
    recommend_products,
)


def main():
    print("=" * 60)
    print("SHOPMATE AI - AGENT TOOLS TEST")
    print("=" * 60)

    # Test 1: Keyword search
    print("\nTEST 1: Search Products")

    products = search_products(
        query="NovaBook",
        category="laptop",
    )

    print(f"Found {len(products)} products.")

    for product in products:
        print(f"- {product['id']}: {product['name']}")

    # Test 2: Semantic search
    print("\nTEST 2: Semantic Product Search")

    results = semantic_product_search(
        query="Laptop untuk desain grafis",
        match_count=3,
    )

    print(f"Found {len(results)} products.")

    for product in results:
        print(
            f"- {product['product_id']}: "
            f"{product['metadata'].get('name')} "
            f"(Similarity: {product['similarity']:.4f})"
        )

    # Test 3: Product details
    print("\nTEST 3: Get Product Details")

    product = get_product_details("LAP-003")

    if product:
        print(f"ID: {product['id']}")
        print(f"Name: {product['name']}")
        print(f"Price: Rp {product['price']:,}")
    else:
        print("Product not found.")

    # Test 4: Compare products
    print("\nTEST 4: Compare Products")

    comparison = compare_products(
        product_ids=["LAP-003", "LAP-017"]
    )

    print(f"Found {len(comparison)} products.")

    for product in comparison:
        print(f"- {product['id']}: {product['name']}")

    # Test 5: Product recommendations
    print("\nTEST 5: Recommend Products")

    recommendations = recommend_products(
        requirements="Laptop untuk programming dan desain grafis",
        budget=20_000_000,
        category="laptop",
        match_count=3,
    )

    print(f"Found {len(recommendations)} recommendations.")

    for product in recommendations:
        metadata = product["metadata"]

        print(
            f"- {metadata.get('name')}: "
            f"Rp {metadata.get('price'):,} "
            f"(Similarity: {product['similarity']:.4f})"
        )

    print("\n" + "=" * 60)
    print("AGENT TOOLS TEST COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()