from sqlalchemy import Column, String, Text,Boolean
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.core.database import Base

class Category(Base):
    __tablename__ = "categories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), unique=True, nullable=False)
    slug = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    image_url = Column(String, nullable=True)  # Cloudinary image URL
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<Category {self.name}>"