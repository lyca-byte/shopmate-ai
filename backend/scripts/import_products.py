
import json
import logging
from pathlib import Path
from typing import Any

from app.core.supabase import get_supabase_client


# Project directory:
# D:\Mini_Project\shopmate-ai
PROJECT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_DIR / "data" / "products"

JSON_FILES = [
    "laptops.json",
    "smartphones.json",
    "headphones.json",
    "accessories.json",
]

BATCH_SIZE = 50

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)

logger = logging.getLogger(__name__)


def load_json_file(file_path: Path) -> list[dict[str, Any]]:
    """Read product data from a JSON file."""

    if not file_path.exists():
        raise FileNotFoundError(f"Dataset file not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    # Support either a JSON array or {"products": [...]}
    if isinstance(data, dict):
        data = data.get("products")

    if not isinstance(data, list):
        raise ValueError(
            f"{file_path.name} must contain a JSON array "
            "or an object with a 'products' array."
        )

    for index, product in enumerate(data):
        if not isinstance(product, dict):
            raise ValueError(
                f"Invalid product at index {index} in {file_path.name}"
            )

    logger.info("Loaded %s products from %s", len(data), file_path.name)

    return data


def validate_product(product: dict[str, Any], source: str) -> dict[str, Any]:
    """Validate and map JSON fields to the Supabase products table."""

    required_fields = [
        "id",
        "name",
        "slug",
        "brand",
        "category",
        "price",
        "description",
    ]

    for field in required_fields:
        if field not in product or product[field] is None:
            raise ValueError(
                f"Missing required field '{field}' in {source}: "
                f"{product.get('id', 'unknown product')}"
            )

    for field in required_fields:
        if isinstance(product[field], str) and not product[field].strip():
            raise ValueError(
                f"Field '{field}' cannot be empty in {source}: {product['id']}"
            )

    try:
        price = int(product["price"])
    except (TypeError, ValueError):
        raise ValueError(
            f"Invalid price in {source}: {product['id']}"
        )

    if price <= 0:
        raise ValueError(
            f"Price must be greater than zero in {source}: {product['id']}"
        )

    specifications = product.get("specifications", {})
    suitable_for = product.get("suitable_for", [])

    if not isinstance(specifications, dict):
        raise ValueError(
            f"'specifications' must be an object in {source}: {product['id']}"
        )

    if not isinstance(suitable_for, list):
        raise ValueError(
            f"'suitable_for' must be an array in {source}: {product['id']}"
        )

    return {
        "id": str(product["id"]).strip(),
        "name": str(product["name"]).strip(),
        "slug": str(product["slug"]).strip(),
        "brand": str(product["brand"]).strip(),
        "category": str(product["category"]).strip().lower(),
        "price": price,
        "description": str(product["description"]).strip(),
        "image_url": product.get("image_url"),
        "specifications": specifications,
        "suitable_for": suitable_for,
    }


def load_all_products() -> list[dict[str, Any]]:
    """Load and validate all product datasets."""

    all_products = []

    for filename in JSON_FILES:
        file_path = DATA_DIR / filename
        raw_products = load_json_file(file_path)

        for product in raw_products:
            validated = validate_product(product, filename)
            all_products.append(validated)

    # Check duplicate IDs and slugs across all files.
    ids = [product["id"] for product in all_products]
    slugs = [product["slug"] for product in all_products]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate product IDs found across JSON files.")

    if len(slugs) != len(set(slugs)):
        raise ValueError("Duplicate product slugs found across JSON files.")

    logger.info("Total validated products: %s", len(all_products))

    return all_products


def import_products() -> None:
    """Import products into Supabase using upsert."""

    products = load_all_products()

    if not products:
        logger.warning("No products found. Nothing to import.")
        return

    supabase = get_supabase_client()

    imported_count = 0

    for start in range(0, len(products), BATCH_SIZE):
        batch = products[start:start + BATCH_SIZE]

        response = (
            supabase.table("products")
            .upsert(batch, on_conflict="id")
            .execute()
        )

        imported_count += len(response.data or [])

        logger.info(
            "Processed batch %s: %s products",
            (start // BATCH_SIZE) + 1,
            len(batch),
        )

    logger.info(
        "Import completed. Supabase returned %s product records.",
        imported_count,
    )


if __name__ == "__main__":
    try:
        import_products()
    except Exception:
        logger.exception("Product import failed.")
        raise
