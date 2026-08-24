from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import date, datetime
from enum import Enum

class GenderEnum(str, Enum):
    MALE = "male"
    FEMALE = "female"

class MaritalStatusEnum(str, Enum):
    SINGLE = "single"
    MARRIED = "married"
    DIVORCED = "divorced"
    WIDOWED = "widowed"

# Original class (keep for compatibility)
class TeacherRegisterRequest(BaseModel):
    # Personal Information
    first_name: str
    surname: str
    other_name: Optional[str] = None
    gender: str  # Male/Female
    marital_status: str  # Married/Single/Divorced/Widowed
    date_of_birth: date
    phone: str
    home_address: str
    
    # Employment Information
    school_name: str
    lga: str
    employment_date: date
    subjects_assigned: list[str]  # e.g., ["Mathematics", "Basic Science"]
    classes_assigned: list[str]    # e.g., ["JSS1", "JSS2"]
    
    # Login Credentials
    email: str
    username: str
    password: str

# New classes for the teachers.py API
class TeacherRegistrationRequest(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)
    first_name: str = Field(..., min_length=2, max_length=50)
    surname: str = Field(..., min_length=2, max_length=50)
    other_name: Optional[str] = Field(None, max_length=50)
    gender: GenderEnum
    marital_status: Optional[MaritalStatusEnum] = None
    date_of_birth: Optional[date] = None
    phone: str = Field(..., min_length=10, max_length=15)
    home_address: Optional[str] = None
    lga: str
    school_id: int
    subjects_assigned: Optional[List[str]] = []
    classes_assigned: Optional[List[str]] = []
    employment_date: Optional[date] = None

class TeacherRegistrationResponse(BaseModel):
    success: bool
    message: str
    teacher_id: int
    user_id: int
    teacher_code: str
    email: str

class TeacherUpdateRequest(BaseModel):
    first_name: Optional[str] = Field(None, min_length=2, max_length=50)
    surname: Optional[str] = Field(None, min_length=2, max_length=50)
    other_name: Optional[str] = Field(None, max_length=50)
    gender: Optional[GenderEnum] = None
    marital_status: Optional[MaritalStatusEnum] = None
    date_of_birth: Optional[date] = None
    phone: Optional[str] = Field(None, min_length=10, max_length=15)
    home_address: Optional[str] = None
    lga: Optional[str] = None
    school_id: Optional[int] = None
    subjects_assigned: Optional[List[str]] = None
    classes_assigned: Optional[List[str]] = None
    is_active: Optional[bool] = None

class TeacherResponse(BaseModel):
    success: bool
    message: str
    teacher_id: int
    teacher_code: str
    email: str
    username: str

class TeacherDetailResponse(BaseModel):
    id: int
    user_id: int
    first_name: str
    surname: str
    other_name: Optional[str]
    gender: Optional[str]
    marital_status: Optional[str]
    date_of_birth: Optional[date]
    phone: Optional[str]
    home_address: Optional[str]
    profile_picture: Optional[str]
    school_id: Optional[int]
    lga: Optional[str]
    employment_date: Optional[date]
    teacher_code: str
    subjects_assigned: Optional[List[str]]
    classes_assigned: Optional[List[str]]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class TeacherListResponse(BaseModel):
    id: int
    first_name: str
    surname: str
    teacher_code: str
    email: str
    phone: Optional[str]
    school_name: Optional[str]
    lga: Optional[str]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
