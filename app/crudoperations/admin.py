from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_, case
from app.models.category import Category
from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.models.product_description import ProductDescription
from app.models.inventory import InventoryBatch
from app.models.product_image import ProductImage
from app.schemas.admin import CategoryCreate, DashboardStats
from uuid import UUID
from datetime import datetime, timedelta

# =====================================================
# CATEGORY
# =====================================================
def create_category(db: Session, data: CategoryCreate, image_url: str | None):
    category = Category(
        name=data.name,
        slug=data.slug,
        description=data.description,
        image_url=image_url,
        is_active=data.is_active,
    )

    db.add(category)
    db.commit()
    db.refresh(category)

    return {
        'id': category.id,
        'name': category.name,
        'slug': category.slug,
        'description': category.description,
        'image_url': category.image_url,
        'is_active': category.is_active,
        'product_count': 0
    }

def get_category_by_id(db: Session, category_id: UUID):
    category = db.query(Category).get(category_id)
    if category:
        category_dict = category.__dict__.copy()
        category_dict['product_count'] = db.query(func.count(Product.id)).filter(
            Product.category_id == category_id,
            Product.is_active == True
        ).scalar() or 0
        return category_dict
    return None

def update_category(db: Session, category_id, data, image_url: str | None = None):
    category = db.query(Category).get(category_id)
    if not category:
        return None

    update_data = data.dict(exclude_unset=True)

    for k, v in update_data.items():
        if k != "image_url" and hasattr(category, k):
            setattr(category, k, v)

    if image_url is not None:
        category.image_url = image_url

    db.commit()
    db.refresh(category)

    return {
        'id': category.id,
        'name': category.name,
        'slug': category.slug,
        'description': category.description,
        'image_url': category.image_url,
        'is_active': category.is_active,
        'product_count': db.query(func.count(Product.id)).filter(
            Product.category_id == category.id,
            Product.is_active == True
        ).scalar() or 0
    }


def delete_category(db: Session, category_id):
    category = db.query(Category).get(category_id)
    if not category:
        return None
    
    # Soft delete
    category.is_active = False
    db.commit()
    return {"success": True}

def get_categories(db: Session, include_inactive: bool = False):
    query = db.query(Category)
    if not include_inactive:
        query = query.filter(Category.is_active == True)
    
    categories = query.all()
    result = []
    
    for category in categories:
        category_dict = {
            'id': category.id,
            'name': category.name,
            'slug': category.slug,
            'description': category.description,
            'image_url': category.image_url,
            'is_active': category.is_active,
            'product_count': db.query(func.count(Product.id)).filter(
                Product.category_id == category.id,
                Product.is_active == True
            ).scalar() or 0
        }
        result.append(category_dict)
    
    return result

