from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.product import Product
from app.models.category import Category
from app.models.inventory import InventoryBatch
from app.models.product_image import ProductImage
from datetime import date
from app.models.product_description import ProductDescription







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



###Products update for public routes


from datetime import datetime
from app.models.product_variant import ProductVariant


def get_filtered_products(
    db: Session,
    category: str | None,
    q: str | None,
    min_price: float | None,
    max_price: float | None,
    in_stock: bool | None,
    page: int,
    limit: int,
):

    query = db.query(Product).filter(Product.is_active == True)

    if category:
        query = query.join(Category).filter(Category.slug == category)

    if q:
        query = query.filter(Product.name.ilike(f"%{q}%"))

    total = query.count()

    products = query.offset((page - 1) * limit).limit(limit).all()

    results = []

    for product in products:

        category_obj = db.query(Category).get(product.category_id)

        primary_image = (
            db.query(ProductImage.image_url)
            .filter(
                ProductImage.product_id == product.id,
                ProductImage.is_primary == True
            )
            .scalar()
        )

        inventories = db.query(InventoryBatch).filter(
            InventoryBatch.product_id == product.id,
            InventoryBatch.is_active == True,
            InventoryBatch.quantity > 0,
            InventoryBatch.expiry_date >= datetime.now().date()
        ).all()

        prices = [float(inv.price) for inv in inventories]
        discounts = [inv.discount_percent or 0 for inv in inventories]

        min_p = min(prices) if prices else None
        max_p = max(prices) if prices else None
        max_discount = max(discounts) if discounts else 0
        stock_available = len(prices) > 0

        # price filter after calculation
        if min_price and (min_p is None or min_p < min_price):
            continue

        if max_price and (max_p is None or max_p > max_price):
            continue

        if in_stock is not None and stock_available != in_stock:
            continue

        results.append({
            "id": product.id,
            "name": product.name,
            "slug": product.slug,
            "category_name": category_obj.name if category_obj else None,
            "primary_image": primary_image,
            "min_price": min_p,
            "max_price": max_p,
            "discount_percent": max_discount,
            "in_stock": stock_available,
            "is_featured": product.is_featured
        })

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "items": results
    }


def get_public_product_by_slug(db: Session, slug: str):
    product = db.query(Product).filter(
        Product.slug == slug,
        Product.is_active == True
    ).first()

    if not product:
        return None

    category = db.query(Category).get(product.category_id)

    # Images
    images = db.query(ProductImage).filter_by(
        product_id=product.id
    ).order_by(
        ProductImage.is_primary.desc(),
        ProductImage.created_at
    ).all()

    image_urls = [img.image_url for img in images]

    # Variants
    variants = db.query(ProductVariant).filter(
        ProductVariant.product_id == product.id,
        ProductVariant.is_active == True
    ).all()

    variant_list = []
    total_stock = 0

    for variant in variants:
        inventory_items = db.query(InventoryBatch).filter(
            InventoryBatch.variant_id == variant.id,
            InventoryBatch.is_active == True,
            InventoryBatch.expiry_date >= datetime.now().date(),
            InventoryBatch.quantity > 0
        ).all()

        if not inventory_items:
            available_stock = 0
            price = None
            discount_percent = 0
        else:
            available_stock = sum(inv.quantity for inv in inventory_items)
            total_stock += available_stock

            lowest_batch = min(inventory_items, key=lambda x: x.price)

            price = float(lowest_batch.price)
            discount_percent = lowest_batch.discount_percent or 0

        final_price = (
            price - (price * discount_percent / 100)
            if price else None
        )

        variant_list.append({
            "id": variant.id,
            "name": variant.name,
            "weight_grams": float(variant.weight_grams),
            "price": price,
            "discount_percent": discount_percent,
            "final_price": final_price,
            "available_stock": available_stock,
            "in_stock": available_stock > 0
        })

    # Description
    desc = db.query(ProductDescription).filter_by(
        product_id=product.id
    ).first()

    return {
        "id": product.id,
        "name": product.name,
        "slug": product.slug,
        "category_name": category.name if category else None,
        "images": image_urls,
        "variants": variant_list,
        "description": desc.description if desc else None,
        "ingredients": desc.ingredients if desc else None,
        "nutrition_facts": desc.nutrition_facts if desc else None,
        "benefits": desc.benefits if desc else None,
        "storage_instructions": desc.storage_instructions if desc else None,
        "in_stock": total_stock > 0
    }