from sqlalchemy import Column, String, Numeric, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.core.database import Base

class ProductVariant(Base):
    __tablename__ = "product_variants"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    
    # Variant details
    name = Column(String(100), nullable=False)  # e.g., "100g", "250g", "500g"
    weight_grams = Column(Numeric(10, 2), nullable=False)  # Weight in grams
    # price = Column(Numeric(10, 2), nullable=False)
    sku = Column(String(100), unique=True, nullable=True)
    
    # Status
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<ProductVariant {self.name} - {self.weight_grams}g>"