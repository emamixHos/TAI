from sqlalchemy import Column, String, Integer, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class Lesson(BaseModel):
    __tablename__ = "lessons"
    
    teacher_id = Column(Integer, ForeignKey("teachers.id", ondelete="CASCADE"), nullable=False)
    class_level = Column(String(20), nullable=False)
    subject = Column(String(100), nullable=False)
    term = Column(String(20), nullable=False)
    topic = Column(String(200), nullable=False)
    lesson_note = Column(Text, nullable=False)
    duration = Column(String(20), default="40 minutes")
    objectives = Column(JSON, default=list)
    materials = Column(JSON, default=list)
    evaluation = Column(Text, default="")
    assignment = Column(Text, default="")
    
    # Note: created_at and updated_at are inherited from BaseModel
    # No need to redefine them here
    
    # Relationship back to teacher
    teacher = relationship("Teacher", back_populates="lessons")