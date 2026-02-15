#!/usr/bin/env python3
"""
Initialize database with admin user
"""

from app.db.database import SessionLocal, engine, Base
from app.db.models import User, UserRole
from app.core.security import get_password_hash

# Create all tables
Base.metadata.create_all(bind=engine)

db = SessionLocal()

# Create default admin user if it doesn't exist
admin_user = db.query(User).filter(User.username == "admin").first()

if not admin_user:
    admin_user = User(
        email="admin@dagbani.ai",
        username="admin",
        full_name="System Administrator",
        hashed_password=get_password_hash("admin123"),  # Change this!
        role=UserRole.ADMIN,
        is_active=True
    )
    db.add(admin_user)
    db.commit()
    print("✅ Admin user created:")
    print("   Username: admin")
    print("   Password: admin123")
    print("   ⚠️  Please change the password after first login!")
else:
    print("ℹ️  Admin user already exists")

db.close()


