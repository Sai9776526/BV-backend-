# models/product.py
from sqlalchemy import Column, String, Boolean, ForeignKey ,Integer
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.core.database import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    name = Column(String(200), nullable=False)
    slug = Column(String(200), unique=True, nullable=False)

    category_id = Column(UUID(as_uuid=True), ForeignKey("categories.id"))
    
    # discount_percent = Column(Integer, default=0)
    is_featured = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
