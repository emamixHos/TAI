from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select, delete
from datetime import datetime
from app.utils.database import get_db
from app.models.lesson import Lesson
from app.models.teacher import Teacher
from app.models.user import User
from app.schemas.lesson_schema import (
    LessonGenerateRequest, LessonSaveRequest, 
    LessonResponse, LessonGenerateResponse
)
from app.core.auth_dependency import get_current_user
from app.core.ai_service import generate_lesson_note
import json
import re

router = APIRouter()

@router.post("/generate", response_model=LessonGenerateResponse)
async def generate_lesson(
    request: LessonGenerateRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate a comprehensive lesson note using AI"""
    try:
        # Get teacher profile
        teacher = db.execute(
            select(Teacher).where(Teacher.user_id == current_user.id)
        ).scalar_one_or_none()
        
        if not teacher:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Teacher profile not found. Please contact admin."
            )
        
        # Generate comprehensive lesson note
        lesson_content = await generate_lesson_note(
            class_level=request.class_level,
            subject=request.subject,
            term=request.term,
            topic=request.topic,
            additional_notes=request.additional_notes
        )
        
        # Auto-save to database
        new_lesson = Lesson(
            teacher_id=teacher.id,
            class_level=request.class_level,
            subject=request.subject,
            term=request.term,
            topic=request.topic,
            lesson_note=lesson_content,
            duration="40 minutes",
            objectives=[],
            materials=[],
            evaluation="",
            assignment=""
        )
        
        db.add(new_lesson)
        db.commit()
        db.refresh(new_lesson)
        
        return LessonGenerateResponse(
            success=True,
            content=lesson_content,
            topic=request.topic,
            message="Comprehensive lesson note generated and saved successfully!",
            lesson_id=new_lesson.id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"❌ Generation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate lesson: {str(e)}"
        )

@router.post("/save")
async def save_lesson(
    request: LessonSaveRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Save a generated lesson note to database"""
    try:
        teacher = db.execute(
            select(Teacher).where(Teacher.user_id == current_user.id)
        ).scalar_one_or_none()
        
        if not teacher:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Teacher profile not found"
            )
        
        new_lesson = Lesson(
            teacher_id=teacher.id,
            class_level=request.class_level,
            subject=request.subject,
            term=request.term,
            topic=request.topic,
            lesson_note=request.lesson_note,
            duration=request.duration,
            objectives=request.objectives,
            materials=request.materials,
            evaluation=request.evaluation,
            assignment=request.assignment
        )
        
        db.add(new_lesson)
        db.commit()
        db.refresh(new_lesson)
        
        return {
            "success": True,
            "message": "Lesson saved successfully",
            "lesson_id": new_lesson.id
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save lesson: {str(e)}"
        )

@router.get("/", response_model=list[LessonResponse])
async def get_my_lessons(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 50
):
    """Get all lessons for the current teacher"""
    try:
        teacher = db.execute(
            select(Teacher).where(Teacher.user_id == current_user.id)
        ).scalar_one_or_none()
        
        if not teacher:
            return []
        
        lessons = db.execute(
            select(Lesson)
            .where(Lesson.teacher_id == teacher.id)
            .offset(skip)
            .limit(limit)
            .order_by(Lesson.created_at.desc())
        ).scalars().all()
        
        return lessons
        
    except Exception as e:
        print(f"❌ Error fetching lessons: {e}")
        return []

@router.get("/{lesson_id}", response_model=LessonResponse)
async def get_lesson(
    lesson_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific lesson by ID"""
    try:
        teacher = db.execute(
            select(Teacher).where(Teacher.user_id == current_user.id)
        ).scalar_one_or_none()
        
        if not teacher:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lesson not found"
            )
        
        lesson = db.execute(
            select(Lesson).where(
                Lesson.id == lesson_id,
                Lesson.teacher_id == teacher.id
            )
        ).scalar_one_or_none()
        
        if not lesson:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lesson not found"
            )
        
        return lesson
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching lesson: {str(e)}"
        )

@router.delete("/{lesson_id}")
async def delete_lesson(
    lesson_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a lesson"""
    try:
        teacher = db.execute(
            select(Teacher).where(Teacher.user_id == current_user.id)
        ).scalar_one_or_none()
        
        if not teacher:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lesson not found"
            )
        
        role_value = current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role)
        is_admin = role_value.upper() == "ADMIN"
        
        if is_admin:
            result = db.execute(
                delete(Lesson).where(Lesson.id == lesson_id)
            )
        else:
            result = db.execute(
                delete(Lesson).where(
                    Lesson.id == lesson_id,
                    Lesson.teacher_id == teacher.id
                )
            )
        
        db.commit()
        
        if result.rowcount == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lesson not found or you don't have permission"
            )
        
        return {
            "success": True,
            "message": "Lesson deleted successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting lesson: {str(e)}"
        )