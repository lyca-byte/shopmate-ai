
from app.ai.llm_client import generate_response
from app.ai.prompts import SHOPMATE_SYSTEM_PROMPT


def main():
    context = """
Product Name: NovaBook Creator 16
Brand: NovaWorks
Category: laptop
Price: Rp 17,499,000

Description:
Laptop simulasi dengan layar luas untuk desain,
editing, dan workload komputasi menengah.

Suitable For:
Video Editing, Graphic Design, Programming
"""

    test_questions = [
        "Apakah NovaBook Creator 16 cocok untuk desain grafis?",
        "Berapa harga NovaBook Creator 16?",
        "Apakah laptop ini memiliki RAM 32GB?",
    ]

    print("=" * 60)
    print("SHOPMATE AI - PROMPT TEST")
    print("=" * 60)

    for index, question in enumerate(test_questions, start=1):
        print(f"\nTest {index}")
        print(f"Question: {question}")

        response = generate_response(
            system_prompt=SHOPMATE_SYSTEM_PROMPT,
            user_message=question,
            context=context,
        )

        print(f"Response: {response}")
        print("-" * 60)


if __name__ == "__main__":
    main()
