from app.utils.database import SessionLocal
from app.models.teacher import Teacher
from app.models.user import User

db = SessionLocal()

teachers = db.query(Teacher).all()
print("Teachers in database:")
for t in teachers:
    user = db.query(User).filter(User.id == t.user_id).first()
    email = user.email if user else "No user found"
    print(f"  ID: {t.id}, Name: {t.first_name} {t.surname}, Email: {email}")

db.close()
