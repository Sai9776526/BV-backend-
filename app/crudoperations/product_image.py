from sqlalchemy.orm import Session
from app.models.product_image import ProductImage

def add_product_images(
    db: Session,
    product_id,
    image_urls: list[str],
    primary_index: int | None = None,
):
    # If a primary image is selected, reset old primary
    if primary_index is not None:
        db.query(ProductImage).filter(
            ProductImage.product_id == product_id,
            ProductImage.is_primary == True
        ).update({"is_primary": False})

    images = []
    for idx, url in enumerate(image_urls):
        image = ProductImage(
            product_id=product_id,
            image_url=url,
            is_primary=(idx == primary_index)
        )
        db.add(image)
        images.append(image)

    db.commit()
    return images
