from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class SchoolCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    address: Optional[str] = None
    lga: Optional[str] = None
    principal_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None

class SchoolUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=255)
    address: Optional[str] = None
    lga: Optional[str] = None
    principal_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None

class SchoolResponse(BaseModel):
    id: int
    name: str
    address: Optional[str]
    lga: Optional[str]
    principal_name: Optional[str]
    phone: Optional[str]
    email: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True
