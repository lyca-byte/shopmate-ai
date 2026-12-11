
from app.ai.response_generator import generate_shopmate_response


def main():
    test_questions = [
        "Saya mencari laptop untuk desain grafis dan editing video.",
        "Apakah NovaBook Creator 16 cocok untuk programming?",
        "Saya mencari smartphone untuk fotografi.",
    ]

    print("=" * 60)
    print("SHOPMATE AI - RESPONSE GENERATOR TEST")
    print("=" * 60)

    for index, question in enumerate(test_questions, start=1):
        print(f"\nTest {index}")
        print(f"User Question: {question}")

        result = generate_shopmate_response(
            user_message=question,
            match_count=5,
        )

        print("\nRetrieved Products:")

        for product in result["retrieved_products"]:
            metadata = product["metadata"]

            print(
                f"- {metadata.get('name')} "
                f"(Similarity: {product['similarity']:.4f})"
            )

        print("\nShopMate AI Response:")
        print(result["answer"])

        print("\n" + "-" * 60)


if __name__ == "__main__":
    main()
