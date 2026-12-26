"""CLI utility to create an administrator account and optionally ingest starter documents."""

import argparse
from pathlib import Path
import sys

from sqlalchemy import select

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.base import Base
from app.db.models import User
from app.db.session import SessionLocal, engine
from app.main import seed_startup_defaults


def create_admin_user(email: str, password: str, full_name: str = "System Administrator") -> None:
    Base.metadata.create_all(bind=engine)
    seed_startup_defaults()
    normalized = email.strip().lower()

    with SessionLocal() as db:
        existing = db.scalar(select(User).where(User.email == normalized))
        if existing:
            existing.role = "admin"
            existing.password_hash = hash_password(password)
            db.add(existing)
            db.commit()
            print(f"Updated existing user '{normalized}' to role=admin.")
            return

        db.add(
            User(
                email=normalized,
                full_name=full_name,
                password_hash=hash_password(password),
                role="admin",
                preferred_language="en",
            )
        )
        db.commit()
        print(f"Created admin user '{normalized}'.")


if __name__ == "__main__":
    settings = get_settings()
    parser = argparse.ArgumentParser(description="Seed NyayaMitra AI database")
    parser.add_argument("--email", default=settings.default_admin_email)
    parser.add_argument("--password", default=settings.default_admin_password)
    parser.add_argument("--name", default="System Administrator")
    args = parser.parse_args()

    create_admin_user(email=args.email, password=args.password, full_name=args.name)
