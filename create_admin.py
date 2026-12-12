
from getpass import getpass

from backend.database import SessionLocal
from backend.models import User
from backend.security import hash_password


def create_admin():
    email = input("Admin email: ").strip().lower()

    password = getpass("Admin password: ")
    confirm_password = getpass("Confirm password: ")

    if password != confirm_password:
        print("Error: Passwords do not match.")
        return

    if len(password) < 8 or len(password) > 128:
        print("Error: Password must be between 8 and 128 characters.")
        return

    db = SessionLocal()

    try:
        existing_user = (
            db.query(User)
            .filter(User.email == email)
            .first()
        )

        if existing_user:
            print("This email is already registered.")
            return

        admin = User(
            email=email,
            password_hash=hash_password(password),
            role="admin",
            is_active=True
        )

        db.add(admin)
        db.commit()

        print(f"Admin account created successfully: {email}")

    except Exception as error:
        db.rollback()
        print(f"Error: {error}")

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()
