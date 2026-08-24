from sqlalchemy import Column, String, Text
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class School(BaseModel):
    __tablename__ = "schools"
    
    name = Column(String(255), nullable=False)
    address = Column(Text)
    lga = Column(String(100))
    principal_name = Column(String(200))
    phone = Column(String(20))
    email = Column(String(255))
    
    # Relationship
    teachers = relationship("Teacher", back_populates="school")