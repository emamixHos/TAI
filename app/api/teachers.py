from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select, update, delete
from datetime import datetime
from app.utils.database import get_db
from app.models.teacher import Teacher
from app.models.user import User, UserRole
from app.models.school import School
from app.schemas.teacher_schema import (
    TeacherRegistrationRequest, TeacherRegistrationResponse,
    TeacherUpdateRequest, TeacherResponse, TeacherDetailResponse
)
from app.core.auth_dependency import get_current_user, get_current_admin
from app.core.auth_service import get_password_hash
from app.core.email_service import send_welcome_email
from app.utils.helpers import generate_teacher_code

router = APIRouter()

@router.post("/register", response_model=TeacherRegistrationResponse)
def register_teacher(
    request: TeacherRegistrationRequest,
    current_admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Register a new teacher (Admin only)"""
    
    try:
        # Check if user already exists
        existing_user = db.execute(
            select(User).where(User.email == request.email)
        ).scalar_one_or_none()
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists"
            )
        
        # Check if username exists
        existing_username = db.execute(
            select(User).where(User.username == request.username)
        ).scalar_one_or_none()
        
        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
        
        # Create user
        user = User(
            email=request.email,
            username=request.username,
            password_hash=get_password_hash(request.password),
            role=UserRole.TEACHER,
            is_active=True
        )
        db.add(user)
        db.flush()
        
        # Generate teacher code
        teacher_code = generate_teacher_code("TCH")
        
        # Create teacher profile
        teacher = Teacher(
            user_id=user.id,
            first_name=request.first_name,
            surname=request.surname,
            other_name=request.other_name,
            gender=request.gender.value if hasattr(request.gender, 'value') else str(request.gender),
            marital_status=request.marital_status.value if hasattr(request.marital_status, 'value') else request.marital_status,
            date_of_birth=request.date_of_birth,
            phone=request.phone,
            home_address=request.home_address,
            lga=request.lga,
            school_id=request.school_id,
            subjects_assigned=request.subjects_assigned or [],
            classes_assigned=request.classes_assigned or [],
            teacher_code=teacher_code,
            employment_date=request.employment_date or datetime.now().date()
        )
        db.add(teacher)
        db.commit()
        db.refresh(teacher)
        
        # Try to send welcome email
        try:
            send_welcome_email(
                to_email=request.email,
                name=f"{request.first_name} {request.surname}",
                username=request.username,
                password=request.password
            )
            email_sent = True
        except Exception as e:
            print(f"⚠️ Email not sent: {e}")
            email_sent = False
        
        return TeacherRegistrationResponse(
            success=True,
            message="Teacher registered successfully" + (" Email sent!" if email_sent else ""),
            teacher_id=teacher.id,
            user_id=user.id,
            teacher_code=teacher.teacher_code,
            email=user.email
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"❌ Registration error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )

@router.get("/")
def get_teachers(
    current_admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """Get all teachers (Admin only)"""
    try:
        teachers = db.execute(
            select(Teacher)
            .offset(skip)
            .limit(limit)
            .order_by(Teacher.surname, Teacher.first_name)
        ).scalars().all()
        
        result = []
        for t in teachers:
            user = db.execute(
                select(User).where(User.id == t.user_id)
            ).scalar_one_or_none()
            school = db.execute(
                select(School).where(School.id == t.school_id)
            ).scalar_one_or_none()
            result.append({
                "id": t.id,
                "first_name": t.first_name,
                "surname": t.surname,
                "email": user.email if user else None,
                "teacher_code": t.teacher_code,
                "school_name": school.name if school else None,
                "lga": t.lga,
                "is_active": user.is_active if user else False
            })
        
        return {
            "success": True,
            "teachers": result,
            "total": len(result)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@router.get("/me")
def get_my_profile(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current teacher's profile"""
    try:
        # Get teacher profile
        teacher = db.execute(
            select(Teacher).where(Teacher.user_id == current_user.id)
        ).scalar_one_or_none()
        
        if not teacher:
            return {
                "success": False,
                "detail": "Teacher profile not found. Please contact admin."
            }
        
        # Get school
        school = db.execute(
            select(School).where(School.id == teacher.school_id)
        ).scalar_one_or_none() if teacher.school_id else None
        
        # Build response
        return {
            "success": True,
            "id": teacher.id,
            "user_id": teacher.user_id,
            "first_name": teacher.first_name,
            "surname": teacher.surname,
            "other_name": teacher.other_name,
            "gender": teacher.gender,
            "marital_status": teacher.marital_status,
            "date_of_birth": teacher.date_of_birth.isoformat() if teacher.date_of_birth else None,
            "phone": teacher.phone,
            "home_address": teacher.home_address,
            "profile_picture": teacher.profile_picture,
            "email": current_user.email,
            "username": current_user.username,
            "is_active": current_user.is_active,
            "is_suspended": current_user.is_suspended if hasattr(current_user, 'is_suspended') else False,
            "school_id": teacher.school_id,
            "school_name": school.name if school else None,
            "lga": teacher.lga,
            "employment_date": teacher.employment_date.isoformat() if teacher.employment_date else None,
            "teacher_code": teacher.teacher_code,
            "subjects_assigned": teacher.subjects_assigned or [],
            "classes_assigned": teacher.classes_assigned or [],
            "created_at": teacher.created_at.isoformat() if teacher.created_at else None,
            "updated_at": teacher.updated_at.isoformat() if teacher.updated_at else None
        }
        
    except Exception as e:
        print(f"❌ Error getting teacher profile: {e}")
        return {"success": False, "detail": str(e)}

@router.get("/{teacher_id}")
def get_teacher(
    teacher_id: int,
    current_admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get a specific teacher by ID (Admin only)"""
    try:
        teacher = db.execute(
            select(Teacher).where(Teacher.id == teacher_id)
        ).scalar_one_or_none()
        
        if not teacher:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Teacher not found"
            )
        
        user = db.execute(
            select(User).where(User.id == teacher.user_id)
        ).scalar_one_or_none()
        school = db.execute(
            select(School).where(School.id == teacher.school_id)
        ).scalar_one_or_none() if teacher.school_id else None
        
        return {
            "success": True,
            "id": teacher.id,
            "user_id": teacher.user_id,
            "first_name": teacher.first_name,
            "surname": teacher.surname,
            "other_name": teacher.other_name,
            "gender": teacher.gender,
            "marital_status": teacher.marital_status,
            "date_of_birth": teacher.date_of_birth.isoformat() if teacher.date_of_birth else None,
            "phone": teacher.phone,
            "home_address": teacher.home_address,
            "profile_picture": teacher.profile_picture,
            "email": user.email if user else None,
            "username": user.username if user else None,
            "is_active": user.is_active if user else False,
            "is_suspended": user.is_suspended if hasattr(user, 'is_suspended') else False,
            "school_id": teacher.school_id,
            "school_name": school.name if school else None,
            "lga": teacher.lga,
            "employment_date": teacher.employment_date.isoformat() if teacher.employment_date else None,
            "teacher_code": teacher.teacher_code,
            "subjects_assigned": teacher.subjects_assigned or [],
            "classes_assigned": teacher.classes_assigned or [],
            "created_at": teacher.created_at.isoformat() if teacher.created_at else None,
            "updated_at": teacher.updated_at.isoformat() if teacher.updated_at else None
        }
    except HTTPException:
        raise
    except Exception as e:
        return {"success": False, "detail": str(e)}
