from sqlalchemy import Column, Integer, String, ForeignKey, Float, Boolean, DateTime, Text, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    phone = Column(String)
    location = Column(String)
    linkedin_url = Column(String)
    github_url = Column(String)
    resume_path = Column(String)
    resume_text = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    skills = relationship("UserSkill", back_populates="user", cascade="all, delete-orphan")
    preferences = relationship("UserPreference", back_populates="user", uselist=False, cascade="all, delete-orphan")
    job_matches = relationship("JobMatch", back_populates="user", cascade="all, delete-orphan")
    applications = relationship("Application", back_populates="user", cascade="all, delete-orphan")
    credentials = relationship("PlatformCredential", back_populates="user", cascade="all, delete-orphan")


class UserSkill(Base):
    __tablename__ = "user_skills"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    skill_name = Column(String, nullable=False)
    skill_category = Column(String)  # e.g., "Programming Language", "Framework", "Database", "Tool"
    years_of_experience = Column(Float, default=0.0)
    proficiency_level = Column(String)  # e.g., "Beginner", "Intermediate", "Advanced", "Expert"
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="skills")


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    job_titles = Column(ARRAY(String))  # List of preferred job titles
    locations = Column(ARRAY(String))  # List of preferred locations
    remote_preference = Column(String)  # "remote", "hybrid", "onsite", "any"
    min_salary = Column(Integer)
    max_salary = Column(Integer)
    requires_sponsorship = Column(Boolean, default=False)
    can_start_date = Column(String)  # e.g., "June 2026"
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="preferences")
