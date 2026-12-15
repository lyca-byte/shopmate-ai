import pytest
from app.rag.document_builder import (
    format_specifications,
    build_product_document,
    build_product_metadata,
)

def test_format_specifications_success():
    specifications = {
        "processor": "Intel Core i7",
        "memory": "32GB DDR5",
        "storage": ["512GB SSD", "1TB HDD"],
        "display": {
            "size": '16"',
            "resolution": "2560x1600"
        },
        "wireless": None
    }

    result = format_specifications(specifications)

    assert "Specifications:" in result
    assert "- Processor: Intel Core i7" in result
    assert "- Memory: 32GB DDR5" in result
    assert "- Storage: 512GB SSD, 1TB HDD" in result
    assert "- Display:" in result
    assert '- Size: 16"' in result
    assert "- Resolution: 2560x1600" in result
    assert "- Wireless: Not available" in result

def test_format_specifications_empty():
    result = format_specifications({})

    assert result == "Specifications: Not available"

def test_format_specifications_none():
    result = format_specifications(None)

    assert result == "Specifications: Not available"

def test_format_specifications_list_values():
    specifications = {
        "ports": ["USB-C", "HDMI", "USB-A"]
    }

    result = format_specifications(specifications)

    assert "- Ports: USB-C, HDMI, USB-A" in result

def test_build_product_document_success():
    product = {
        "id": "LAP-001",
        "name": "NovaBook Pro 14",
        "brand": "NovaWorks",
        "category": "laptop",
        "price": 14999000,
        "description": "Laptop for software development.",
        "suitable_for": [
            "Programming",
            "Software Development"
        ],
        "specifications": {
            "processor": "Intel Core i7",
            "memory": "32GB DDR5"
        }
    }

    result = build_product_document(product)

    assert "Product Name: NovaBook Pro 14" in result
    assert "Brand: NovaWorks" in result
    assert "Category: laptop" in result
    assert "Price: Rp 14,999,000" in result
    assert "Laptop for software development." in result
    assert "Programming, Software Development" in result
    assert "- Processor: Intel Core i7" in result
    assert "- Memory: 32GB DDR5" in result

def test_build_product_document_missing_optional_fields():
    product = {
        "id": "LAP-002",
        "name": "QuantumBook Dev 14"
    }

    result = build_product_document(product)

    assert "Product Name: QuantumBook Dev 14" in result
    assert "Brand: Unknown Brand" in result
    assert "Category: Unknown Category" in result
    assert "Price: Rp 0" in result
    assert "Suitable For:\nNot specified" in result
    assert "Specifications: Not available" in result

def test_build_product_document_suitable_for_string():
    product = {
        "name": "NovaBook",
        "suitable_for": "Programming"
    }

    result = build_product_document(product)

    assert "Suitable For:\nProgramming" in result

def test_build_product_metadata_success():
    product = {
        "id": "LAP-001",
        "name": "NovaBook Pro 14",
        "slug": "novabook-pro-14",
        "brand": "NovaWorks",
        "category": "laptop",
        "price": 14999000,
        "image_url": "https://example.com/novabook.jpg",
        "description": "Laptop for programming."
    }

    result = build_product_metadata(product)

    assert result == {
        "product_id": "LAP-001",
        "name": "NovaBook Pro 14",
        "slug": "novabook-pro-14",
        "brand": "NovaWorks",
        "category": "laptop",
        "price": 14999000,
        "image_url": "https://example.com/novabook.jpg"
    }

def test_build_product_metadata_missing_fields():
    result = build_product_metadata({})

    assert result == {
        "product_id": None,
        "name": None,
        "slug": None,
        "brand": None,
        "category": None,
        "price": None,
        "image_url": None
    }
