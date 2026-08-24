from sqlalchemy import Column, String, Integer, ForeignKey, Date, Text, JSON
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class Teacher(BaseModel):
    __tablename__ = "teachers"

    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    first_name = Column(String(100), nullable=False)
    surname = Column(String(100), nullable=False)
    other_name = Column(String(100))
    gender = Column(String(10))
    marital_status = Column(String(20))
    date_of_birth = Column(Date)
    phone = Column(String(20))
    home_address = Column(Text)
    profile_picture = Column(String(500))
    school_id = Column(Integer, ForeignKey("schools.id"))
    lga = Column(String(100))
    employment_date = Column(Date)
    teacher_code = Column(String(50), unique=True)
    subjects_assigned = Column(JSON, default=list)
    classes_assigned = Column(JSON, default=list)

    # Relationships
    user = relationship("User")
    school = relationship("School")
    lessons = relationship("Lesson", back_populates="teacher")
    questions = relationship("Question", back_populates="teacher")
