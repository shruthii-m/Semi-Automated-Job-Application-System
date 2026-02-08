#!/usr/bin/env python3
"""Parse resume and update user skills."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import SessionLocal
from app.models import User, UserSkill
from app.services.resume_parser import parse_resume
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def parse_and_update_resume(resume_path: str, user_id: int = 1):
    """Parse resume and update user skills."""
    db = SessionLocal()

    try:
        # Check if user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            logger.error(f"User {user_id} not found")
            return

        logger.info(f"Parsing resume: {resume_path}")

        # Parse resume
        parsed_data = parse_resume(resume_path)

        logger.info(f"Extracted {len(parsed_data['skills'])} skills")
        logger.info(f"Experience years: {parsed_data['experience_years']}")

        # Update user
        user.resume_path = resume_path
        user.resume_text = parsed_data["text"][:10000]  # Limit to 10k chars

        # Delete old skills
        db.query(UserSkill).filter(UserSkill.user_id == user_id).delete()
        logger.info("Deleted old skills")

        # Add new skills
        for skill_data in parsed_data["skills"]:
            skill = UserSkill(
                user_id=user_id,
                skill_name=skill_data["skill_name"],
                skill_category=skill_data.get("skill_category"),
                proficiency_level=skill_data.get("proficiency_level", "Intermediate"),
                years_of_experience=parsed_data["experience_years"],
            )
            db.add(skill)

        db.commit()

        logger.info("Skills updated successfully")

        # Display extracted skills
        logger.info("\n=== Extracted Skills ===")
        for skill in parsed_data["skills"][:20]:  # Show first 20
            logger.info(f"  - {skill['skill_name']} ({skill['skill_category']})")

    except Exception as e:
        logger.error(f"Error parsing resume: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python parse_resume.py <resume_path>")
        sys.exit(1)

    resume_path = sys.argv[1]

    # Check if file exists
    if not Path(resume_path).exists():
        print(f"Error: Resume file not found: {resume_path}")
        sys.exit(1)

    parse_and_update_resume(resume_path)