# =====================================================
# PRODUCT
# =====================================================
def create_product(db: Session, data):
    product = Product(
        name=data.name,
        slug=data.slug,
        category_id=data.category_id,
        is_featured=data.is_featured,
        # short_description=data.short_description if hasattr(data, 'short_description') else None
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    
    # Get category name
    category = db.query(Category).get(product.category_id)
    product_dict = product.__dict__.copy()
    product_dict['category_name'] = category.name if category else None
    
    return product_dict

def get_product_by_id(db: Session, product_id: UUID):
    product = db.query(Product).get(product_id)
    if not product:
        return None
    
    # Get category name
    category = db.query(Category).get(product.category_id)
    product_dict = product.__dict__.copy()
    product_dict['category_name'] = category.name if category else None
    
    return product_dict

def update_product(db: Session, product_id, data):
    product = db.query(Product).get(product_id)
    if not product:
        return None
    
    update_data = data.dict(exclude_unset=True)
    for k, v in update_data.items():
        if hasattr(product, k):
            setattr(product, k, v)
    
    db.commit()
    db.refresh(product)
    
    # Get category name
    category = db.query(Category).get(product.category_id)
    product_dict = product.__dict__.copy()
    product_dict['category_name'] = category.name if category else None
    
    return product_dict

def soft_delete_product(db: Session, product_id):
    product = db.query(Product).get(product_id)
    if not product:
        return None
    
    product.is_active = False
    db.commit()
    
    # Also deactivate variants
    db.query(ProductVariant).filter_by(product_id=product_id).update({"is_active": False})
    db.commit()
    
    return product

def restore_product(db: Session, product_id):
    product = db.query(Product).get(product_id)
    if not product:
        return None
    
    product.is_active = True
    db.commit()
    return product

def get_products(db: Session, include_inactive: bool = False):
    query = db.query(Product)
    if not include_inactive:
        query = query.filter(Product.is_active == True)
    
    products = query.all()
    result = []
    
    for product in products:
        # Get category name
        category = db.query(Category).get(product.category_id)
        product_dict = product.__dict__.copy()
        product_dict['category_name'] = category.name if category else None
        result.append(product_dict)
    
    return result

# =====================================================
# PRODUCT VARIANT
# =====================================================
def create_product_variant(db: Session, product_id: UUID, data):
    variant = ProductVariant(
        product_id=product_id,
        name=data.name,
        weight_grams=data.weight_grams,
        # price=data.price,
        sku=data.sku if hasattr(data, 'sku') else None
    )
    db.add(variant)
    db.commit()
    db.refresh(variant)
    
    # Calculate available stock
    available_stock = db.query(func.sum(InventoryBatch.quantity)).filter(
        InventoryBatch.variant_id == variant.id,
        InventoryBatch.is_active == True,
        InventoryBatch.expiry_date >= datetime.now().date()
    ).scalar() or 0
    
    variant_dict = variant.__dict__.copy()
    variant_dict['available_stock'] = available_stock
    return variant_dict

def get_product_variants(db: Session, product_id: UUID, include_inactive: bool = False):
    query = db.query(ProductVariant).filter_by(product_id=product_id)
    if not include_inactive:
        query = query.filter(ProductVariant.is_active == True)
    
    variants = query.all()
    result = []
    
    for variant in variants:
        # Calculate available stock
        available_stock = db.query(func.sum(InventoryBatch.quantity)).filter(
            InventoryBatch.variant_id == variant.id,
            InventoryBatch.is_active == True,
            InventoryBatch.expiry_date >= datetime.now().date()
        ).scalar() or 0
        
        variant_dict = variant.__dict__.copy()
        variant_dict['available_stock'] = available_stock
        result.append(variant_dict)
    
    return result

def update_product_variant(db: Session, variant_id: UUID, data):
    variant = db.query(ProductVariant).get(variant_id)
    if not variant:
        return None
    
    update_data = data.dict(exclude_unset=True)
    for k, v in update_data.items():
        if hasattr(variant, k):
            setattr(variant, k, v)
    
    db.commit()
    db.refresh(variant)
    
    # Calculate available stock
    available_stock = db.query(func.sum(InventoryBatch.quantity)).filter(
        InventoryBatch.variant_id == variant.id,
        InventoryBatch.is_active == True,
        InventoryBatch.expiry_date >= datetime.now().date()
    ).scalar() or 0
    
    variant_dict = variant.__dict__.copy()
    variant_dict['available_stock'] = available_stock
    return variant_dict

def delete_product_variant(db: Session, variant_id: UUID):
    variant = db.query(ProductVariant).get(variant_id)
    if not variant:
        return None
    
    # Soft delete
    variant.is_active = False
    db.commit()
    
    # Also deactivate inventory batches for this variant
    db.query(InventoryBatch).filter_by(variant_id=variant_id).update({"is_active": False})
    db.commit()
    
    return {"success": True}

# =====================================================
# PRODUCT DESCRIPTION
# =====================================================
def get_product_description(db: Session, product_id: UUID):
    return db.query(ProductDescription).filter_by(product_id=product_id).first()

def upsert_product_description(db: Session, product_id, data):
    desc = db.query(ProductDescription).filter_by(product_id=product_id).first()
    
    if desc:
        update_data = data.dict(exclude_unset=True)
        for k, v in update_data.items():
            if hasattr(desc, k):
                setattr(desc, k, v)
    else:
        desc = ProductDescription(product_id=product_id, **data.dict())
        db.add(desc)
    
    db.commit()
    db.refresh(desc)
    return desc

# =====================================================
# INVENTORY MANAGEMENT
# =====================================================
def add_inventory(db: Session, product_id: UUID, data):
    # Check if variant exists
    if hasattr(data, 'variant_id') and data.variant_id:
        variant = db.query(ProductVariant).get(data.variant_id)
        if not variant or variant.product_id != product_id:
            raise ValueError("Invalid variant for this product")
    
    # Generate batch number if not provided
    batch_number = data.batch_number if hasattr(data, 'batch_number') and data.batch_number else f"BATCH-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    
    inventory = InventoryBatch(
        product_id=product_id,
        variant_id=data.variant_id if hasattr(data, 'variant_id') else None,
        batch_number=batch_number,
        quantity=data.quantity,
        price=data.price,
        cost_price=data.cost_price if hasattr(data, 'cost_price') else None,
        discount_percent=data.discount_percent,
        production_date=data.production_date,
        expiry_date=data.expiry_date,
        is_active=True
    )
    db.add(inventory)
    db.commit()
    db.refresh(inventory)
    
    # Add variant name to response
    inventory_dict = inventory.__dict__.copy()
    if inventory.variant_id:
        variant = db.query(ProductVariant).get(inventory.variant_id)
        inventory_dict['variant_name'] = variant.name if variant else None
    else:
        inventory_dict['variant_name'] = None
    
    inventory_dict['remaining_quantity'] = inventory.quantity
    inventory_dict['days_until_expiry'] = (inventory.expiry_date - datetime.now().date()).days if inventory.expiry_date else None
    
    return inventory_dict

def get_inventory_by_product(db: Session, product_id: UUID, include_expired: bool = False):
    query = db.query(InventoryBatch).filter_by(
        product_id=product_id,
        is_active=True
    )
    
    if not include_expired:
        query = query.filter(InventoryBatch.expiry_date >= datetime.now().date())
    
    inventory_items = query.order_by(InventoryBatch.expiry_date).all()
    result = []
    
    for item in inventory_items:
        item_dict = item.__dict__.copy()
        
        # Add variant name
        if item.variant_id:
            variant = db.query(ProductVariant).get(item.variant_id)
            item_dict['variant_name'] = variant.name if variant else None
        else:
            item_dict['variant_name'] = None
        
        # Add calculated fields
        item_dict['remaining_quantity'] = item.quantity
        item_dict['days_until_expiry'] = (item.expiry_date - datetime.now().date()).days if item.expiry_date else None
        
        result.append(item_dict)
    
    return result

def get_all_inventory(db: Session, include_expired: bool = False):
    query = db.query(InventoryBatch).filter_by(is_active=True)
    
    if not include_expired:
        query = query.filter(InventoryBatch.expiry_date >= datetime.now().date())
    
    inventory_items = query.order_by(InventoryBatch.expiry_date).all()
    result = []
    
    for item in inventory_items:
        item_dict = item.__dict__.copy()
        
        # Add product and variant names
        product = db.query(Product).get(item.product_id)
        item_dict['product_name'] = product.name if product else None
        
        if item.variant_id:
            variant = db.query(ProductVariant).get(item.variant_id)
            item_dict['variant_name'] = variant.name if variant else None
        else:
            item_dict['variant_name'] = None
        
        # Add calculated fields
        item_dict['remaining_quantity'] = item.quantity
        item_dict['days_until_expiry'] = (item.expiry_date - datetime.now().date()).days if item.expiry_date else None
        
        result.append(item_dict)
    
    return result

def update_inventory(db: Session, batch_id: UUID, data):
    batch = db.query(InventoryBatch).get(batch_id)
    if not batch:
        return None
    
    update_data = data.dict(exclude_unset=True)
    for k, v in update_data.items():
        if hasattr(batch, k):
            setattr(batch, k, v)
    
    db.commit()
    db.refresh(batch)
    
    # Add variant name to response
    batch_dict = batch.__dict__.copy()
    if batch.variant_id:
        variant = db.query(ProductVariant).get(batch.variant_id)
        batch_dict['variant_name'] = variant.name if variant else None
    else:
        batch_dict['variant_name'] = None
    
    batch_dict['remaining_quantity'] = batch.quantity
    batch_dict['days_until_expiry'] = (batch.expiry_date - datetime.now().date()).days if batch.expiry_date else None
    
    return batch_dict

def delete_inventory(db: Session, batch_id: UUID):
    batch = db.query(InventoryBatch).get(batch_id)
    if not batch:
        return None
    
    batch.is_active = False
    db.commit()
    return {"success": True}

def get_product_stock_summary(db: Session, product_id: UUID):
    """Get total stock for product and its variants"""
    # Base product stock (no variant)
    base_stock = db.query(func.sum(InventoryBatch.quantity)).filter(
        InventoryBatch.product_id == product_id,
        InventoryBatch.variant_id.is_(None),
        InventoryBatch.is_active == True,
        InventoryBatch.expiry_date >= datetime.now().date()
    ).scalar() or 0
    
    # Variant stocks
    variants = db.query(ProductVariant).filter_by(
        product_id=product_id,
        is_active=True
    ).all()
    
    variant_stocks = []
    for variant in variants:
        stock = db.query(func.sum(InventoryBatch.quantity)).filter(
            InventoryBatch.variant_id == variant.id,
            InventoryBatch.is_active == True,
            InventoryBatch.expiry_date >= datetime.now().date()
        ).scalar() or 0
        
        variant_stocks.append({
            'variant_id': variant.id,
            'variant_name': variant.name,
            'stock': stock
        })
    
    return {
        'base_product_stock': base_stock,
        'variant_stocks': variant_stocks,
        'total_stock': base_stock + sum(v['stock'] for v in variant_stocks)
    }

# =====================================================
# PRODUCT IMAGES
# =====================================================
def add_product_images(db: Session, product_id: UUID, image_urls: list[str], primary_index: int = None):
    # Reset primary if specified
    if primary_index is not None and 0 <= primary_index < len(image_urls):
        db.query(ProductImage).filter_by(
            product_id=product_id,
            is_primary=True
        ).update({"is_primary": False})
    
    images = []
    for idx, url in enumerate(image_urls):
        image = ProductImage(
            product_id=product_id,
            image_url=url,
            is_primary=(idx == primary_index) if primary_index is not None else False
        )
        db.add(image)
        images.append(image)
    
    db.commit()
    
    # Refresh and return
    for image in images:
        db.refresh(image)
    
    return images

def get_product_images(db: Session, product_id: UUID):
    return db.query(ProductImage).filter_by(product_id=product_id).order_by(
        ProductImage.is_primary.desc(),
        ProductImage.created_at
    ).all()

def delete_product_image(db: Session, image_id: UUID):
    image = db.query(ProductImage).get(image_id)
    if not image:
        return None
    
    # If deleting primary image, set another as primary
    if image.is_primary:
        other_image = db.query(ProductImage).filter(
            ProductImage.product_id == image.product_id,
            ProductImage.id != image_id
        ).first()
        
        if other_image:
            other_image.is_primary = True
            db.commit()
    
    db.delete(image)
    db.commit()
    return {"success": True}

def set_primary_image(db: Session, image_id: UUID):
    image = db.query(ProductImage).get(image_id)
    if not image:
        return None
    
    # Reset all primaries for this product
    db.query(ProductImage).filter_by(product_id=image.product_id).update({"is_primary": False})
    
    # Set new primary
    image.is_primary = True
    db.commit()
    db.refresh(image)
    
    return image

# =====================================================
# DASHBOARD STATS
# =====================================================
def get_dashboard_stats(db: Session) -> DashboardStats:
    # Product stats
    total_products = db.query(func.count(Product.id)).scalar()
    active_products = db.query(func.count(Product.id)).filter_by(is_active=True).scalar()
    featured_products = db.query(func.count(Product.id)).filter_by(is_featured=True, is_active=True).scalar()
    
    # Category stats
    total_categories = db.query(func.count(Category.id)).scalar()
    
    # Variant stats
    total_variants = db.query(func.count(ProductVariant.id)).filter_by(is_active=True).scalar()
    
    # Inventory stats
    inventory_value_query = db.query(
        func.sum(InventoryBatch.quantity * InventoryBatch.price)
    ).filter_by(is_active=True)
    total_inventory_value = inventory_value_query.scalar() or 0
    
    # Low stock items (less than 10)
    low_stock_items = db.query(
        func.count(func.distinct(InventoryBatch.product_id))
    ).filter(
        InventoryBatch.is_active == True,
        InventoryBatch.expiry_date >= datetime.now().date(),
        InventoryBatch.quantity < 10
    ).scalar()
    
    # Expiring soon (within 30 days)
    thirty_days_from_now = datetime.now().date() + timedelta(days=30)
    expiring_soon = db.query(
        func.count(func.distinct(InventoryBatch.id))
    ).filter(
        InventoryBatch.is_active == True,
        InventoryBatch.expiry_date.between(datetime.now().date(), thirty_days_from_now)
    ).scalar()
    
    return DashboardStats(
        total_products=total_products,
        active_products=active_products,
        total_categories=total_categories,
        total_variants=total_variants,
        total_inventory_value=float(total_inventory_value),
        low_stock_items=low_stock_items,
        featured_products=featured_products,
        expiring_soon=expiring_soon
    )