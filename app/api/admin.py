from fastapi import APIRouter, Depends, HTTPException, status
from fastapi import UploadFile, File  # ← Add this
import uuid  # ← Add this
import os    # ← Add this
from sqlalchemy.orm import Session
from sqlalchemy import select, update, delete, and_, or_, func
from datetime import datetime
from app.utils.database import get_db
from app.models.user import User
from app.models.teacher import Teacher
from app.models.school import School
from app.models.attendance import Attendance
from app.models.lesson import Lesson
from app.models.question import Question
from app.models.message import Message
from app.schemas.teacher_schema import (
    TeacherRegistrationRequest, TeacherRegistrationResponse,
    TeacherUpdateRequest, TeacherResponse
)
from app.schemas.school_schema import (
    SchoolCreate, SchoolUpdate, SchoolResponse
)
from app.core.auth_dependency import get_current_admin
from app.core.auth_service import get_password_hash
from app.core.email_service import send_password_reset_email, send_welcome_email
from app.utils.helpers import generate_teacher_code
from app.utils.lga_list import EDO_LGAS

router = APIRouter()

# ============================================
# DASHBOARD STATS ENDPOINT
# ============================================

@router.get("/stats")
def get_admin_stats(
    current_admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get complete dashboard statistics for admin"""
    try:
        # Total teachers - count all teachers
        total_teachers = db.query(Teacher).count()
        
        # Active teachers - join with User table to check active status
        active_teachers = db.query(Teacher).join(User, Teacher.user_id == User.id).filter(User.is_active == True).count()
        
        # Total schools
        total_schools = db.query(School).count()
        
        # Today's attendance
        today = datetime.now().date()
        today_attendance = db.query(Attendance).filter(
            func.date(Attendance.date) == today.isoformat()
        ).count()
        
        # Total lesson notes
        total_lessons = db.query(Lesson).count()
        
        # Total questions
        total_questions = db.query(Question).count()
        
        # Recent teachers (last 5)
        recent_teachers = db.query(Teacher).order_by(Teacher.created_at.desc()).limit(5).all()
        
        # Recent lessons (last 5)
        recent_lessons = db.query(Lesson).order_by(Lesson.created_at.desc()).limit(5).all()
        
        # Prepare recent teachers data
        recent_teachers_data = []
        for t in recent_teachers:
            user = db.query(User).filter(User.id == t.user_id).first()
            school = db.query(School).filter(School.id == t.school_id).first() if t.school_id else None
            recent_teachers_data.append({
                "id": t.id,
                "name": f"{t.first_name} {t.surname}",
                "teacher_code": t.teacher_code,
                "email": user.email if user else None,
                "school_name": school.name if school else None,
                "created_at": t.created_at.isoformat() if t.created_at else None
            })
        
        # Prepare recent lessons data
        recent_lessons_data = []
        for l in recent_lessons:
            teacher = db.query(Teacher).filter(Teacher.id == l.teacher_id).first()
            recent_lessons_data.append({
                "id": l.id,
                "topic": l.topic,
                "subject": l.subject,
                "class_level": l.class_level,
                "teacher_name": f"{teacher.first_name} {teacher.surname}" if teacher else "Unknown",
                "created_at": l.created_at.isoformat() if l.created_at else None
            })
        
        return {
            "success": True,
            "stats": {
                "total_teachers": total_teachers,
                "active_teachers": active_teachers,
                "total_schools": total_schools,
                "today_attendance": today_attendance,
                "total_lessons": total_lessons,
                "total_questions": total_questions,
                "recent_teachers": recent_teachers_data,
                "recent_lessons": recent_lessons_data
            }
        }
    except Exception as e:
        print(f"❌ Error getting stats: {e}")
        return {"success": False, "error": str(e)}

# ============================================
# SCHOOL MANAGEMENT ENDPOINTS
# ============================================

@router.get("/schools")
def get_schools(
    current_admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all schools (Admin only)"""
    try:
        schools = db.query(School).all()
        return {
            "success": True,
            "schools": [
                {
                    "id": s.id,
                    "name": s.name,
                    "address": s.address,
                    "lga": s.lga,
                    "principal_name": s.principal_name,
                    "phone": s.phone,
                    "email": s.email,
                    "created_at": s.created_at.isoformat() if s.created_at else None
                }
                for s in schools
            ]
        }
    except Exception as e:
        print(f"❌ Error getting schools: {e}")
        return {"success": False, "error": str(e)}

@router.post("/schools")
def create_school(
    request: SchoolCreate,
    current_admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create a new school (Admin only)"""
    try:
        # Check if school already exists
        existing = db.query(School).filter(School.name == request.name).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A school with this name already exists"
            )
        
        # Create new school
        school = School(
            name=request.name,
            address=request.address,
            lga=request.lga,
            principal_name=request.principal_name,
            phone=request.phone,
            email=request.email
        )
        db.add(school)
        db.commit()
        db.refresh(school)
        
        return {
            "success": True,
            "message": "School created successfully",
            "school": {
                "id": school.id,
                "name": school.name,
                "address": school.address,
                "lga": school.lga,
                "principal_name": school.principal_name,
                "phone": school.phone,
                "email": school.email
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating school: {e}")
        return {"success": False, "error": str(e)}

@router.get("/schools/{school_id}")
def get_school(
    school_id: int,
    current_admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get a specific school by ID (Admin only)"""
    try:
        school = db.query(School).filter(School.id == school_id).first()
        if not school:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="School not found"
            )
        
        return {
            "success": True,
            "school": {
                "id": school.id,
                "name": school.name,
                "address": school.address,
                "lga": school.lga,
                "principal_name": school.principal_name,
                "phone": school.phone,
                "email": school.email,
                "created_at": school.created_at.isoformat() if school.created_at else None,
                "updated_at": school.updated_at.isoformat() if school.updated_at else None
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error getting school: {e}")
        return {"success": False, "error": str(e)}

@router.put("/schools/{school_id}")
def update_school(
    school_id: int,
    request: SchoolUpdate,
    current_admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update a school (Admin only)"""
    try:
        school = db.query(School).filter(School.id == school_id).first()
        if not school:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="School not found"
            )
        
        # Update fields
        update_data = request.dict(exclude_unset=True)
        for key, value in update_data.items():
            if hasattr(school, key) and value is not None:
                setattr(school, key, value)
        
        db.commit()
        db.refresh(school)
        
        return {
            "success": True,
            "message": "School updated successfully",
            "school": {
                "id": school.id,
                "name": school.name,
                "address": school.address,
                "lga": school.lga,
                "principal_name": school.principal_name,
                "phone": school.phone,
                "email": school.email
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"❌ Error updating school: {e}")
        return {"success": False, "error": str(e)}

@router.delete("/schools/{school_id}")
def delete_school(
    school_id: int,
    current_admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete a school (Admin only)"""
    try:
        school = db.query(School).filter(School.id == school_id).first()
        if not school:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="School not found"
            )
        
        # Check if school has teachers
        teachers = db.query(Teacher).filter(Teacher.school_id == school_id).all()
        if teachers:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot delete school with {len(teachers)} teachers assigned. Please reassign or delete teachers first."
            )
        
        db.delete(school)
        db.commit()
        
        return {
            "success": True,
            "message": "School deleted successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"❌ Error deleting school: {e}")
        return {"success": False, "error": str(e)}

# ============================================
# TEACHER MANAGEMENT ENDPOINTS
# ============================================

@router.get("/teachers")
def get_all_teachers(
    current_admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    search: str = None,
    school_id: int = None
):
    """Get all teachers (Admin only)"""
    try:
        query = select(Teacher)
        
        if search:
            query = query.where(
                or_(
                    Teacher.first_name.contains(search),
                    Teacher.surname.contains(search),
                    Teacher.teacher_code.contains(search)
                )
            )
        
        if school_id:
            query = query.where(Teacher.school_id == school_id)
        
        query = query.offset(skip).limit(limit).order_by(Teacher.surname, Teacher.first_name)
        
        teachers = db.execute(query).scalars().all()
        
        # Get user info for each teacher
        result = []
        for teacher in teachers:
            user = db.execute(
                select(User).where(User.id == teacher.user_id)
            ).scalar_one_or_none()
            
            school = db.execute(
                select(School).where(School.id == teacher.school_id)
            ).scalar_one_or_none()
            
            result.append({
                "id": teacher.id,
                "user_id": teacher.user_id,
                "first_name": teacher.first_name,
                "surname": teacher.surname,
                "other_name": teacher.other_name,
                "email": user.email if user else None,
                "phone": teacher.phone,
                "teacher_code": teacher.teacher_code,
                "school_name": school.name if school else None,
                "lga": teacher.lga,
                "is_active": user.is_active if user else False,
                "created_at": teacher.created_at.isoformat() if teacher.created_at else None
            })
        
        return {
            "success": True,
            "teachers": result,
            "total": len(result)
        }
    except Exception as e:
        print(f"❌ Error getting teachers: {e}")
        return {"success": False, "error": str(e)}

# ============================================
# TEACHER REGISTRATION ENDPOINT
# ============================================

@router.post("/register-teacher", response_model=TeacherRegistrationResponse)
def register_teacher(
    request: TeacherRegistrationRequest,
    current_admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Register a new teacher (Admin only)"""
    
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
        role="teacher",
        is_active=True
    )
    db.add(user)
    db.flush()
    
    # Generate teacher code
    teacher_code = generate_teacher_code(request.first_name, request.surname)
    
    # Create teacher profile
    teacher = Teacher(
        user_id=user.id,
        first_name=request.first_name,
        surname=request.surname,
        other_name=request.other_name,
        gender=request.gender.value if hasattr(request.gender, 'value') else request.gender,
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
    
    # Send welcome email
    try:
        send_welcome_email(
            to_email=request.email,
            name=f"{request.first_name} {request.surname}",
            username=request.username,
            password=request.password
        )
        email_sent = True
    except Exception as e:
        print(f"❌ Failed to send welcome email: {e}")
        email_sent = False
    
    return TeacherRegistrationResponse(
        success=True,
        message="Teacher registered successfully" + (" Email sent!" if email_sent else " (Email failed to send)"),
        teacher_id=teacher.id,
        user_id=user.id,
        teacher_code=teacher.teacher_code,
        email=user.email
    )

# ============================================
# LGA ENDPOINT
# ============================================

@router.get("/lgas")
def get_lgas():
    """Get list of all Edo State LGAs"""
    return {
        "success": True,
        "lgas": EDO_LGAS
    }

@router.get("/teachers/{teacher_id}")
def get_teacher_detail(
    teacher_id: int,
    current_admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get teacher details (Admin only)"""
    try:
        # Get teacher
        teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
        
        if not teacher:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Teacher not found"
            )
        
        # Get user
        user = db.query(User).filter(User.id == teacher.user_id).first()
        
        # Get school
        school = db.query(School).filter(School.id == teacher.school_id).first() if teacher.school_id else None
        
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
        print(f"❌ Error getting teacher detail: {e}")
        return {"success": False, "detail": str(e)}
    

# ============================================
# UPLOAD TEACHER PICTURE
# ============================================

@router.post("/teachers/{teacher_id}/upload-picture")
def upload_teacher_picture(
    teacher_id: int,
    file: UploadFile = File(...),
    current_admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Upload profile picture for a teacher"""
    try:
        # Validate file type
        if file.content_type not in ["image/jpeg", "image/png", "image/gif"]:
            raise HTTPException(
                status_code=400, 
                detail="Only JPEG, PNG and GIF images are allowed"
            )
        
        # Validate file size (max 2MB)
        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)
        if file_size > 2 * 1024 * 1024:
            raise HTTPException(
                status_code=400,
                detail="File size exceeds 2MB limit"
            )
        
        # Generate unique filename
        import uuid
        import os
        file_extension = file.filename.split('.')[-1]
        filename = f"{uuid.uuid4()}.{file_extension}"
        
        # Create upload directory if it doesn't exist
        upload_dir = "app/static/images/uploads/teachers"
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save file
        file_path = os.path.join(upload_dir, filename)
        with open(file_path, "wb") as f:
            content = file.file.read()
            f.write(content)
        
        # Update teacher record
        picture_url = f"/static/images/uploads/teachers/{filename}"
        db.query(Teacher).filter(Teacher.id == teacher_id).update({
            "profile_picture": picture_url
        })
        db.commit()
        
        return {
            "success": True,
            "picture_url": picture_url,
            "message": "Profile picture uploaded successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        return {"success": False, "detail": str(e)}

# ============================================
# UPDATE TEACHER (Full Update)
# ============================================

@router.put("/teachers/{teacher_id}")
def update_teacher(
    teacher_id: int,
    request: TeacherUpdateRequest,
    current_admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update teacher profile (Admin only)"""
    try:
        teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
        if not teacher:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Teacher not found"
            )
        
        # Update teacher fields
        update_data = request.dict(exclude_unset=True)
        
        # Handle subjects_assigned and classes_assigned
        if "subjects_assigned" in update_data:
            update_data["subjects_assigned"] = update_data["subjects_assigned"] or []
        if "classes_assigned" in update_data:
            update_data["classes_assigned"] = update_data["classes_assigned"] or []
        
        # Handle profile_picture removal
        if "remove_picture" in update_data and update_data["remove_picture"]:
            update_data["profile_picture"] = None
            del update_data["remove_picture"]
        
        # Update teacher
        for key, value in update_data.items():
            if hasattr(teacher, key):
                setattr(teacher, key, value)
        
        db.commit()
        db.refresh(teacher)
        
        # If is_active or is_suspended is being updated, update user too
        user = db.query(User).filter(User.id == teacher.user_id).first()
        if user:
            if "is_active" in update_data:
                user.is_active = update_data["is_active"]
            if "is_suspended" in update_data:
                user.is_suspended = update_data["is_suspended"]
            db.commit()
        
        return {
            "success": True,
            "message": "Teacher updated successfully",
            "teacher_id": teacher.id
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"❌ Error updating teacher: {e}")
        return {"success": False, "detail": str(e)}