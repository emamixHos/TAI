from app.utils.database import SessionLocal
from app.models.user import User
from app.core.auth_service import get_password_hash

db = SessionLocal()

# Find the teacher user
user = db.query(User).filter(User.email == "hr_admin@easestrategicfinanceltd.org").first()

if user:
    user.password_hash = get_password_hash("password123")
    db.commit()
    print(f"✅ Password reset for: {user.email}")
    print(f"   New password: password123")
    print(f"   User ID: {user.id}")
    print(f"   Role: {user.role}")
else:
    print("❌ User not found")
    print("\nAvailable users:")
    for u in db.query(User).all():
        print(f"  {u.id}: {u.email} - {u.role}")

db.close()
