
from typing import Any, Dict, List, Optional

from supabase import Client


class ProductRepository:
    def __init__(self, supabase: Client):
        self.supabase = supabase

    def get_products(
        self,
        category: Optional[str] = None,
        min_price: Optional[int] = None,
        max_price: Optional[int] = None,
        page: int = 1,
        page_size: int = 10
    ) -> Dict[str, Any]:
        offset = (page - 1) * page_size

        query = (
            self.supabase
            .table("products")
            .select("*", count="exact")
        )

        if category:
            query = query.ilike("category", category)

        if min_price is not None:
            query = query.gte("price", min_price)

        if max_price is not None:
            query = query.lte("price", max_price)

        response = (
            query
            .order("name")
            .range(offset, offset + page_size - 1)
            .execute()
        )

        return {
            "items": response.data or [],
            "total": response.count or 0
        }

    def get_product_by_id(
        self,
        product_id: str
    ) -> Optional[Dict[str, Any]]:
        response = (
            self.supabase
            .table("products")
            .select("*")
            .eq("id", product_id)
            .limit(1)
            .execute()
        )

        if not response.data:
            return None

        return response.data[0]

    def search_products(
        self,
        query_text: str,
        page: int = 1,
        page_size: int = 10,
    ) -> dict:
        offset = (page - 1) * page_size
        search_pattern = f"%{query_text.strip()}%"

        response = (
            self.supabase
            .table("products")
            .select("*", count="exact")
            .or_(
                ",".join([
                    f"name.ilike.{search_pattern}",
                    f"brand.ilike.{search_pattern}",
                    f"category.ilike.{search_pattern}",
                    f"description.ilike.{search_pattern}",
                ])
            )
            .order("name")
            .range(offset, offset + page_size - 1)
            .execute()
        )

        return {
            "items": response.data or [],
            "total": response.count or 0
        }

    def get_categories(self) -> List[str]:
        response = (
            self.supabase
            .table("products")
            .select("category")
            .execute()
        )

        categories = {
            item["category"]
            for item in response.data or []
            if item.get("category")
        }

        return sorted(categories)
