from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class SendMessageRequest(BaseModel):
    to_user_id: Optional[int] = None
    to_all: bool = False
    recipient_type: str = "teacher"  # teacher, admin, all
    subject: str
    body: str
    priority: str = "normal"
    attachment_url: Optional[str] = None

class MessageResponse(BaseModel):
    id: int
    from_user_id: int
    from_user_name: Optional[str] = None
    to_user_id: Optional[int] = None
    to_user_name: Optional[str] = None
    to_all: bool
    recipient_type: str
    subject: str
    body: str
    priority: str
    is_read: bool
    read_at: Optional[datetime]
    attachment_url: Optional[str]
    created_at: datetime

class MessageReplyRequest(BaseModel):
    original_message_id: int
    body: str

class InboxResponse(BaseModel):
    total_unread: int
    messages: List[MessageResponse]