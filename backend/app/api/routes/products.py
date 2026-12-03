import logging

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from supabase import Client

from app.core.supabase import get_supabase_client
from app.repositories.product_repository import ProductRepository
from app.services.product_service import ProductService
from app.schemas.product import (
    ProductResponse,
    ProductListResponse,
    CategoryResponse
)


router = APIRouter()
logger = logging.getLogger(__name__)

def get_product_service(
    supabase: Client = Depends(get_supabase_client)
) -> ProductService:

    repository = ProductRepository(supabase)

    return ProductService(repository)


@router.get(
    "/products",
    response_model=ProductListResponse
)
def get_products(
    category: str = None,
    min_price: int = Query(default=None, ge=0),
    max_price: int = Query(default=None, ge=0),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    service: ProductService = Depends(get_product_service)
):

    try:
        return service.get_products(
            category=category,
            min_price=min_price,
            max_price=max_price,
            page=page,
            page_size=page_size
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    # except Exception:
    #     raise HTTPException(
    #         status_code=502,
    #         detail="Failed to retrieve products from database."
    #     )
    
    except Exception:
        logger.exception("Failed to retrieve products from Supabase.")
        raise HTTPException(
            status_code=502,
            detail="Failed to retrieve products from database."
        )


@router.get(
    "/products/search",
    response_model=ProductListResponse
)
def search_products(
    q: str = Query(min_length=1, max_length=100),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    service: ProductService = Depends(get_product_service)
):

    try:
        return service.search_products(
            query_text=q,
            page=page,
            page_size=page_size
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Product search failed."
        )


@router.get(
    "/categories",
    response_model=CategoryResponse
)
def get_categories(
    service: ProductService = Depends(get_product_service)
):

    try:
        return service.get_categories()

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Failed to retrieve categories."
        )


@router.get(
    "/products/{product_id}",
    response_model=ProductResponse
)
def get_product_by_id(
    product_id: str,
    service: ProductService = Depends(get_product_service)
):

    try:
        product = service.get_product_by_id(product_id)

        if product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found."
            )

        return product

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Failed to retrieve product."
        )


@router.get("/health")
def api_health():
    return {
        "status": "healthy",
        "service": "ShopMate AI API"
    }
