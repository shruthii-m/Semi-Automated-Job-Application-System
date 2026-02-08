from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from app.database import get_db
from app.models.user import User, UserSkill, UserPreference
from app.services.resume_parser import parse_resume
from pathlib import Path
import shutil

router = APIRouter()


# Pydantic schemas
class UserSkillResponse(BaseModel):
    skill_name: str
    skill_category: Optional[str]
    proficiency_level: Optional[str]
    years_of_experience: float

    class Config:
        from_attributes = True


class UserPreferenceResponse(BaseModel):
    job_titles: List[str]
    locations: List[str]
    remote_preference: str
    min_salary: Optional[int]
    max_salary: Optional[int]
    requires_sponsorship: bool
    can_start_date: Optional[str]

    class Config:
        from_attributes = True


class UserProfileResponse(BaseModel):
    id: int
    email: str
    full_name: str
    phone: Optional[str]
    location: Optional[str]
    linkedin_url: Optional[str]
    github_url: Optional[str]
    skills: List[UserSkillResponse]
    preferences: Optional[UserPreferenceResponse]

    class Config:
        from_attributes = True


class UpdatePreferenceRequest(BaseModel):
    job_titles: Optional[List[str]]
    locations: Optional[List[str]]
    remote_preference: Optional[str]
    min_salary: Optional[int]
    max_salary: Optional[int]
    requires_sponsorship: Optional[bool]
    can_start_date: Optional[str]


@router.get("/", response_model=UserProfileResponse)
def get_profile(
    user_id: int = 1,
    db: Session = Depends(get_db),
):
    """Get user profile."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.put("/preferences")
def update_preferences(
    request: UpdatePreferenceRequest,
    user_id: int = 1,
    db: Session = Depends(get_db),
):
    """Update user preferences."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Get or create preferences
    preferences = user.preferences
    if not preferences:
        preferences = UserPreference(user_id=user_id)
        db.add(preferences)

    # Update fields
    if request.job_titles is not None:
        preferences.job_titles = request.job_titles
    if request.locations is not None:
        preferences.locations = request.locations
    if request.remote_preference is not None:
        preferences.remote_preference = request.remote_preference
    if request.min_salary is not None:
        preferences.min_salary = request.min_salary
    if request.max_salary is not None:
        preferences.max_salary = request.max_salary
    if request.requires_sponsorship is not None:
        preferences.requires_sponsorship = request.requires_sponsorship
    if request.can_start_date is not None:
        preferences.can_start_date = request.can_start_date

    db.commit()

    return {"message": "Preferences updated successfully"}


@router.post("/resume")
async def upload_resume(
    file: UploadFile = File(...),
    user_id: int = 1,
    db: Session = Depends(get_db),
):
    """Upload and parse resume."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Save uploaded file
    resume_dir = Path("uploads/resumes")
    resume_dir.mkdir(parents=True, exist_ok=True)
    resume_path = resume_dir / f"user_{user_id}_{file.filename}"

    with resume_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Parse resume
    try:
        parsed_data = parse_resume(str(resume_path))

        # Update user
        user.resume_path = str(resume_path)
        user.resume_text = parsed_data["text"]

        # Delete old skills
        db.query(UserSkill).filter(UserSkill.user_id == user_id).delete()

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

        return {
            "message": "Resume uploaded and parsed successfully",
            "skills_extracted": len(parsed_data["skills"]),
            "experience_years": parsed_data["experience_years"],
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing resume: {str(e)}")
