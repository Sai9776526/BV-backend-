from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Optional
import cloudinary
import cloudinary.uploader

from app.core.database import get_db
from app.core.admin_dependency import get_admin_user
from app.core.cloudinary import upload_to_cloudinary
from app.models.category import Category

from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.schemas.admin import (
    CategoryCreate, CategoryUpdate, CategoryResponse,
    ProductCreate, ProductUpdate, ProductResponse,
    ProductVariantCreate, ProductVariantUpdate, ProductVariantResponse,
    ProductDescriptionCreate, ProductDescriptionResponse,
    InventoryCreate, InventoryUpdate, InventoryResponse,
    DashboardStats, CloudinaryUploadResponse
)
from app.crudoperations import admin as crud

from app.core.cloudinary import upload_to_cloudinary, delete_from_cloudinary

router = APIRouter(prefix="/admin", tags=["Admin"])

# =====================================================
# CLOUDINARY UPLOADS
# =====================================================
@router.post("/upload/image", response_model=CloudinaryUploadResponse)
async def upload_image(
    file: UploadFile = File(...),
    folder: str = Form("organic_store"),
    admin = Depends(get_admin_user)
):
    """Upload image to Cloudinary"""
    if not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only image files are allowed"
        )
    
    try:
        # Upload to Cloudinary
        result = cloudinary.uploader.upload(
            file.file,
            folder=folder,
            transformation=[
                {"width": 1200, "height": 800, "crop": "limit"},
                {"quality": "auto:good"}
            ]
        )
        
        return CloudinaryUploadResponse(
            secure_url=result["secure_url"],
            public_id=result["public_id"],
            format=result["format"],
            bytes=result["bytes"],
            width=result["width"],
            height=result["height"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload image: {str(e)}"
        )

# =====================================================
# CATEGORY
# =====================================================
@router.post("/categories", response_model=CategoryResponse)
def create_category(
    name: str = Form(...),
    slug: str = Form(...),
    description: str | None = Form(None),
    is_active: bool = Form(True),
    image: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    # slug uniqueness check
    existing = db.query(Category).filter(Category.slug == slug).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Category with this slug already exists"
        )

    image_url = None
    if image:
        upload_result = upload_to_cloudinary(
            image.file,
            folder="categories"
        )
        image_url = upload_result["secure_url"]

    data = CategoryCreate(
        name=name,
        slug=slug,
        description=description,
        is_active=is_active
    )

    return crud.create_category(db, data, image_url)


@router.get("/categories", response_model=List[CategoryResponse])
def get_categories(
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Get all categories"""
    return crud.get_categories(db)

@router.get("/categories/{category_id}", response_model=CategoryResponse)
def get_category(
    category_id: UUID,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Get category by ID"""
    category = crud.get_category_by_id(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    return category

@router.put("/categories/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: UUID,
    name: str | None = Form(None),
    slug: str | None = Form(None),
    description: str | None = Form(None),
    is_active: bool | None = Form(None),
    image: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    category = db.query(Category).get(category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    # Slug conflict check
    if slug:
        existing = db.query(Category).filter(
            Category.slug == slug,
            Category.id != category_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=400,
                detail="Category with this slug already exists"
            )

    image_url = None
    if image:
        upload_result = upload_to_cloudinary(
            image.file,
            folder="categories"
        )
        image_url = upload_result["secure_url"]

    data = CategoryUpdate(
        name=name,
        slug=slug,
        description=description,
        is_active=is_active
    )

    return crud.update_category(db, category_id, data, image_url)


@router.delete("/categories/{category_id}")
def delete_category(
    category_id: UUID,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Delete category (soft delete)"""
    result = crud.delete_category(db, category_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    return {"message": "Category deleted successfully"}

# =====================================================
# PRODUCT
# =====================================================
@router.post("/products", response_model=ProductResponse)
def create_product(
    data: ProductCreate,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Create a new product"""
    # Check if slug already exists
    existing = db.query(Product).filter(Product.slug == data.slug).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product with this slug already exists"
        )
    
    # Check if category exists
    category = db.query(Category).get(data.category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category not found"
        )
    
    return crud.create_product(db, data)

@router.get("/products", response_model=List[ProductResponse])
def get_products(
    include_inactive: bool = False,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Get all products"""
    return crud.get_products(db, include_inactive)

@router.get("/products/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: UUID,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Get product by ID"""
    product = crud.get_product_by_id(db, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    return product

@router.put("/products/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: UUID,
    data: ProductUpdate,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Update product"""
    product = crud.update_product(db, product_id, data)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    return product

@router.delete("/products/{product_id}")
def delete_product(
    product_id: UUID,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Delete product (soft delete)"""
    product = crud.soft_delete_product(db, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    return {"message": "Product deleted successfully"}

@router.post("/products/{product_id}/restore", response_model=ProductResponse)
def restore_product(
    product_id: UUID,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Restore deleted product"""
    product = crud.restore_product(db, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    return product

# =====================================================
# PRODUCT VARIANT
# =====================================================
@router.post("/products/{product_id}/variants", response_model=ProductVariantResponse)
def create_product_variant(
    product_id: UUID,
    data: ProductVariantCreate,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Create a product variant (weight/package size)"""
    # Check if product exists
    product = db.query(Product).get(product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Check if SKU already exists
    if data.sku:
        existing = db.query(ProductVariant).filter(ProductVariant.sku == data.sku).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Variant with this SKU already exists"
            )
    
    return crud.create_product_variant(db, product_id, data)

@router.get("/products/{product_id}/variants", response_model=List[ProductVariantResponse])
def get_product_variants(
    product_id: UUID,
    include_inactive: bool = False,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Get all variants for a product"""
    return crud.get_product_variants(db, product_id, include_inactive)

@router.put("/products/variants/{variant_id}", response_model=ProductVariantResponse)
def update_product_variant(
    variant_id: UUID,
    data: ProductVariantUpdate,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Update product variant"""
    variant = crud.update_product_variant(db, variant_id, data)
    if not variant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Variant not found"
        )
    return variant

@router.delete("/products/variants/{variant_id}")
def delete_product_variant(
    variant_id: UUID,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Delete product variant (soft delete)"""
    result = crud.delete_product_variant(db, variant_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Variant not found"
        )
    return {"message": "Variant deleted successfully"}

# =====================================================
# PRODUCT DESCRIPTION
# =====================================================
@router.get("/products/{product_id}/description", response_model=ProductDescriptionResponse)
def get_description(
    product_id: UUID,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Get product description"""
    description = crud.get_product_description(db, product_id)
    if not description:
        return ProductDescriptionResponse(
            id=UUID(int=0),
            product_id=product_id
        )
    return description

@router.post("/products/{product_id}/description", response_model=ProductDescriptionResponse)
def upsert_description(
    product_id: UUID,
    data: ProductDescriptionCreate,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Create or update product description"""
    # Check if product exists
    product = db.query(Product).get(product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    return crud.upsert_product_description(db, product_id, data)

# =====================================================
# PRODUCT IMAGES
# =====================================================
@router.post("/products/{product_id}/images")
def upload_product_images(
    product_id: UUID,
    files: List[UploadFile] = File(...),
    primary_index: Optional[int] = Form(None),
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Upload multiple product images to Cloudinary"""
    # Check if product exists
    product = db.query(Product).get(product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    image_urls = []
    
    for file in files:
        if not file.content_type.startswith("image/"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only image files are allowed"
            )
        
        try:
            # Upload to Cloudinary
            result = upload_to_cloudinary(
                file.file,
                folder=f"products/{product_id}",
                transformation=[
                    {"width": 800, "height": 800, "crop": "fill", "gravity": "auto"},
                    {"quality": "auto:good"}
                ]
            )
            image_urls.append(result["secure_url"])
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to upload image: {str(e)}"
            )
    
    # Save to database
    images = crud.add_product_images(db, product_id, image_urls, primary_index)
    return images

@router.get("/products/{product_id}/images")
def get_product_images(
    product_id: UUID,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Get all images for a product"""
    return crud.get_product_images(db, product_id)

@router.delete("/products/images/{image_id}")
def delete_product_image(
    image_id: UUID,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Delete product image"""
    result = crud.delete_product_image(db, image_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Image not found"
        )
    return {"message": "Image deleted successfully"}

@router.post("/products/images/{image_id}/set-primary")
def set_primary_image(
    image_id: UUID,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Set image as primary"""
    image = crud.set_primary_image(db, image_id)
    if not image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Image not found"
        )
    return image

# =====================================================
# INVENTORY MANAGEMENT
# =====================================================
@router.post("/products/{product_id}/inventory", response_model=InventoryResponse)
def add_inventory(
    product_id: UUID,
    data: InventoryCreate,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Add inventory batch for a product"""
    # Check if product exists
    product = db.query(Product).get(product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Check if variant exists and belongs to this product
    if data.variant_id:
        variant = db.query(ProductVariant).get(data.variant_id)
        if not variant or variant.product_id != product_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid variant for this product"
            )
    
    return crud.add_inventory(db, product_id, data)

@router.get("/products/{product_id}/inventory", response_model=List[InventoryResponse])
def get_inventory(
    product_id: UUID,
    include_expired: bool = False,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Get all inventory for a product"""
    # Check if product exists
    product = db.query(Product).get(product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    return crud.get_inventory_by_product(db, product_id, include_expired)

@router.get("/inventory", response_model=List[InventoryResponse])
def get_all_inventory(
    include_expired: bool = False,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Get all inventory batches"""
    return crud.get_all_inventory(db, include_expired)

@router.put("/inventory/{batch_id}", response_model=InventoryResponse)
def update_inventory(
    batch_id: UUID,
    data: InventoryUpdate,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Update inventory batch"""
    batch = crud.update_inventory(db, batch_id, data)
    if not batch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory batch not found"
        )
    return batch

@router.delete("/inventory/{batch_id}")
def delete_inventory(
    batch_id: UUID,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Delete inventory batch (soft delete)"""
    result = crud.delete_inventory(db, batch_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory batch not found"
        )
    return {"message": "Inventory batch deleted successfully"}

@router.get("/products/{product_id}/stock-summary")
def get_product_stock_summary(
    product_id: UUID,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Get stock summary for a product"""
    # Check if product exists
    product = db.query(Product).get(product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    return crud.get_product_stock_summary(db, product_id)

# =====================================================
# DASHBOARD
# =====================================================
@router.get("/dashboard/stats", response_model=DashboardStats)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):
    """Get dashboard statistics"""
    return crud.get_dashboard_stats(db)

# =====================================================
# ADMIN
# =====================================================
@router.get("/me")
def admin_me(admin = Depends(get_admin_user)):
    """Get current admin info"""
    return {
        "id": admin.id,
        "name": admin.name,
        "email": admin.email,
        "is_admin": admin.is_admin
    }