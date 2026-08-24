from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class QuestionGenerateRequest(BaseModel):
    class_level: str
    subject: str
    topic: str
    num_questions: Optional[int] = 10
    difficulty: Optional[str] = "medium"
    question_types: Optional[List[str]] = ["multiple_choice"]

class QuestionGenerateResponse(BaseModel):
    success: bool
    content: str
    topic: str
    message: str
    question_id: int

class QuestionSaveRequest(BaseModel):
    class_level: str
    subject: str
    topic: str
    question_text: str
    option_a: Optional[str] = None
    option_b: Optional[str] = None
    option_c: Optional[str] = None
    option_d: Optional[str] = None
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None
    difficulty: Optional[str] = "medium"
    marks: Optional[int] = 1

class QuestionResponse(BaseModel):
    id: int
    teacher_id: int
    class_level: str
    subject: str
    topic: str
    question_text: str
    option_a: Optional[str]
    option_b: Optional[str]
    option_c: Optional[str]
    option_d: Optional[str]
    correct_answer: Optional[str]
    explanation: Optional[str]
    difficulty: str
    marks: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True
