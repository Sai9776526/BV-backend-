from pydantic import BaseModel
from typing import List, Optional, Dict
from uuid import UUID


class PublicProductListItem(BaseModel):
    id: UUID
    name: str
    slug: str
    category_name: Optional[str]
    primary_image: Optional[str]
    min_price: Optional[float]
    max_price: Optional[float]
    discount_percent: int = 0
    in_stock: bool
    is_featured: bool

    class Config:
        from_attributes = True


class PaginatedProducts(BaseModel):
    total: int
    page: int
    limit: int
    items: List[PublicProductListItem]


class PublicVariant(BaseModel):
    id: UUID
    name: str
    weight_grams: float
    price: Optional[float]
    discount_percent: int
    final_price: Optional[float]
    available_stock: int
    in_stock: bool


class PublicProductDetail(BaseModel):
    id: UUID
    name: str
    slug: str
    category_name: Optional[str]

    images: List[str]
    variants: List[PublicVariant]

    description: Optional[str]
    ingredients: Optional[str]
    nutrition_facts: Optional[Dict]
    benefits: Optional[str]
    storage_instructions: Optional[str]

    in_stock: bool


class CategoryResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    product_count: int = 0

    class Config:
        from_attributes = True