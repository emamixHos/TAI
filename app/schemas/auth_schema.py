from pydantic import BaseModel
from typing import Optional

class LoginRequest(BaseModel):
    email: str
    password: str

class LoginResponse(BaseModel):
    success: bool
    message: str
    user_id: int
    email: str
    username: str
    role: str
    access_token: str
    token_type: str = "bearer"