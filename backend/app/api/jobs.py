from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from app.database import get_db
from app.models.job import Job
from app.models.matching import JobMatch
from datetime import datetime

router = APIRouter()


# Pydantic schemas
class JobSkillResponse(BaseModel):
    skill_name: str
    is_required: bool

    class Config:
        from_attributes = True


class JobResponse(BaseModel):
    id: int
    external_job_id: str
    platform: str
    company_name: str
    job_title: str
    job_url: str
    location: Optional[str]
    remote_type: Optional[str]
    salary_min: Optional[int]
    salary_max: Optional[int]
    job_description: str
    experience_level: Optional[str]
    application_method: Optional[str]
    posted_date: Optional[datetime]

    class Config:
        from_attributes = True


class JobMatchResponse(BaseModel):
    id: int
    job_id: int
    match_score: float
    skill_match_score: Optional[float]
    experience_match_score: Optional[float]
    location_match_score: Optional[float]
    salary_match_score: Optional[float]
    title_match_score: Optional[float]
    matching_skills: List[str]
    missing_skills: List[str]
    match_reason: str
    status: str
    job: JobResponse

    class Config:
        from_attributes = True


@router.get("/matched", response_model=List[JobMatchResponse])
def get_matched_jobs(
    user_id: int = Query(default=1),
    min_score: float = Query(default=60.0, ge=0, le=100),
    status: Optional[str] = Query(default=None),
    platform: Optional[str] = Query(default=None),
    limit: int = Query(default=50, le=100),
    offset: int = Query(default=0),
    db: Session = Depends(get_db),
):
    """
    Get matched jobs for user, sorted by match score.

    Args:
        user_id: User ID
        min_score: Minimum match score (0-100)
        status: Filter by status (pending, reviewed, approved, rejected)
        platform: Filter by platform (linkedin, indeed, greenhouse, lever)
        limit: Number of results
        offset: Pagination offset
    """
    query = (
        db.query(JobMatch)
        .join(Job, JobMatch.job_id == Job.id)
        .filter(JobMatch.user_id == user_id)
        .filter(JobMatch.match_score >= min_score)
    )

    if status:
        query = query.filter(JobMatch.status == status)

    if platform:
        query = query.filter(Job.platform == platform)

    matches = (
        query.order_by(JobMatch.match_score.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return matches


@router.get("/{job_id}", response_model=JobResponse)
def get_job_details(
    job_id: int,
    db: Session = Depends(get_db),
):
    """Get detailed information about a specific job."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.post("/{job_id}/approve")
def approve_job(
    job_id: int,
    user_id: int = Query(default=1),
    db: Session = Depends(get_db),
):
    """Approve a job for application."""
    match = (
        db.query(JobMatch)
        .filter(JobMatch.user_id == user_id, JobMatch.job_id == job_id)
        .first()
    )

    if not match:
        raise HTTPException(status_code=404, detail="Job match not found")

    match.status = "approved"
    db.commit()

    return {"message": "Job approved", "job_id": job_id}


@router.post("/{job_id}/reject")
def reject_job(
    job_id: int,
    user_id: int = Query(default=1),
    db: Session = Depends(get_db),
):
    """Reject a job."""
    match = (
        db.query(JobMatch)
        .filter(JobMatch.user_id == user_id, JobMatch.job_id == job_id)
        .first()
    )

    if not match:
        raise HTTPException(status_code=404, detail="Job match not found")

    match.status = "rejected"
    db.commit()

    return {"message": "Job rejected", "job_id": job_id}


@router.post("/{job_id}/apply")
def apply_to_job(
    job_id: int,
    user_id: int = Query(default=1),
    db: Session = Depends(get_db),
):
    """Apply to a job (triggers automation)."""
    # TODO: Implement application automation
    # For now, just mark as approved
    match = (
        db.query(JobMatch)
        .filter(JobMatch.user_id == user_id, JobMatch.job_id == job_id)
        .first()
    )

    if not match:
        raise HTTPException(status_code=404, detail="Job match not found")

    if match.status != "approved":
        raise HTTPException(status_code=400, detail="Job must be approved before applying")

    # TODO: Trigger application automation task

    return {
        "message": "Application process started",
        "job_id": job_id,
        "status": "pending",
    }
