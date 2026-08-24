from sqlalchemy import Column, String, Integer, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class Question(BaseModel):
    __tablename__ = "questions"
    
    # Add teacher_id to track who created the question
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=True)
    subject = Column(String(100), nullable=False)
    topic = Column(String(200), nullable=False)
    class_level = Column(String(20), nullable=False)
    question_text = Column(Text, nullable=False)
    option_a = Column(String(500))
    option_b = Column(String(500))
    option_c = Column(String(500))
    option_d = Column(String(500))
    correct_answer = Column(String(10), nullable=False)
    explanation = Column(Text)
    difficulty = Column(String(20), default="medium")
    marks = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
    
    # Relationship with teacher
    teacher = relationship("Teacher", back_populates="questions")
