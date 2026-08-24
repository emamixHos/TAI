from app.utils.database import engine, Base
from app.models.user import User
from app.models.teacher import Teacher
from app.models.school import School
from app.models.attendance import Attendance
from app.models.lesson import Lesson
from app.models.question import Question
from app.models.message import Message

def init_database():
    """Create all database tables"""
    print("📊 Creating database tables...")
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ All tables created successfully!")
        
        # List all tables
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        print(f"📋 Tables created: {', '.join(tables)}")
        
    except Exception as e:
        print(f"❌ Error creating tables: {e}")

if __name__ == "__main__":
    init_database()
