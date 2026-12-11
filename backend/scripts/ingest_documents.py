
import logging

from app.rag.ingestion import ingest_products


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)


if __name__ == "__main__":
    try:
        result = ingest_products()

        print("\n========== INGESTION SUMMARY ==========")
        print(f"Total products : {result['total']}")
        print(f"Processed      : {result['processed']}")
        print(f"Skipped        : {result['skipped']}")
        print(f"Failed         : {result['failed']}")
        print("=======================================")

    except Exception:
        logging.exception("Document ingestion failed.")
        raise
