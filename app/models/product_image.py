# models/product_image.py
from sqlalchemy import Column, DateTime, String, Boolean, ForeignKey, func,DateTime
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.core.database import Base

class ProductImage(Base):
    __tablename__ = "product_images"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"))
    image_url = Column(String, nullable=False)
    is_primary = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())