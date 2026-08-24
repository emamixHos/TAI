from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select, delete
from app.utils.database import get_db
from app.models.question import Question
from app.models.teacher import Teacher
from app.models.user import User
from app.schemas.question_schema import (
    QuestionGenerateRequest, QuestionSaveRequest,
    QuestionResponse, QuestionGenerateResponse
)
from app.core.auth_dependency import get_current_user
from app.core.ai_service import generate_questions
import json

router = APIRouter()

@router.post("/generate", response_model=QuestionGenerateResponse)
async def generate_questions_endpoint(
    request: QuestionGenerateRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate questions using AI and auto-save to database"""
    try:
        print(f"Generating questions for user: {current_user.email}")
        
        teacher = db.execute(
            select(Teacher).where(Teacher.user_id == current_user.id)
        ).scalar_one_or_none()
        
        if not teacher:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Teacher profile not found. Please contact admin."
            )
        
        questions_json = await generate_questions(
            class_level=request.class_level,
            subject=request.subject,
            topic=request.topic,
            num_questions=request.num_questions or 10,
            difficulty=request.difficulty or "medium"
        )
        
        saved_count = 0
        error_count = 0
        saved_questions = []
        
        try:
            questions_list = json.loads(questions_json)
            
            if isinstance(questions_list, list):
                for q in questions_list:
                    try:
                        # Get question text
                        question_text = q.get("question_text", q.get("question", ""))
                        if not question_text:
                            error_count += 1
                            continue
                        
                        # Get options
                        options = q.get("options", [])
                        option_a = options[0] if len(options) > 0 else None
                        option_b = options[1] if len(options) > 1 else None
                        option_c = options[2] if len(options) > 2 else None
                        option_d = options[3] if len(options) > 3 else None
                        
                        # Get correct answer - ensure it's not None
                        correct_answer = q.get("correct_answer", q.get("answer", ""))
                        if not correct_answer:
                            # If no correct answer, use the first option or "A"
                            correct_answer = option_a or "A"
                        
                        new_question = Question(
                            teacher_id=teacher.id,
                            class_level=request.class_level,
                            subject=request.subject,
                            topic=request.topic,
                            question_text=question_text,
                            option_a=option_a,
                            option_b=option_b,
                            option_c=option_c,
                            option_d=option_d,
                            correct_answer=correct_answer,
                            explanation=q.get("explanation", ""),
                            difficulty=request.difficulty or "medium",
                            marks=q.get("marks", 1)
                        )
                        db.add(new_question)
                        saved_count += 1
                        saved_questions.append({
                            "id": new_question.id,
                            "question_text": question_text[:50] + "..." if len(question_text) > 50 else question_text
                        })
                    except Exception as e:
                        error_count += 1
                        print(f"Error saving individual question: {e}")
                        continue
                
                db.commit()
            else:
                # If not a list, save as a single question
                new_question = Question(
                    teacher_id=teacher.id,
                    class_level=request.class_level,
                    subject=request.subject,
                    topic=request.topic,
                    question_text=questions_json[:500] if questions_json else "No content generated",
                    difficulty=request.difficulty or "medium",
                    marks=1
                )
                db.add(new_question)
                db.commit()
                saved_count = 1
                
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}")
            # Save the raw response as a single question
            new_question = Question(
                teacher_id=teacher.id,
                class_level=request.class_level,
                subject=request.subject,
                topic=request.topic,
                question_text=questions_json[:500] if questions_json else "No content generated",
                difficulty=request.difficulty or "medium",
                marks=1
            )
            db.add(new_question)
            db.commit()
            saved_count = 1
        
        message = f"Questions generated and {saved_count} saved successfully!"
        if error_count > 0:
            message += f" ({error_count} questions had errors and were skipped)"
        
        return QuestionGenerateResponse(
            success=True,
            content=questions_json,
            topic=request.topic,
            message=message,
            question_id=0
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Generation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate questions: {str(e)}"
        )

@router.post("/save")
async def save_questions(
    request: QuestionSaveRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Save generated questions to database"""
    try:
        teacher = db.execute(
            select(Teacher).where(Teacher.user_id == current_user.id)
        ).scalar_one_or_none()
        
        if not teacher:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Teacher profile not found"
            )
        
        # Ensure correct_answer is not None
        correct_answer = request.correct_answer or "A"
        
        new_question = Question(
            teacher_id=teacher.id,
            class_level=request.class_level,
            subject=request.subject,
            topic=request.topic,
            question_text=request.question_text,
            option_a=request.option_a,
            option_b=request.option_b,
            option_c=request.option_c,
            option_d=request.option_d,
            correct_answer=correct_answer,
            explanation=request.explanation,
            difficulty=request.difficulty or "medium",
            marks=request.marks or 1
        )
        
        db.add(new_question)
        db.commit()
        db.refresh(new_question)
        
        return {
            "success": True,
            "message": "Question saved successfully",
            "question_id": new_question.id
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save question: {str(e)}"
        )

@router.get("/", response_model=list[QuestionResponse])
async def get_my_questions(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 50
):
    """Get all questions for the current teacher"""
    try:
        teacher = db.execute(
            select(Teacher).where(Teacher.user_id == current_user.id)
        ).scalar_one_or_none()
        
        if not teacher:
            return []
        
        questions = db.execute(
            select(Question)
            .where(Question.teacher_id == teacher.id)
            .offset(skip)
            .limit(limit)
            .order_by(Question.created_at.desc())
        ).scalars().all()
        
        return questions
        
    except Exception as e:
        print(f"Error fetching questions: {e}")
        return []

@router.get("/{question_id}", response_model=QuestionResponse)
async def get_question(
    question_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific question by ID"""
    try:
        teacher = db.execute(
            select(Teacher).where(Teacher.user_id == current_user.id)
        ).scalar_one_or_none()
        
        if not teacher:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Question not found"
            )
        
        question = db.execute(
            select(Question).where(
                Question.id == question_id,
                Question.teacher_id == teacher.id
            )
        ).scalar_one_or_none()
        
        if not question:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Question not found"
            )
        
        return question
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching question: {str(e)}"
        )

@router.delete("/{question_id}")
async def delete_question(
    question_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a question"""
    try:
        teacher = db.execute(
            select(Teacher).where(Teacher.user_id == current_user.id)
        ).scalar_one_or_none()
        
        if not teacher:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Question not found"
            )
        
        role_value = current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role)
        is_admin = role_value.upper() == "ADMIN"
        
        if is_admin:
            result = db.execute(
                delete(Question).where(Question.id == question_id)
            )
        else:
            result = db.execute(
                delete(Question).where(
                    Question.id == question_id,
                    Question.teacher_id == teacher.id
                )
            )
        
        db.commit()
        
        if result.rowcount == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Question not found or you don't have permission"
            )
        
        return {
            "success": True,
            "message": "Question deleted successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting question: {str(e)}"
        )