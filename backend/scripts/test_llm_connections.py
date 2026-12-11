from app.ai.llm_client import generate_response


def main():
    system_prompt = """
You are ShopMate AI, a product recommendation assistant.

Answer the user's question clearly and concisely.
Use the provided product context as your source of information.
Do not invent product specifications or prices.
If information is unavailable, state that it is not available.
"""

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

    user_message = (
        "Apakah NovaBook Creator 16 cocok untuk desain grafis?"
    )

    print("=" * 60)
    print("SHOPMATE AI - LLM CONNECTION TEST")
    print("=" * 60)

    print(f"User Question: {user_message}\n")

    response = generate_response(
        system_prompt=system_prompt,
        user_message=user_message,
        context=context,
    )

    print("Gemini Response:")
    print(response)

    print("\n" + "=" * 60)
    print("LLM TEST COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
