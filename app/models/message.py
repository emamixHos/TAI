from sqlalchemy import Column, String, Integer, ForeignKey, Text, Boolean, DateTime
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class Message(BaseModel):
    __tablename__ = "messages"
    
    from_user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    to_user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    to_all = Column(Boolean, default=False)
    recipient_type = Column(String(20), default="teacher")  # all_teachers, all_admins, specific
    subject = Column(String(255), nullable=False)
    body = Column(Text, nullable=False)
    priority = Column(String(20), default="normal")  # high, medium, low, urgent
    is_read = Column(Boolean, default=False)
    read_at = Column(DateTime(timezone=True), nullable=True)
    attachment_url = Column(String(500), nullable=True)
    
    # Relationships
    from_user = relationship("User", foreign_keys=[from_user_id])
    to_user = relationship("User", foreign_keys=[to_user_id])