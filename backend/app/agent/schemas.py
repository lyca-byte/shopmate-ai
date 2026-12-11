from typing import Optional

from pydantic import BaseModel, Field, field_validator

class SearchProductsInput(BaseModel):
    query: str = Field(
        min_length=1,
        max_length=200,
        description="Product name or keyword to search.",
    )
    category: Optional[str] = Field(
        default=None,
        max_length=50,
    )
    min_price: Optional[int] = Field(
        default=None,
        ge=0,
    )
    max_price: Optional[int] = Field(
        default=None,
        ge=0,
    )

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Query cannot be empty.")
        return value

    @field_validator("max_price")
    @classmethod
    def validate_price_range(
        cls,
        value: Optional[int],
        info,
    ) -> Optional[int]:
        min_price = info.data.get("min_price")
        if (
            value is not None
            and min_price is not None
            and value < min_price
        ):
            raise ValueError(
                "max_price cannot be lower than min_price."
            )
        return value

class SemanticProductSearchInput(BaseModel):
    query: str = Field(
        min_length=1,
        max_length=500,
    )
    match_count: int = Field(
        default=5,
        ge=1,
        le=10,
    )
    filter_category: Optional[str] = Field(
        default=None,
        max_length=50,
    )

class GetProductDetailsInput(BaseModel):
    product_id: str = Field(
        min_length=1,
        max_length=50,
    )

class CompareProductsInput(BaseModel):
    product_ids: list[str] = Field(
        min_length=2,
        max_length=4,
    )

    @field_validator("product_ids")
    @classmethod
    def validate_product_ids(
        cls,
        value: list[str],
    ) -> list[str]:
        value = [product_id.strip() for product_id in value]

        if any(not product_id for product_id in value):
            raise ValueError("Product IDs cannot be empty.")

        if len(set(value)) != len(value):
            raise ValueError("Duplicate product IDs are not allowed.")

        return value

class RecommendProductsInput(BaseModel):
    requirements: str = Field(
        min_length=1,
        max_length=500,
    )
    budget: Optional[int] = Field(
        default=None,
        ge=0,
    )
    category: Optional[str] = Field(
        default=None,
        max_length=50,
    )
    match_count: int = Field(
        default=5,
        ge=1,
        le=10,
    )