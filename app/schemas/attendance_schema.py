from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ClockInRequest(BaseModel):
    pass  # No fields needed, teacher_id comes from auth

class ClockOutRequest(BaseModel):
    pass

class BreakRequest(BaseModel):
    action: str  # "start" or "end"

class AttendanceResponse(BaseModel):
    id: int
    teacher_id: int
    date: datetime
    clock_in: datetime
    clock_out: Optional[datetime]
    break_start: Optional[datetime]
    break_end: Optional[datetime]
    total_hours: Optional[str]
    status: str
    created_at: datetime
    updated_at: datetime

class AttendanceSummaryResponse(BaseModel):
    date: str
    clock_in: Optional[str]
    clock_out: Optional[str]
    total_hours: Optional[str]
    status: str