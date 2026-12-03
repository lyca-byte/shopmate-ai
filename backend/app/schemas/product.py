
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class ProductResponse(BaseModel):
    id: str
    name: str
    slug: str
    brand: str
    category: str
    price: int
    description: str
    image_url: Optional[str] = None
    specifications: Dict[str, Any]
    suitable_for: List[str]
    created_at: datetime
    updated_at: datetime


class ProductListResponse(BaseModel):
    items: List[ProductResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class CategoryResponse(BaseModel):
    categories: List[str]
    total: int
