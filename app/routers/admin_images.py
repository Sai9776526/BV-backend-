from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID

from app.core.database import get_db
from app.core.admin_dependency import get_admin_user
from app.core.cloudinary import cloudinary
from app.crudoperations.product_image import add_product_images

router = APIRouter(prefix="/admin", tags=["Admin Images"])


@router.post("/products/{product_id}/images")
def upload_product_images(
    product_id: UUID,
    files: list[UploadFile] = File(...),
    primary_index: int | None = Form(None),
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user),
):
    if primary_index is not None and primary_index >= len(files):
        raise HTTPException(status_code=400, detail="Invalid primary index")

    image_urls = []

    for file in files:
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Only image files allowed")

        result = cloudinary.uploader.upload(
            file.file,
            folder="products"
        )
        image_urls.append(result["secure_url"])

    images = add_product_images(
        db=db,
        product_id=product_id,
        image_urls=image_urls,
        primary_index=primary_index,
    )

    return images
