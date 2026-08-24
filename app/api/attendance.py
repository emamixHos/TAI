from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from datetime import datetime, date, timezone, timedelta
from app.utils.database import get_db
from app.models.attendance import Attendance
from app.models.teacher import Teacher
from app.schemas.attendance_schema import (
    ClockInRequest, ClockOutRequest, BreakRequest,
    AttendanceResponse, AttendanceSummaryResponse
)
from app.core.auth_dependency import get_current_user

router = APIRouter()

@router.post("/clock-in")
def clock_in(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Teacher clocks in for the day (No request body needed)"""
    
    # Get teacher profile
    teacher = db.execute(
        select(Teacher).where(Teacher.user_id == current_user.id)
    ).scalar_one_or_none()
    
    if not teacher:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Teacher profile not found"
        )
    
    # Check if already clocked in today
    today = date.today()
    existing = db.execute(
        select(Attendance).where(
            Attendance.teacher_id == teacher.id,
            func.date(Attendance.date) == today.isoformat()
        )
    ).scalar_one_or_none()
    
    if existing and existing.clock_in:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already clocked in today"
        )
    
    # Create new attendance record
    now = datetime.now()
    attendance = Attendance(
        teacher_id=teacher.id,
        date=now,
        clock_in=now,
        status="present"
    )
    
    db.add(attendance)
    db.commit()
    db.refresh(attendance)
    
    return {
        "success": True,
        "message": "Clocked in successfully",
        "attendance_id": attendance.id,
        "clock_in_time": attendance.clock_in.strftime("%Y-%m-%d %H:%M:%S"),
        "date": attendance.date.strftime("%Y-%m-%d"),
        "status": attendance.status
    }


@router.post("/clock-out")
def clock_out(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Teacher clocks out for the day"""
    
    # Get teacher profile
    teacher = db.execute(
        select(Teacher).where(Teacher.user_id == current_user.id)
    ).scalar_one_or_none()
    
    if not teacher:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Teacher profile not found"
        )
    
    # Find today's attendance record
    today = date.today()
    attendance = db.execute(
        select(Attendance).where(
            Attendance.teacher_id == teacher.id,
            func.date(Attendance.date) == today.isoformat()
        )
    ).scalar_one_or_none()
    
    if not attendance:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No clock-in record found for today"
        )
    
    if attendance.clock_out:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already clocked out today"
        )
    
    # Calculate total hours
    now = datetime.now()
    attendance.clock_out = now
    
    total_seconds = (now - attendance.clock_in).total_seconds()
    
    # Subtract break time if any
    if attendance.break_start and attendance.break_end:
        break_seconds = (attendance.break_end - attendance.break_start).total_seconds()
        total_seconds -= break_seconds
    
    total_hours = round(total_seconds / 3600, 2)
    attendance.total_hours = f"{total_hours} hours"
    
    db.commit()
    db.refresh(attendance)
    
    return {
        "success": True,
        "message": "Clocked out successfully",
        "attendance_id": attendance.id,
        "clock_in_time": attendance.clock_in.strftime("%H:%M:%S"),
        "clock_out_time": attendance.clock_out.strftime("%H:%M:%S"),
        "total_hours": attendance.total_hours
    }


