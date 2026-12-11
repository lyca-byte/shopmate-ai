
import hashlib
import logging
from typing import Any

from app.core.supabase import get_supabase_client
from app.rag.document_builder import (
    build_product_document,
    build_product_metadata,
)
from app.rag.embedding import generate_document_embedding


logger = logging.getLogger(__name__)

BATCH_SIZE = 1000


def calculate_content_hash(content: str) -> str:
    """
    Generate SHA-256 hash from document content.
    """

    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()


def fetch_all_records(table_name: str) -> list[dict[str, Any]]:
    """
    Retrieve all records from a Supabase table using pagination.
    """

    supabase = get_supabase_client()

    all_records = []
    offset = 0

    while True:
        response = (
            supabase.table(table_name)
            .select("*")
            .range(offset, offset + BATCH_SIZE - 1)
            .execute()
        )

        records = response.data or []
        all_records.extend(records)

        if len(records) < BATCH_SIZE:
            break

        offset += BATCH_SIZE

    return all_records


def fetch_existing_documents() -> dict[str, dict[str, Any]]:
    """
    Retrieve existing product documents and their content hashes.
    """

    documents = fetch_all_records("product_documents")

    return {
        document["product_id"]: document
        for document in documents
        if document.get("product_id")
    }


def save_product_document(
    product_id: str,
    content: str,
    metadata: dict[str, Any],
    content_hash: str,
    embedding: list[float],
) -> None:
    """
    Insert or update a product document in Supabase.
    """

    supabase = get_supabase_client()

    # pgvector accepts its textual vector representation.
    embedding_value = "[" + ",".join(
        str(value) for value in embedding
    ) + "]"

    payload = {
        "product_id": product_id,
        "content": content,
        "metadata": metadata,
        "content_hash": content_hash,
        "embedding": embedding_value,
    }

    (
        supabase.table("product_documents")
        .upsert(payload, on_conflict="product_id")
        .execute()
    )


def update_document_metadata(
    product_id: str,
    content: str,
    metadata: dict[str, Any],
) -> None:
    """
    Update document text and metadata without regenerating its embedding.
    """

    supabase = get_supabase_client()

    (
        supabase.table("product_documents")
        .update({
            "content": content,
            "metadata": metadata,
        })
        .eq("product_id", product_id)
        .execute()
    )


def ingest_products() -> dict[str, int]:
    """
    Generate and store embeddings for new or changed products.
    """

    logger.info("Starting product document ingestion...")

    products = fetch_all_records("products")

    if not products:
        logger.warning("No products found in Supabase.")
        return {
            "total": 0,
            "processed": 0,
            "skipped": 0,
            "failed": 0,
        }

    existing_documents = fetch_existing_documents()

    total = len(products)
    processed = 0
    skipped = 0

    logger.info("Found %s products.", total)
    logger.info(
        "Found %s existing product documents.",
        len(existing_documents),
    )

    for index, product in enumerate(products, start=1):
        product_id = product["id"]

        try:
            # Step 1: Build searchable document.
            content = build_product_document(product)

            # Step 2: Build product metadata.
            metadata = build_product_metadata(product)

            # Step 3: Calculate content hash.
            content_hash = calculate_content_hash(content)

            existing = existing_documents.get(product_id)

            # Step 4: Skip embedding if document content is unchanged.
            if existing and existing.get("content_hash") == content_hash:
                update_document_metadata(
                    product_id=product_id,
                    content=content,
                    metadata=metadata,
                )

                skipped += 1

                logger.info(
                    "[%s/%s] SKIPPED: %s (content unchanged)",
                    index,
                    total,
                    product_id,
                )

                continue

            # Step 5: Generate embedding.
            logger.info(
                "[%s/%s] Generating embedding: %s",
                index,
                total,
                product_id,
            )

            embedding = generate_document_embedding(content)

            # Step 6: Save document and embedding.
            save_product_document(
                product_id=product_id,
                content=content,
                metadata=metadata,
                content_hash=content_hash,
                embedding=embedding,
            )

            processed += 1

            logger.info(
                "[%s/%s] SUCCESS: %s",
                index,
                total,
                product_id,
            )

        except Exception:
            logger.exception(
                "[%s/%s] FAILED: %s",
                index,
                total,
                product_id,
            )
            raise

    result = {
        "total": total,
        "processed": processed,
        "skipped": skipped,
        "failed": 0,
    }

    logger.info("Ingestion completed.")
    logger.info("Total products: %s", total)
    logger.info("Processed: %s", processed)
    logger.info("Skipped: %s", skipped)

    return result
