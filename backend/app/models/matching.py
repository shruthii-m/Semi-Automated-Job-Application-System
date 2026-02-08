from sqlalchemy import Column, Integer, String, ForeignKey, Float, DateTime, Text, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class JobMatch(Base):
    __tablename__ = "job_matches"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)

    # Overall match score (0-100)
    match_score = Column(Float, nullable=False, index=True)

    # Component scores
    skill_match_score = Column(Float)
    experience_match_score = Column(Float)
    location_match_score = Column(Float)
    salary_match_score = Column(Float)
    title_match_score = Column(Float)

    # Match details
    matching_skills = Column(ARRAY(String))  # Skills that match
    missing_skills = Column(ARRAY(String))   # Required skills user doesn't have
    match_reason = Column(Text)  # Human-readable explanation

    # Status
    status = Column(String, default="pending", index=True)  # "pending", "reviewed", "approved", "rejected"

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="job_matches")
    job = relationship("Job", back_populates="matches")
