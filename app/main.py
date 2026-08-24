from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pathlib import Path

# Import API routers
from app.api import auth
from app.api import teachers
from app.api import lessons
from app.api import questions
from app.api import attendance
from app.api import messages
from app.api import admin

# Import database
from app.utils.database import engine, Base

# Create FastAPI app
app = FastAPI(
    title="TAI - Teaching Assistant Interface",
    description="AI-Powered ERP for Edo State Teachers",
    version="1.0.0"
)

# ============================================
# CREATE DATABASE TABLES ON STARTUP
# ============================================

@app.on_event("startup")
def create_tables():
    """Create database tables if they don't exist"""
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created/verified successfully!")
    except Exception as e:
        print(f"❌ Error creating tables: {e}")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files and templates
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# ============================================
# API ROUTERS
# ============================================

app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(teachers.router, prefix="/api/teachers", tags=["Teachers"])
app.include_router(lessons.router, prefix="/api/lessons", tags=["Lessons"])
app.include_router(questions.router, prefix="/api/questions", tags=["Questions"])
app.include_router(attendance.router, prefix="/api/attendance", tags=["Attendance"])
app.include_router(messages.router, prefix="/api/messages", tags=["Messages"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])

# ============================================
# PUBLIC HTML PAGE ROUTES (Direct HTML)
# ============================================

# Landing Page
@app.get("/", response_class=HTMLResponse)
async def landing_page():
    with open("app/templates/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# Login Page
@app.get("/login", response_class=HTMLResponse)
async def login_page():
    with open("app/templates/login.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# ============================================
# TEACHER HTML PAGE ROUTES (Direct HTML)
# ============================================

# Teacher Dashboard
@app.get("/teacher/dashboard", response_class=HTMLResponse)
async def teacher_dashboard():
    with open("app/templates/teacher/dashboard.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# Teacher Lessons
@app.get("/teacher/lessons", response_class=HTMLResponse)
async def teacher_lessons():
    with open("app/templates/teacher/lessons.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# Teacher Generate Lesson
@app.get("/teacher/generate-lesson", response_class=HTMLResponse)
async def teacher_generate_lesson():
    with open("app/templates/teacher/generate_lesson.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# Teacher Questions
@app.get("/teacher/questions", response_class=HTMLResponse)
async def teacher_questions():
    with open("app/templates/teacher/questions.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# Teacher Attendance
@app.get("/teacher/attendance", response_class=HTMLResponse)
async def teacher_attendance():
    with open("app/templates/teacher/attendance.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# Teacher Messages
@app.get("/teacher/messages", response_class=HTMLResponse)
async def teacher_messages():
    with open("app/templates/teacher/messages.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# Teacher Profile
@app.get("/teacher/profile", response_class=HTMLResponse)
async def teacher_profile():
    with open("app/templates/teacher/profile.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# ============================================
# ADMIN HTML PAGE ROUTES (Direct HTML - NO TemplateResponse)
# ============================================

# Admin Dashboard
@app.get("/admin/dashboard", response_class=HTMLResponse)
async def admin_dashboard():
    with open("app/templates/admin/dashboard.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# Admin Teachers List
@app.get("/admin/teachers", response_class=HTMLResponse)
async def admin_teachers():
    with open("app/templates/admin/teachers.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# Admin Register Teacher
@app.get("/admin/register-teacher", response_class=HTMLResponse)
async def admin_register_teacher():
    with open("app/templates/admin/register_teacher.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# Admin Schools Management
@app.get("/admin/schools", response_class=HTMLResponse)
async def admin_schools():
    with open("app/templates/admin/schools.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# Admin Teacher Profile
@app.get("/admin/teacher-profile/{teacher_id}", response_class=HTMLResponse)
async def admin_teacher_profile(teacher_id: int):
    with open("app/templates/admin/teacher_profile.html", "r", encoding="utf-8") as f:
        content = f.read()
        content = content.replace("{{ teacher_id }}", str(teacher_id))
        return HTMLResponse(content=content)

# Admin Lessons (Placeholder)
@app.get("/admin/lessons", response_class=HTMLResponse)
async def admin_lessons():
    with open("app/templates/admin/lessons.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# Admin Messages (Placeholder)
@app.get("/admin/messages", response_class=HTMLResponse)
async def admin_messages():
    with open("app/templates/admin/messages.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())
    
# Admin Edit Teacher (new on Wednesday 3rd June)
@app.get("/admin/edit-teacher/{teacher_id}", response_class=HTMLResponse)
async def admin_edit_teacher(teacher_id: int):
    with open("app/templates/admin/edit_teacher.html", "r", encoding="utf-8") as f:
        content = f.read()
        content = content.replace("{{ teacher_id }}", str(teacher_id))
        return HTMLResponse(content=content)

# ============================================
# REDIRECT FROM OLD DASHBOARD TO TEACHER DASHBOARD
# ============================================

@app.get("/dashboard", response_class=HTMLResponse)
async def old_dashboard():
    with open("app/templates/teacher/dashboard.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# ============================================
# UTILITY ENDPOINTS
# ============================================

# API Root Endpoint (JSON)
@app.get("/api")
async def api_root():
    return {
        "message": "Welcome to TAI - Teaching Assistant Interface",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "database": "connected"}

# ============================================
# TEACHER HTML PAGE ROUTES (TemplateResponse versions)
# ============================================

# Note: These duplicate some routes above but use TemplateResponse
# If you want to use TemplateResponse instead of direct HTML,
# uncomment these and comment out the direct HTML versions above

# @app.get("/teacher/dashboard", response_class=HTMLResponse)
# async def teacher_dashboard(request: Request):
#     return templates.TemplateResponse("teacher/dashboard.html", {"request": request})

# @app.get("/teacher/generate-lesson", response_class=HTMLResponse)
# async def teacher_generate_lesson(request: Request):
#     return templates.TemplateResponse("teacher/generate_lesson.html", {"request": request})

# @app.get("/teacher/lessons", response_class=HTMLResponse)
# async def teacher_lessons(request: Request):
#     return templates.TemplateResponse("teacher/lessons.html", {"request": request})

# @app.get("/teacher/questions", response_class=HTMLResponse)
# async def teacher_questions(request: Request):
#     return templates.TemplateResponse("teacher/questions.html", {"request": request})

# @app.get("/teacher/messages", response_class=HTMLResponse)
# async def teacher_messages(request: Request):
#     return templates.TemplateResponse("teacher/messages.html", {"request": request})

# @app.get("/teacher/profile", response_class=HTMLResponse)
# async def teacher_profile(request: Request):
#     return templates.TemplateResponse("teacher/profile.html", {"request": request})