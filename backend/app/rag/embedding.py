
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Load environment variables from backend/.env
BACKEND_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = BACKEND_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE, override=True)


# Embedding configuration
EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSION = 768


def get_genai_client() -> genai.Client:
    """
    Initialize Google Gen AI client using GEMINI_API_KEY.
    """

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is missing or empty in backend/.env."
        )

    return genai.Client(api_key=api_key)


def generate_embedding(
    text: str,
    task_type: str = "RETRIEVAL_DOCUMENT"
) -> list[float]:
    """
    Generate an embedding vector from text using Gemini.

    Args:
        text: Text to convert into an embedding.
        task_type: RETRIEVAL_DOCUMENT or RETRIEVAL_QUERY.

    Returns:
        A list of floating-point numbers.
    """

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Input text cannot be empty.")

    allowed_task_types = {
        "RETRIEVAL_DOCUMENT",
        "RETRIEVAL_QUERY",
    }

    if task_type not in allowed_task_types:
        raise ValueError(
            f"Unsupported task type: {task_type}"
        )

    client = get_genai_client()

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config=types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=EMBEDDING_DIMENSION,
        ),
    )

    if not response.embeddings:
        raise RuntimeError("Gemini returned an empty embedding response.")

    embedding = response.embeddings[0].values

    if not embedding:
        raise RuntimeError("Gemini returned an empty embedding vector.")

    if len(embedding) != EMBEDDING_DIMENSION:
        raise RuntimeError(
            f"Expected {EMBEDDING_DIMENSION} dimensions, "
            f"but received {len(embedding)}."
        )

    return [float(value) for value in embedding]


def generate_document_embedding(text: str) -> list[float]:
    """
    Generate an embedding for a product document.
    """

    return generate_embedding(
        text=text,
        task_type="RETRIEVAL_DOCUMENT",
    )


def generate_query_embedding(text: str) -> list[float]:
    """
    Generate an embedding for a user's search query.
    """

    return generate_embedding(
        text=text,
        task_type="RETRIEVAL_QUERY",
    )
