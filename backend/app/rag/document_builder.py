
from typing import Any


def format_specifications(specifications: dict[str, Any]) -> str:
    """
    Convert product specifications into readable text.
    Supports nested dictionaries and lists.
    """

    if not specifications:
        return "Specifications: Not available"

    lines = ["Specifications:"]

    for key, value in specifications.items():
        formatted_key = key.replace("_", " ").title()

        if isinstance(value, dict):
            lines.append(f"- {formatted_key}:")

            for nested_key, nested_value in value.items():
                nested_label = nested_key.replace("_", " ").title()
                lines.append(f"  - {nested_label}: {nested_value}")

        elif isinstance(value, list):
            formatted_value = ", ".join(str(item) for item in value)
            lines.append(f"- {formatted_key}: {formatted_value}")

        elif value is None:
            lines.append(f"- {formatted_key}: Not available")

        else:
            lines.append(f"- {formatted_key}: {value}")

    return "\n".join(lines)


def build_product_document(product: dict[str, Any]) -> str:
    """
    Build a searchable text document from product information.

    The resulting document will later be converted into an embedding.
    """

    name = product.get("name", "Unknown Product")
    brand = product.get("brand", "Unknown Brand")
    category = product.get("category", "Unknown Category")
    price = product.get("price", 0)
    description = product.get("description", "")
    suitable_for = product.get("suitable_for", [])
    specifications = product.get("specifications", {})

    if isinstance(suitable_for, list):
        suitable_text = ", ".join(str(item) for item in suitable_for)
    else:
        suitable_text = str(suitable_for)

    specifications_text = format_specifications(specifications)

    document = f"""
Product Name: {name}
Brand: {brand}
Category: {category}
Price: Rp {price:,.0f}

Description:
{description}

Suitable For:
{suitable_text or "Not specified"}

{specifications_text}
""".strip()

    return document


def build_product_metadata(product: dict[str, Any]) -> dict[str, Any]:
    """
    Build metadata associated with a product document.
    """

    return {
        "product_id": product.get("id"),
        "name": product.get("name"),
        "slug": product.get("slug"),
        "brand": product.get("brand"),
        "category": product.get("category"),
        "price": product.get("price"),
        "image_url": product.get("image_url"),
    }
