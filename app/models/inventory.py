from sqlalchemy import Column, DateTime, Integer, Date, Boolean, Numeric, ForeignKey ,String
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.core.database import Base
from sqlalchemy.sql import func
from datetime import datetime

class InventoryBatch(Base):
    __tablename__ = "inventory_batches"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    variant_id = Column(UUID(as_uuid=True), ForeignKey("product_variants.id"), nullable=True)
    
    # Batch details
    batch_number = Column(String(50), nullable=True)
    quantity = Column(Integer, nullable=False)  # Number of units
    price = Column(Numeric(10, 2), nullable=False)  # Price per unit at time of addition
    cost_price = Column(Numeric(10, 2), nullable=True)  # Cost per unit for profit calculation
    discount_percent = Column(Integer, default=0)
    
    # Batch tracking
    production_date = Column(Date, nullable=True)
    expiry_date = Column(Date, nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    
    # Calculated properties
    @property
    def total_value(self):
        return self.quantity * self.price
    
    @property
    def days_until_expiry(self):
        if self.expiry_date:
            return (self.expiry_date - datetime.now().date()).days
        return None
    
    def __repr__(self):
        return f"<InventoryBatch {self.batch_number} - {self.quantity} units>"