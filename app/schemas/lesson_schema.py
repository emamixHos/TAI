from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class LessonGenerateRequest(BaseModel):
    class_level: str  # JSS1, JSS2, JSS3, SS1, SS2, SS3
    subject: str
    term: str  # First Term, Second Term, Third Term
    topic: str
    additional_notes: Optional[str] = ""

class LessonSaveRequest(BaseModel):
    class_level: str
    subject: str
    term: str
    topic: str
    lesson_note: str
    duration: Optional[str] = "40 minutes"
    objectives: Optional[List[str]] = []
    materials: Optional[List[str]] = []
    evaluation: Optional[str] = ""
    assignment: Optional[str] = ""

class LessonResponse(BaseModel):
    id: int
    teacher_id: int
    class_level: str
    subject: str
    term: str
    topic: str
    lesson_note: str
    duration: str
    objectives: List[str]
    materials: List[str]
    evaluation: str
    assignment: str
    created_at: datetime
    updated_at: datetime

class LessonGenerateResponse(BaseModel):
    success: bool
    content: str
    topic: str
    message: str
    lesson_id: Optional[int] = None  # ← ADDED THIS LINE