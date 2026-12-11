import app.models  # noqa: F401 — ensures 'institutions' and other tables are registered
import app.auth_models  # noqa: F401 — ensures 'users' and auth tables are registered
from getpass import getpass

from pydantic import EmailStr, TypeAdapter
from sqlalchemy import select

from app.database import SessionLocal
from app.auth_models import User
from app.security import hash_password


def main():
    print("EduSetu Platform Administrator Setup")

    full_name = input("Full name: ").strip()
    email = input("Email: ").strip().lower()

    email = str(
        TypeAdapter(EmailStr).validate_python(email)
    )

    password = getpass("Password: ")
    confirm = getpass("Confirm password: ")

    if not full_name or len(full_name) > 150:
        print("Invalid name.")
        return

    if password != confirm:
        print("Passwords do not match.")
        return

    if not 12 <= len(password) <= 128:
        print("Password must contain 12-128 characters.")
        return

    with SessionLocal() as db:
        existing = db.scalar(
            select(User).where(User.email == email)
        )

        if existing:
            print("Account already exists.")
            return

        admin = User(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            role="platform_admin",
            is_active=True
        )

        db.add(admin)
        db.commit()

        print("Platform administrator created successfully.")


if __name__ == "__main__":
    main()
