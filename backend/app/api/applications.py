from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from pydantic import BaseModel
from app.database import get_db
from app.models.application import Application
from datetime import datetime

router = APIRouter()


# Pydantic schemas
class ApplicationResponse(BaseModel):
    id: int
    job_id: int
    company_name: str
    job_title: str
    application_method: str
    application_status: str
    applied_at: datetime
    notes: Optional[str]

    class Config:
        from_attributes = True


class ApplicationStatsResponse(BaseModel):
    total_applications: int
    applications_by_status: dict
    applications_by_platform: dict
    recent_applications_count: int


@router.get("/", response_model=List[ApplicationResponse])
def get_applications(
    user_id: int = Query(default=1),
    status: Optional[str] = Query(default=None),
    limit: int = Query(default=50, le=100),
    offset: int = Query(default=0),
    db: Session = Depends(get_db),
):
    """Get user's applications."""
    query = db.query(Application).filter(Application.user_id == user_id)

    if status:
        query = query.filter(Application.application_status == status)

    applications = (
        query.order_by(Application.applied_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return applications


@router.get("/stats", response_model=ApplicationStatsResponse)
def get_application_stats(
    user_id: int = Query(default=1),
    db: Session = Depends(get_db),
):
    """Get application statistics."""
    # Total applications
    total = db.query(Application).filter(Application.user_id == user_id).count()

    # By status
    by_status = dict(
        db.query(
            Application.application_status,
            func.count(Application.id)
        )
        .filter(Application.user_id == user_id)
        .group_by(Application.application_status)
        .all()
    )

    # By platform
    by_platform = dict(
        db.query(
            Application.application_method,
            func.count(Application.id)
        )
        .filter(Application.user_id == user_id)
        .group_by(Application.application_method)
        .all()
    )

    # Recent applications (last 7 days)
    from datetime import timedelta
    recent_date = datetime.utcnow() - timedelta(days=7)
    recent = (
        db.query(Application)
        .filter(Application.user_id == user_id)
        .filter(Application.applied_at >= recent_date)
        .count()
    )

    return {
        "total_applications": total,
        "applications_by_status": by_status,
        "applications_by_platform": by_platform,
        "recent_applications_count": recent,
    }
