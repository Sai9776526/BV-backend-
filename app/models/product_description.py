# models/product_nutrition.py
from sqlalchemy import Column, String, ForeignKey,Text,JSON
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.core.database import Base

class ProductDescription(Base):
    __tablename__ = "product_descriptions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"))

    description = Column(Text)
    ingredients = Column(Text)
    nutrition_facts = Column(JSON)  
    benefits = Column(Text)
    storage_instructions = Column(Text)
