from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import date, datetime
from uuid import UUID
from decimal import Decimal

# ---------- CATEGORY ----------
class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    slug: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = None
    # image_url: Optional[str] = None
    is_active: Optional[bool] = True


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    slug: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = None
    image_url: Optional[str] = None
    is_active: Optional[bool] = None

class CategoryResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    product_count: int = 0
    is_active: bool = True
    
    class Config:
        from_attributes = True

# ---------- PRODUCT ----------
class ProductCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    slug: str = Field(..., min_length=2, max_length=200)
    category_id: UUID
    is_featured: Optional[bool] = False
    # short_description: Optional[str] = None

class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=200)
    slug: Optional[str] = Field(None, min_length=2, max_length=200)
    category_id: Optional[UUID] = None
    is_featured: Optional[bool] = None
    is_active: Optional[bool] = None
    short_description: Optional[str] = None

class ProductResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    category_id: UUID
    category_name: Optional[str] = None
    # short_description: Optional[str] = None
    is_featured: bool
    is_active: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# ---------- PRODUCT VARIANT ----------
class ProductVariantCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)  # e.g., "100g", "250g"
    weight_grams: float = Field(..., gt=0)
    # price: float = Field(..., gt=0)
    sku: Optional[str] = Field(None, max_length=100)

class ProductVariantUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    weight_grams: Optional[float] = Field(None, gt=0)
    # price: Optional[float] = Field(None, gt=0)
    sku: Optional[str] = Field(None, max_length=100)
    is_active: Optional[bool] = None

class ProductVariantResponse(ProductVariantCreate):
    id: UUID
    product_id: UUID
    is_active: bool
    available_stock: Optional[int] = 0
    
    class Config:
        from_attributes = True

# ---------- PRODUCT DESCRIPTION ----------
class ProductDescriptionCreate(BaseModel):
    description: Optional[str] = None
    ingredients: Optional[str] = None
    nutrition_facts: Optional[Dict[str, Any]] = None
    benefits: Optional[str] = None
    storage_instructions: Optional[str] = None
    # how_to_use: Optional[str] = None

class ProductDescriptionResponse(ProductDescriptionCreate):
    id: UUID
    product_id: UUID
    
    class Config:
        from_attributes = True

# ---------- PRODUCT IMAGE ----------
class ProductImageCreate(BaseModel):
    image_url: str
    is_primary: Optional[bool] = False

class ProductImageResponse(BaseModel):
    id: UUID
    product_id: UUID
    image_url: str
    is_primary: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# ---------- INVENTORY ----------
class InventoryCreate(BaseModel):
    variant_id: Optional[UUID] = None  # If None, applies to base product
    batch_number: Optional[str] = None
    quantity: int = Field(..., gt=0)
    price: float = Field(..., gt=0)  # Selling price
    cost_price: Optional[float] = Field(None, gt=0)  # Cost price
    discount_percent: Optional[int] = Field(0, ge=0, le=100)
    production_date: Optional[date] = None
    expiry_date: date

class InventoryUpdate(BaseModel):
    quantity: Optional[int] = Field(None, gt=0)
    price: Optional[float] = Field(None, gt=0)
    cost_price: Optional[float] = Field(None, gt=0)
    discount_percent: Optional[int] = Field(None, ge=0, le=100)
    production_date: Optional[date] = None
    expiry_date: Optional[date] = None
    is_active: Optional[bool] = None

class InventoryResponse(InventoryCreate):
    id: UUID
    product_id: UUID
    variant_name: Optional[str] = None
    is_active: bool
    created_at: datetime
    remaining_quantity: int
    days_until_expiry: Optional[int] = None
    
    class Config:
        from_attributes = True

# ---------- CLOUDINARY UPLOAD ----------
class CloudinaryUploadResponse(BaseModel):
    secure_url: str
    public_id: str
    format: str
    bytes: int
    width: int
    height: int

# ---------- DASHBOARD STATS ----------
class DashboardStats(BaseModel):
    total_products: int
    active_products: int
    total_categories: int
    total_variants: int
    total_inventory_value: float
    low_stock_items: int
    featured_products: int
    expiring_soon: int  # Items expiring in 30 days
    total_orders: int = 0
    revenue_today: float = 0