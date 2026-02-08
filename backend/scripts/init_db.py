#!/usr/bin/env python3
"""Initialize database with tables and default user."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import engine, SessionLocal, Base
from app.models import User, UserPreference, UserSkill
from app.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_db():
    """Initialize database with tables."""
    logger.info("Creating database tables...")

    # Create all tables
    Base.metadata.create_all(bind=engine)

    logger.info("Database tables created successfully")


def create_default_user():
    """Create default user with profile."""
    db = SessionLocal()

    try:
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == settings.USER_EMAIL).first()
        if existing_user:
            logger.info(f"User {settings.USER_EMAIL} already exists")
            return existing_user.id

        # Create user
        user = User(
            email=settings.USER_EMAIL,
            full_name="Shruthi",
            phone=settings.USER_PHONE,
            location=settings.USER_LOCATION,
            linkedin_url=settings.USER_LINKEDIN_URL,
            github_url=settings.USER_GITHUB_URL,
        )
        db.add(user)
        db.flush()

        logger.info(f"Created user: {user.email} (ID: {user.id})")

        # Create preferences
        job_titles = [title.strip() for title in settings.PREFERRED_JOB_TITLES.split(",")]
        locations = [loc.strip() for loc in settings.PREFERRED_LOCATIONS.split(",")]

        preferences = UserPreference(
            user_id=user.id,
            job_titles=job_titles,
            locations=locations,
            remote_preference=settings.REMOTE_PREFERENCE,
            min_salary=settings.MIN_SALARY,
            max_salary=settings.MAX_SALARY,
            requires_sponsorship=settings.REQUIRES_SPONSORSHIP,
            can_start_date="June 2026",
        )
        db.add(preferences)

        logger.info("Created user preferences")

        db.commit()

        logger.info(f"Default user created successfully (ID: {user.id})")
        return user.id

    except Exception as e:
        logger.error(f"Error creating default user: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    create_default_user()
    logger.info("Database initialization completed")
