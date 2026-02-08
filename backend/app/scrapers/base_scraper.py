from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from datetime import datetime
import logging
from sqlalchemy.orm import Session
from app.models.job import Job, JobSkill
from app.utils.text_processing import (
    extract_skills_from_text,
    extract_salary_from_text,
    extract_experience_level,
    clean_company_name,
)

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """Abstract base class for job scrapers."""

    def __init__(self, db: Session):
        self.db = db
        self.scraped_jobs = []

    @abstractmethod
    def scrape(self, **kwargs) -> List[Dict]:
        """
        Scrape jobs from the platform.

        Returns:
            List of job dictionaries
        """
        pass

    def save_jobs(self, jobs: List[Dict]) -> int:
        """
        Save scraped jobs to database.

        Args:
            jobs: List of job dictionaries

        Returns:
            Number of new jobs saved
        """
        saved_count = 0

        for job_data in jobs:
            try:
                # Check if job already exists
                existing_job = self.db.query(Job).filter(
                    Job.external_job_id == job_data["external_job_id"]
                ).first()

                if existing_job:
                    # Update existing job
                    for key, value in job_data.items():
                        if key != "skills" and hasattr(existing_job, key):
                            setattr(existing_job, key, value)
                    existing_job.updated_at = datetime.utcnow()
                    logger.info(f"Updated existing job: {job_data['job_title']} at {job_data['company_name']}")
                else:
                    # Create new job
                    skills = job_data.pop("skills", [])
                    job = Job(**job_data)
                    self.db.add(job)
                    self.db.flush()  # Get job.id

                    # Add skills
                    for skill_data in skills:
                        skill = JobSkill(job_id=job.id, **skill_data)
                        self.db.add(skill)

                    saved_count += 1
                    logger.info(f"Saved new job: {job_data['job_title']} at {job_data['company_name']}")

                self.db.commit()

            except Exception as e:
                logger.error(f"Error saving job: {e}")
                self.db.rollback()
                continue

        return saved_count

    def extract_job_skills(self, job_description: str, job_requirements: str = "") -> List[Dict]:
        """
        Extract skills from job description and requirements.

        Args:
            job_description: Job description text
            job_requirements: Job requirements text

        Returns:
            List of skill dictionaries with skill_name and is_required
        """
        # Common tech skills to search for
        common_skills = [
            # Programming Languages
            "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Go", "Golang",
            "Ruby", "PHP", "Swift", "Kotlin", "Rust", "Scala",
            # Frameworks
            "Spring", "Spring Boot", "Django", "Flask", "FastAPI", "React", "Angular",
            "Vue", "Node.js", "Express", "Next.js", "Laravel", ".NET",
            # Databases
            "PostgreSQL", "MySQL", "MongoDB", "Redis", "Cassandra", "DynamoDB",
            "Elasticsearch", "SQL Server", "Oracle",
            # Cloud
            "AWS", "Azure", "GCP", "Google Cloud", "EC2", "S3", "Lambda",
            "Kubernetes", "Docker", "Terraform",
            # Messaging
            "Kafka", "RabbitMQ", "SQS", "SNS",
            # Other
            "Git", "Jenkins", "CI/CD", "Microservices", "REST API", "GraphQL",
            "Agile", "Scrum", "TDD",
        ]

        combined_text = f"{job_description} {job_requirements}"
        found_skills = extract_skills_from_text(combined_text, common_skills)

        skills = []
        for skill in found_skills:
            # Determine if required or preferred
            is_required = any(
                keyword in job_requirements.lower()
                for keyword in ["required", "must have", "mandatory"]
            ) if job_requirements else True

            skills.append({
                "skill_name": skill,
                "is_required": is_required,
            })

        return skills

    def parse_salary(self, salary_text: str) -> tuple[Optional[int], Optional[int]]:
        """Parse salary text into min and max values."""
        if not salary_text:
            return None, None

        return extract_salary_from_text(salary_text)

    def determine_experience_level(self, job_description: str, job_title: str) -> str:
        """Determine experience level from job description and title."""
        combined_text = f"{job_title} {job_description}"
        return extract_experience_level(combined_text)

    def normalize_company_name(self, company: str) -> str:
        """Normalize company name."""
        return clean_company_name(company)
