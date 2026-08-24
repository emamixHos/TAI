from app.utils.database import engine
from sqlalchemy import text, inspect

def add_teacher_id_column():
    """Add teacher_id column to questions table if it doesn't exist"""
    inspector = inspect(engine)
    
    # Check if table exists
    if 'questions' not in inspector.get_table_names():
        print("❌ Questions table doesn't exist yet. Run the app first to create it.")
        return
    
    columns = [c['name'] for c in inspector.get_columns('questions')]
    
    if 'teacher_id' not in columns:
        with engine.connect() as conn:
            # SQLite doesn't support ALTER TABLE ADD COLUMN with FOREIGN KEY directly
            # We'll add it without the foreign key constraint for SQLite
            conn.execute(text('ALTER TABLE questions ADD COLUMN teacher_id INTEGER'))
            conn.commit()
            print("✅ Added teacher_id column to questions table")
    else:
        print("✅ teacher_id column already exists")

if __name__ == "__main__":
    add_teacher_id_column()
