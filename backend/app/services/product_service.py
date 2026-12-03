
import math

from typing import Optional

from app.repositories.product_repository import ProductRepository


class ProductService:

    def __init__(self, repository: ProductRepository):
        self.repository = repository

    def get_products(
        self,
        category: Optional[str] = None,
        min_price: Optional[int] = None,
        max_price: Optional[int] = None,
        page: int = 1,
        page_size: int = 10
    ):

        if (
            min_price is not None
            and max_price is not None
            and min_price > max_price
        ):
            raise ValueError(
                "min_price cannot be greater than max_price."
            )

        result = self.repository.get_products(
            category=category,
            min_price=min_price,
            max_price=max_price,
            page=page,
            page_size=page_size
        )

        total = result["total"]

        return {
            "items": result["items"],
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": math.ceil(total / page_size)
            if total > 0 else 0
        }

    def get_product_by_id(self, product_id: str):
        return self.repository.get_product_by_id(product_id)

    def search_products(
        self,
        query_text: str,
        page: int = 1,
        page_size: int = 10
    ):

        result = self.repository.search_products(
            query_text=query_text,
            page=page,
            page_size=page_size
        )

        total = result["total"]

        return {
            "items": result["items"],
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": math.ceil(total / page_size)
            if total > 0 else 0
        }

    def get_categories(self):
        categories = self.repository.get_categories()

        return {
            "categories": categories,
            "total": len(categories)
        }
