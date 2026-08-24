from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select, update, desc, and_, or_, func
from datetime import datetime
from app.utils.database import get_db
from app.models.message import Message
from app.models.user import User
from app.models.teacher import Teacher
from app.schemas.message_schema import (
    SendMessageRequest, MessageResponse, MessageReplyRequest, InboxResponse
)
from app.core.auth_dependency import get_current_user
from app.core.email_service import send_message_notification

router = APIRouter()

@router.post("/send", response_model=MessageResponse)
def send_message(
    request: SendMessageRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Send a message to another user or group"""
    
    # Get sender's user info
    from_user_id = current_user.id
    
    # Get sender name for email
    sender_result = db.execute(
        select(User.username).where(User.id == from_user_id)
    )
    sender_name = sender_result.scalar_one_or_none() or "A teacher"
    
    # Determine recipients
    recipient_ids = []
    recipient_emails = []
    
    if request.to_all:
        # Send to all teachers or all admins
        if request.recipient_type == "teacher":
            # Get all teacher user IDs and emails
            result = db.execute(
                select(User.id, User.email).where(User.role == "teacher")
            )
            rows = result.fetchall()
            recipient_ids = [row[0] for row in rows]
            recipient_emails = [row[1] for row in rows]
        elif request.recipient_type == "admin":
            result = db.execute(
                select(User.id, User.email).where(User.role == "admin")
            )
            rows = result.fetchall()
            recipient_ids = [row[0] for row in rows]
            recipient_emails = [row[1] for row in rows]
        else:
            result = db.execute(
                select(User.id, User.email).where(User.is_active == True)
            )
            rows = result.fetchall()
            recipient_ids = [row[0] for row in rows]
            recipient_emails = [row[1] for row in rows]
    else:
        # Send to specific user
        if not request.to_user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="to_user_id required when to_all is false"
            )
        recipient_ids = [request.to_user_id]
        # Get recipient email
        result = db.execute(
            select(User.email).where(User.id == request.to_user_id)
        )
        recipient_email = result.scalar_one_or_none()
        if recipient_email:
            recipient_emails = [recipient_email]
    
    # Create messages for each recipient
    sent_messages = []
    email_notification_count = 0
    
    for idx, to_id in enumerate(recipient_ids):
        # Skip sending to self
        if to_id == from_user_id:
            continue
            
        new_message = Message(
            from_user_id=from_user_id,
            to_user_id=to_id,
            to_all=request.to_all,
            recipient_type=request.recipient_type,
            subject=request.subject,
            body=request.body,
            priority=request.priority,
            attachment_url=request.attachment_url
        )
        db.add(new_message)
        sent_messages.append(new_message)
        
        # Send email notification to recipient (except self) - SYNC (no await)
        if to_id != from_user_id and idx < len(recipient_emails):
            recipient_email = recipient_emails[idx]
            if recipient_email:
                try:
                    email_sent = send_message_notification(
                        to_email=recipient_email,
                        from_name=sender_name,
                        subject=request.subject,
                        message_preview=request.body
                    )
                    if email_sent:
                        email_notification_count += 1
                except Exception as e:
                    print(f"Failed to send email notification: {e}")
    
    db.commit()
    
    # Refresh the first message to return
    if sent_messages:
        db.refresh(sent_messages[0])
        
        return MessageResponse(
            id=sent_messages[0].id,
            from_user_id=from_user_id,
            from_user_name=sender_name,
            to_user_id=request.to_user_id,
            to_all=request.to_all,
            recipient_type=request.recipient_type,
            subject=request.subject,
            body=request.body,
            priority=request.priority,
            is_read=False,
            read_at=None,
            attachment_url=request.attachment_url,
            created_at=sent_messages[0].created_at
        )
    
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="No messages sent"
    )

@router.get("/inbox", response_model=InboxResponse)
def get_inbox(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 50,
    offset: int = 0
):
    """Get all messages received by the current user"""
    
    user_id = current_user.id
    
    # Get total unread count
    result = db.execute(
        select(Message).where(
            Message.to_user_id == user_id,
            Message.is_read == False
        )
    )
    unread_messages = result.scalars().all()
    total_unread = len(unread_messages)
    
    # Get messages
    result = db.execute(
        select(Message)
        .where(Message.to_user_id == user_id)
        .order_by(desc(Message.created_at))
        .offset(offset)
        .limit(limit)
    )
    messages = result.scalars().all()
    
    # Get sender names
    message_list = []
    for msg in messages:
        # Get sender name
        sender_result = db.execute(
            select(User.username).where(User.id == msg.from_user_id)
        )
        sender_name = sender_result.scalar_one_or_none()
        
        # Get recipient name if specific
        recipient_name = None
        if msg.to_user_id:
            recipient_result = db.execute(
                select(User.username).where(User.id == msg.to_user_id)
            )
            recipient_name = recipient_result.scalar_one_or_none()
        
        message_list.append(MessageResponse(
            id=msg.id,
            from_user_id=msg.from_user_id,
            from_user_name=sender_name,
            to_user_id=msg.to_user_id,
            to_user_name=recipient_name,
            to_all=msg.to_all,
            recipient_type=msg.recipient_type,
            subject=msg.subject,
            body=msg.body,
            priority=msg.priority,
            is_read=msg.is_read,
            read_at=msg.read_at,
            attachment_url=msg.attachment_url,
            created_at=msg.created_at
        ))
    
    return InboxResponse(
        total_unread=total_unread,
        messages=message_list
    )

@router.get("/outbox")
def get_outbox(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 50,
    offset: int = 0
):
    """Get all messages sent by the current user"""
    
    user_id = current_user.id
    
    result = db.execute(
        select(Message)
        .where(Message.from_user_id == user_id)
        .order_by(desc(Message.created_at))
        .offset(offset)
        .limit(limit)
    )
    messages = result.scalars().all()
    
    message_list = []
    for msg in messages:
        # Get recipient name if specific
        recipient_name = None
        if msg.to_user_id:
            recipient_result = db.execute(
                select(User.username).where(User.id == msg.to_user_id)
            )
            recipient_name = recipient_result.scalar_one_or_none()
        
        message_list.append({
            "id": msg.id,
            "recipient_type": msg.recipient_type,
            "subject": msg.subject,
            "body": msg.body,
            "priority": msg.priority,
            "is_read": msg.is_read,
            "created_at": msg.created_at,
            "recipient_name": recipient_name
        })
    
    return {
        "success": True,
        "total": len(message_list),
        "messages": message_list
    }

@router.get("/{message_id}")
def get_message(
    message_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific message and mark as read"""
    
    user_id = current_user.id
    
    result = db.execute(
        select(Message).where(Message.id == message_id)
    )
    message = result.scalar_one_or_none()
    
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    # Check if user has permission to view this message
    if message.to_user_id != user_id and message.from_user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Mark as read if user is recipient and not already read
    if message.to_user_id == user_id and not message.is_read:
        message.is_read = True
        message.read_at = datetime.utcnow()
        db.commit()
        db.refresh(message)
    
    # Get sender and recipient names
    sender_result = db.execute(
        select(User.username).where(User.id == message.from_user_id)
    )
    sender_name = sender_result.scalar_one_or_none()
    
    recipient_name = None
    if message.to_user_id:
        recipient_result = db.execute(
            select(User.username).where(User.id == message.to_user_id)
        )
        recipient_name = recipient_result.scalar_one_or_none()
    
    return {
        "id": message.id,
        "from_user_id": message.from_user_id,
        "from_user_name": sender_name,
        "to_user_id": message.to_user_id,
        "to_user_name": recipient_name,
        "to_all": message.to_all,
        "recipient_type": message.recipient_type,
        "subject": message.subject,
        "body": message.body,
        "priority": message.priority,
        "is_read": message.is_read,
        "read_at": message.read_at,
        "attachment_url": message.attachment_url,
        "created_at": message.created_at
    }

@router.post("/{message_id}/reply")
def reply_to_message(
    message_id: int,
    request: MessageReplyRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Reply to a message"""
    
    # Get original message
    result = db.execute(
        select(Message).where(Message.id == message_id)
    )
    original = result.scalar_one_or_none()
    
    if not original:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Original message not found"
        )
    
    # Create reply (send to original sender)
    new_message = Message(
        from_user_id=current_user.id,
        to_user_id=original.from_user_id,
        to_all=False,
        recipient_type="specific",
        subject=f"Re: {original.subject}",
        body=request.body,
        priority=original.priority
    )
    
    db.add(new_message)
    db.commit()
    db.refresh(new_message)
    
    return {
        "success": True,
        "message": "Reply sent successfully",
        "reply_id": new_message.id
    }

@router.delete("/{message_id}")
def delete_message(
    message_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a message (soft delete for sender/recipient)"""
    
    user_id = current_user.id
    
    result = db.execute(
        select(Message).where(Message.id == message_id)
    )
    message = result.scalar_one_or_none()
    
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    # Check if user is sender or recipient
    if message.from_user_id != user_id and message.to_user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    db.delete(message)
    db.commit()
    
    return {
        "success": True,
        "message": "Message deleted successfully"
    }