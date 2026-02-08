from sqlalchemy import Column, Integer, String, ForeignKey, Boolean, DateTime, Text, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    external_job_id = Column(String, unique=True, index=True, nullable=False)  # Unique ID from platform
    platform = Column(String, nullable=False, index=True)  # "linkedin", "indeed", "greenhouse", "lever"
    company_name = Column(String, nullable=False, index=True)
    job_title = Column(String, nullable=False)
    job_url = Column(String, nullable=False)
    location = Column(String)
    remote_type = Column(String)  # "remote", "hybrid", "onsite"
    salary_min = Column(Integer)
    salary_max = Column(Integer)
    job_description = Column(Text)
    job_requirements = Column(Text)
    experience_level = Column(String)  # "entry", "mid", "senior", "lead", "staff"
    application_method = Column(String)  # "easy_apply", "quick_apply", "ats", "company_site"
    posted_date = Column(DateTime(timezone=True))
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    skills = relationship("JobSkill", back_populates="job", cascade="all, delete-orphan")
    matches = relationship("JobMatch", back_populates="job", cascade="all, delete-orphan")
    applications = relationship("Application", back_populates="job", cascade="all, delete-orphan")


class JobSkill(Base):
    __tablename__ = "job_skills"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    skill_name = Column(String, nullable=False)
    is_required = Column(Boolean, default=True)  # True if required, False if preferred
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    job = relationship("Job", back_populates="skills")
