from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.schemas.public import (
    PaginatedProducts,
    PublicProductDetail,
    CategoryResponse,
)
from app.crudoperations.public import (
    get_filtered_products,
    
    get_categories,
    get_public_product_by_slug,
)

router = APIRouter(tags=["Public"])


# =====================================================
# PRODUCT LIST (FILTERS + PAGINATION)
# =====================================================
# @router.get("/products", response_model=list[ProductListPublic])
# def list_products(
#     category: str | None = Query(None),
#     q: str | None = Query(None),
#     min_price: float | None = Query(None),
#     max_price: float | None = Query(None),
#     in_stock: bool | None = Query(None),
#     page: int = Query(1, ge=1),
#     limit: int = Query(12, le=50),
#     db: Session = Depends(get_db),
# ):
#     return get_filtered_products(
#         db=db,
#         category=category,
#         q=q,
#         min_price=min_price,
#         max_price=max_price,
#         in_stock=in_stock,
#         page=page,
#         limit=limit,
#     )


# =====================================================
# PRODUCT DETAIL (SINGLE PRODUCT)
# =====================================================
@router.get("/products", response_model=PaginatedProducts)
def list_products(
    category: str | None = Query(None),
    q: str | None = Query(None),
    min_price: float | None = Query(None),
    max_price: float | None = Query(None),
    in_stock: bool | None = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(12, le=50),
    db: Session = Depends(get_db),
):
    return get_filtered_products(
        db=db,
        category=category,
        q=q,
        min_price=min_price,
        max_price=max_price,
        in_stock=in_stock,
        page=page,
        limit=limit,
    )


@router.get("/products/{slug}", response_model=PublicProductDetail)
def get_product(slug: str, db: Session = Depends(get_db)):
    product = get_public_product_by_slug(db, slug)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


# =====================================================
#Category List (ALL CATEGORIES)
# =====================================================

@router.get("/categories", response_model=List[CategoryResponse])
def getall_categories(
    db: Session = Depends(get_db),
    
):
    """Get all categories"""
    return get_categories(db)
