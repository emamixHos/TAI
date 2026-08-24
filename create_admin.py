from app.utils.database import SessionLocal
from app.models.user import User, UserRole
from app.core.auth_service import get_password_hash

def create_admin_user():
    """Create an admin user for testing"""
    db = SessionLocal()
    
    try:
        # Check if admin already exists
        existing = db.query(User).filter(User.email == "admin@tai.com").first()
        if existing:
            print("✅ Admin user already exists!")
            print(f"   Email: {existing.email}")
            print(f"   Role: {existing.role}")
            return
        
        # Create admin user - Use the Enum value "ADMIN" (uppercase)
        admin = User(
            email="admin@tai.com",
            username="admin",
            password_hash=get_password_hash("admin123"),
            role=UserRole.ADMIN,  # This is "ADMIN" (uppercase)
            is_active=True
        )
        db.add(admin)
        db.commit()
        print("✅ Admin user created successfully!")
        print("   Email: admin@tai.com")
        print("   Password: admin123")
        print(f"   Role: {admin.role}")
        
    except Exception as e:
        print(f"❌ Error creating admin: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_admin_user()