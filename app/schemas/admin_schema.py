from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date

class AdminStatsResponse(BaseModel):
    total_teachers: int
    total_admins: int
    total_lessons: int
    total_questions: int
    total_messages: int
    total_attendance_records: int
    active_teachers: int
    suspended_teachers: int

class TeacherStatusUpdate(BaseModel):
    teacher_id: int
    is_suspended: bool
    reason: Optional[str] = None

class SystemSettingsUpdate(BaseModel):
    setting_key: str
    setting_value: str

class TeacherListResponse(BaseModel):
    id: int
    email: str
    username: str
    first_name: str
    surname: str
    teacher_code: str
    school_name: Optional[str]
    lga: Optional[str]
    is_active: bool
    is_suspended: bool
    created_at: datetime