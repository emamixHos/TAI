from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.utils.database import get_db
from app.models.user import User, UserRole
from app.schemas.auth_schema import LoginRequest, LoginResponse
from app.core.auth_service import verify_password, create_access_token, get_password_hash
from app.core.auth_dependency import get_current_user, get_current_admin

router = APIRouter()

@router.post("/login", response_model=LoginResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    print(f"🔐 Login attempt for: {request.email}")
    
    # Find user by email
    user = db.execute(
        select(User).where(User.email == request.email)
    ).scalar_one_or_none()
    
    if not user:
        print(f"❌ User not found: {request.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Check if user is suspended
    if hasattr(user, 'is_suspended') and user.is_suspended:
        print(f"❌ User is suspended: {request.email}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account has been suspended. Please contact admin."
        )
    
    # Check if user is active
    if not user.is_active:
        print(f"❌ User is inactive: {request.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is inactive. Please contact admin."
        )
    
    # Verify password
    if not verify_password(request.password, user.password_hash):
        print(f"❌ Invalid password for: {request.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Get role value - handle both Enum and string
    if hasattr(user.role, 'value'):
        role_value = user.role.value
    else:
        role_value = str(user.role)
    
    # Create JWT token
    token_data = {
        "sub": user.email, 
        "user_id": user.id, 
        "role": role_value
    }
    access_token = create_access_token(data=token_data)
    
    print(f"✅ Login successful: {request.email}")
    
    return LoginResponse(
        success=True,
        message="Login successful",
        user_id=user.id,
        email=user.email,
        username=user.username,
        role=role_value,
        access_token=access_token,
        token_type="bearer"
    )

@router.post("/forgot-password")
def forgot_password(request: dict, db: Session = Depends(get_db)):
    """Send password reset email"""
    
    email = request.get("email")
    
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is required"
        )
    
    # Find user
    user = db.execute(
        select(User).where(User.email == email)
    ).scalar_one_or_none()
    
    if not user:
        # For security, don't reveal if email exists
        return {
            "success": True,
            "message": "If your email is registered, you will receive a password reset link."
        }
    
    # Generate temporary password
    import secrets
    import string
    from app.models.teacher import Teacher
    from app.core.email_service import send_password_reset_email
    
    alphabet = string.ascii_letters + string.digits
    temp_password = ''.join(secrets.choice(alphabet) for _ in range(10))
    
    # Update password
    user.password_hash = get_password_hash(temp_password)
    db.commit()
    
    # Get teacher name for email
    teacher = db.execute(
        select(Teacher).where(Teacher.user_id == user.id)
    ).scalar_one_or_none()
    name = teacher.first_name if teacher else user.username
    
    # Send email with temporary password
    try:
        send_password_reset_email(
            to_email=email,
            name=name,
            temp_password=temp_password
        )
        email_sent = True
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        email_sent = False
    
    return {
        "success": True,
        "message": "A temporary password has been sent to your email. Please check your inbox."
    }

@router.get("/me")
def get_me(current_user = Depends(get_current_user)):
    """Get current user info (requires JWT token)"""
    # Get role value
    if hasattr(current_user.role, 'value'):
        role_value = current_user.role.value
    else:
        role_value = str(current_user.role)
    
    return {
        "success": True,
        "user": {
            "id": current_user.id,
            "email": current_user.email,
            "username": current_user.username,
            "role": role_value,
            "is_active": current_user.is_active,
            "is_suspended": current_user.is_suspended if hasattr(current_user, 'is_suspended') else False,
            "last_login": current_user.last_login
        }
    }

@router.get("/admin-only")
def admin_only(current_admin = Depends(get_current_admin)):
    """Admin only endpoint (requires ADMIN role)"""
    # Get role value
    if hasattr(current_admin.role, 'value'):
        role_value = current_admin.role.value
    else:
        role_value = str(current_admin.role)
    
    return {
        "success": True,
        "message": "Welcome admin!",
        "admin": {
            "id": current_admin.id,
            "email": current_admin.email,
            "username": current_admin.username,
            "role": role_value
        }
    }