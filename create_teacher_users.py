from app.utils.database import SessionLocal
from app.models.user import User, UserRole
from app.models.teacher import Teacher
from app.core.auth_service import get_password_hash

db = SessionLocal()

try:
    # Get all teachers without users
    teachers = db.query(Teacher).all()
    
    created_count = 0
    for teacher in teachers:
        # Check if user already exists
        existing_user = db.query(User).filter(User.id == teacher.user_id).first()
        if existing_user:
            print(f"User already exists for: {teacher.first_name} {teacher.surname}")
            continue
        
        # Create user
        email = f"{teacher.first_name.lower()}.{teacher.surname.lower()}@school.com"
        username = f"{teacher.first_name.lower()}_{teacher.surname.lower()}"
        password = "password123"
        
        user = User(
            id=teacher.user_id,
            email=email,
            username=username,
            password_hash=get_password_hash(password),
            role=UserRole.TEACHER,
            is_active=True
        )
        db.add(user)
        created_count += 1
        print(f"Created user for: {teacher.first_name} {teacher.surname}")
        print(f"   Email: {email}")
        print(f"   Password: {password}")
    
    db.commit()
    print(f"\nTotal users created: {created_count}")
    
except Exception as e:
    print(f"Error: {e}")
    db.rollback()
finally:
    db.close()
