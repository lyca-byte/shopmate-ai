
import json
import logging

from app.rag.retriever import semantic_search_products


logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s | %(message)s",
)


def main():
    query = "Saya mencari laptop untuk desain grafis dan editing video."

    print("=" * 60)
    print("SEMANTIC PRODUCT SEARCH")
    print("=" * 60)
    print(f"Query: {query}\n")

    results = semantic_search_products(
        query=query,
        match_count=5,
    )

    if not results:
        print("No matching products found.")
        return

    print(f"Found {len(results)} matching products.\n")

    for index, item in enumerate(results, start=1):
        metadata = item["metadata"]

        print(f"--- Result {index} ---")
        print(f"Product ID : {item['product_id']}")
        print(f"Name       : {metadata.get('name')}")
        print(f"Category   : {metadata.get('category')}")
        print(f"Price      : Rp {metadata.get('price', 0):,}")
        print(f"Similarity : {item['similarity']:.4f}")
        print(f"Content    : {item['content'][:250]}...")
        print()


if __name__ == "__main__":
    main()