@router.post("/break")
def manage_break(
    request: BreakRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Start or end break"""
    
    # Get teacher profile
    teacher = db.execute(
        select(Teacher).where(Teacher.user_id == current_user.id)
    ).scalar_one_or_none()
    
    if not teacher:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Teacher profile not found"
        )
    
    # Find today's attendance record
    today = date.today()
    attendance = db.execute(
        select(Attendance).where(
            Attendance.teacher_id == teacher.id,
            func.date(Attendance.date) == today.isoformat()
        )
    ).scalar_one_or_none()
    
    if not attendance:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No clock-in record found for today"
        )
    
    now = datetime.now()
    
    if request.action == "start":
        if attendance.break_start and not attendance.break_end:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Break already in progress"
            )
        attendance.break_start = now
        message = "Break started"
    elif request.action == "end":
        if not attendance.break_start:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No break started"
            )
        attendance.break_end = now
        message = "Break ended"
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid action. Use 'start' or 'end'"
        )
    
    db.commit()
    
    return {"success": True, "message": message}


@router.get("/today")
def get_today_attendance(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get today's attendance record"""
    
    # Get teacher profile
    teacher = db.execute(
        select(Teacher).where(Teacher.user_id == current_user.id)
    ).scalar_one_or_none()
    
    if not teacher:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Teacher profile not found"
        )
    
    today = date.today()
    attendance = db.execute(
        select(Attendance).where(
            Attendance.teacher_id == teacher.id,
            func.date(Attendance.date) == today.isoformat()
        )
    ).scalar_one_or_none()
    
    if not attendance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No attendance record for today"
        )
    
    return {
        "success": True,
        "attendance_id": attendance.id,
        "clock_in": attendance.clock_in,
        "clock_out": attendance.clock_out,
        "break_start": attendance.break_start,
        "break_end": attendance.break_end,
        "total_hours": attendance.total_hours,
        "status": attendance.status,
        "date": attendance.date
    }


@router.get("/history")
def get_attendance_history(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 30,
    offset: int = 0
):
    """Get attendance history for the current teacher"""
    
    # Get teacher profile
    teacher = db.execute(
        select(Teacher).where(Teacher.user_id == current_user.id)
    ).scalar_one_or_none()
    
    if not teacher:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Teacher profile not found"
        )
    
    history = db.execute(
        select(Attendance)
        .where(Attendance.teacher_id == teacher.id)
        .order_by(Attendance.date.desc())
        .offset(offset)
        .limit(limit)
    ).scalars().all()
    
    return {
        "success": True,
        "history": [
            {
                "date": h.date.strftime("%Y-%m-%d"),
                "clock_in": h.clock_in.strftime("%H:%M:%S") if h.clock_in else None,
                "clock_out": h.clock_out.strftime("%H:%M:%S") if h.clock_out else None,
                "break_start": h.break_start.strftime("%H:%M:%S") if h.break_start else None,
                "break_end": h.break_end.strftime("%H:%M:%S") if h.break_end else None,
                "total_hours": h.total_hours,
                "status": h.status
            }
            for h in history
        ]
    }


@router.get("/summary")
def get_attendance_summary(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db),
    month: int = None,
    year: int = None
):
    """Get attendance summary for the current month"""
    
    # Get teacher profile
    teacher = db.execute(
        select(Teacher).where(Teacher.user_id == current_user.id)
    ).scalar_one_or_none()
    
    if not teacher:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Teacher profile not found"
        )
    
    # Set current month if not provided
    if not month or not year:
        today = date.today()
        month = month or today.month
        year = year or today.year
    
    # Get attendance for the month - SQLite compatible
    start_date = date(year, month, 1)
    if month == 12:
        end_date = date(year + 1, 1, 1)
    else:
        end_date = date(year, month + 1, 1)
    
    records = db.execute(
        select(Attendance).where(
            Attendance.teacher_id == teacher.id,
            Attendance.date >= start_date,
            Attendance.date < end_date
        )
    ).scalars().all()
    
    # Calculate summary
    total_days = len(records)
    present_days = len([r for r in records if r.status == "present"])
    late_days = len([r for r in records if r.status == "late"])
    absent_days = len([r for r in records if r.status == "absent"])
    
    total_hours = 0
    for r in records:
        if r.total_hours:
            try:
                hours = float(r.total_hours.split()[0])
                total_hours += hours
            except (ValueError, IndexError):
                pass
    
    return {
        "success": True,
        "summary": {
            "month": f"{year}-{month:02d}",
            "total_days": total_days,
            "present_days": present_days,
            "late_days": late_days,
            "absent_days": absent_days,
            "total_hours": round(total_hours, 2),
            "attendance_rate": round((present_days / max(total_days, 1)) * 100, 2)
        }
    }