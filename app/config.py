import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Database Configuration - SQLite
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./tai.db")
    
    # JWT Authentication
    SECRET_KEY = os.getenv("SECRET_KEY", "your-super-secret-key-change-this-to-something-very-random")
    ALGORITHM = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 1440))
    
    # Groq API (AI Lesson Generation)
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    
    # Email Configuration
    SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
    SMTP_USER = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    
    # File Upload Configuration
    UPLOAD_DIR = os.getenv("UPLOAD_DIR", "app/static/images/uploads")
    MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", 5 * 1024 * 1024))
    ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".pdf", ".doc", ".docx"}
    
    # Application Settings
    APP_NAME = os.getenv("APP_NAME", "TAI - Teaching Assistant Interface")
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"

config = Config()