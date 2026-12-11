# Connecting backend with Gemini LLM
# This project use gemini-3.5-flash-lite

from google.genai import types

from app.rag.embedding import get_genai_client


LLM_MODEL = "gemini-3.5-flash-lite"

def generate_response(
    system_prompt: str,
    user_message: str,
    context: str = "",
) -> str:
    """
    Generate an LLM response using Gemini.

    Args:
        system_prompt: Instructions for the LLM.
        user_message: User's question.
        context: Retrieved product information.

    Returns:
        Generated response text.
    """
    if not system_prompt.strip():
        raise ValueError("System prompt cannot be empty.")

    if not user_message.strip():
        raise ValueError("User message cannot be empty.")

    client = get_genai_client()

    prompt = f"""
Retrieved Product Context:
{context if context.strip() else "No product context available."}

User Question:
{user_message}
""".strip()

    response = client.models.generate_content(
        model=LLM_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.2,
            max_output_tokens=1024,
        ),
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    return response.text.strip()
