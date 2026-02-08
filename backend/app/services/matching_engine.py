from typing import List, Dict, Tuple
from sqlalchemy.orm import Session
from app.models.user import User, UserSkill, UserPreference
from app.models.job import Job, JobSkill
from app.models.matching import JobMatch
from rapidfuzz import fuzz
import logging

logger = logging.getLogger(__name__)


class MatchingEngine:
    """Match jobs to user profile and calculate match scores."""

    # Component weights (must sum to 1.0)
    WEIGHTS = {
        "skill": 0.40,
        "experience": 0.25,
        "location": 0.15,
        "salary": 0.10,
        "title": 0.10,
    }

    def __init__(self, db: Session):
        self.db = db

    def compute_matches(self, user_id: int, min_score: float = 50.0) -> int:
        """
        Compute job matches for a user.

        Args:
            user_id: User ID
            min_score: Minimum match score to save (0-100)

        Returns:
            Number of matches computed
        """
        logger.info(f"Computing matches for user {user_id}")

        # Get user profile
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            logger.error(f"User {user_id} not found")
            return 0

        # Get active jobs that haven't been matched yet
        existing_match_job_ids = {
            m.job_id for m in self.db.query(JobMatch.job_id).filter(JobMatch.user_id == user_id).all()
        }

        jobs = (
            self.db.query(Job)
            .filter(Job.is_active == True)
            .filter(~Job.id.in_(existing_match_job_ids))
            .all()
        )

        logger.info(f"Found {len(jobs)} jobs to match")

        matches_created = 0

        for job in jobs:
            try:
                # Calculate match score
                match_data = self.calculate_match(user, job)

                # Only save matches above threshold
                if match_data["match_score"] >= min_score:
                    job_match = JobMatch(
                        user_id=user_id,
                        job_id=job.id,
                        **match_data
                    )
                    self.db.add(job_match)
                    matches_created += 1

                    if matches_created % 10 == 0:
                        self.db.commit()
                        logger.info(f"Saved {matches_created} matches so far")

            except Exception as e:
                logger.error(f"Error matching job {job.id}: {e}")
                continue

        self.db.commit()
        logger.info(f"Computed {matches_created} matches for user {user_id}")
        return matches_created

    def calculate_match(self, user: User, job: Job) -> Dict:
        """Calculate match score and details for a job."""
        # Calculate component scores
        skill_score, matching_skills, missing_skills = self._calculate_skill_match(user, job)
        experience_score = self._calculate_experience_match(user, job)
        location_score = self._calculate_location_match(user, job)
        salary_score = self._calculate_salary_match(user, job)
        title_score = self._calculate_title_match(user, job)

        # Calculate weighted overall score
        match_score = (
            skill_score * self.WEIGHTS["skill"] +
            experience_score * self.WEIGHTS["experience"] +
            location_score * self.WEIGHTS["location"] +
            salary_score * self.WEIGHTS["salary"] +
            title_score * self.WEIGHTS["title"]
        )

        # Generate match reason
        match_reason = self._generate_match_reason(
            skill_score, experience_score, location_score, salary_score, title_score,
            matching_skills, missing_skills
        )

        return {
            "match_score": round(match_score, 2),
            "skill_match_score": round(skill_score, 2),
            "experience_match_score": round(experience_score, 2),
            "location_match_score": round(location_score, 2),
            "salary_match_score": round(salary_score, 2),
            "title_match_score": round(title_score, 2),
            "matching_skills": matching_skills,
            "missing_skills": missing_skills,
            "match_reason": match_reason,
            "status": "pending",
        }

    def _calculate_skill_match(self, user: User, job: Job) -> Tuple[float, List[str], List[str]]:
        """Calculate skill match score (0-100)."""
        user_skills = {skill.skill_name.lower() for skill in user.skills}
        job_skills = self.db.query(JobSkill).filter(JobSkill.job_id == job.id).all()

        if not job_skills:
            return 50.0, [], []  # Neutral score if no skills specified

        required_skills = [s.skill_name for s in job_skills if s.is_required]
        preferred_skills = [s.skill_name for s in job_skills if not s.is_required]

        # Calculate matches
        matching_required = [s for s in required_skills if s.lower() in user_skills]
        matching_preferred = [s for s in preferred_skills if s.lower() in user_skills]
        missing_required = [s for s in required_skills if s.lower() not in user_skills]

        # Calculate score
        if required_skills:
            required_match_ratio = len(matching_required) / len(required_skills)
            required_score = required_match_ratio * 70  # 70% weight on required
        else:
            required_score = 70  # Full points if no required skills

        if preferred_skills:
            preferred_match_ratio = len(matching_preferred) / len(preferred_skills)
            preferred_score = preferred_match_ratio * 30  # 30% weight on preferred
        else:
            preferred_score = 30  # Full points if no preferred skills

        score = required_score + preferred_score

        # Bonus if exceeds requirements
        if required_skills and len(matching_required) == len(required_skills):
            score = min(100, score + 10)

        matching_skills = matching_required + matching_preferred

        return score, matching_skills, missing_required

    def _calculate_experience_match(self, user: User, job: Job) -> float:
        """Calculate experience match score (0-100)."""
        # Get user's experience from resume or calculate from skills
        user_experience = 3.5  # Default for Shruthi - TODO: get from user profile

        # Parse experience level from job
        experience_map = {
            "entry": (0, 2),
            "mid": (2, 5),
            "senior": (5, 10),
            "lead": (8, 15),
            "staff": (10, 20),
        }

        job_level = job.experience_level or "mid"
        min_exp, max_exp = experience_map.get(job_level, (2, 5))

        # Perfect match if within range
        if min_exp <= user_experience <= max_exp:
            return 100.0

        # Under-qualified
        if user_experience < min_exp:
            deficit = min_exp - user_experience
            if deficit <= 1:
                return 80.0  # Slightly under
            elif deficit <= 2:
                return 60.0
            else:
                return 40.0  # Significantly under

        # Over-qualified
        if user_experience > max_exp:
            excess = user_experience - max_exp
            if excess <= 2:
                return 85.0  # Slightly over
            else:
                return 70.0  # Significantly over

        return 50.0  # Default

    def _calculate_location_match(self, user: User, job: Job) -> float:
        """Calculate location match score (0-100)."""
        user_pref = user.preferences
        if not user_pref:
            return 50.0  # Neutral if no preference

        user_locations = [loc.lower().strip() for loc in (user_pref.locations or [])]
        user_remote_pref = (user_pref.remote_preference or "any").lower()

        job_location = (job.location or "").lower()
        job_remote = (job.remote_type or "onsite").lower()

        # Remote job
        if job_remote == "remote":
            if user_remote_pref in ["remote", "any"]:
                return 100.0
            return 80.0

        # Hybrid job
        if job_remote == "hybrid":
            if user_remote_pref in ["hybrid", "any"]:
                # Check if location matches
                if any(loc in job_location for loc in user_locations):
                    return 100.0
                return 70.0
            elif user_remote_pref == "remote":
                return 80.0
            return 60.0

        # Onsite job
        if job_remote == "onsite":
            if any(loc in job_location for loc in user_locations):
                if user_remote_pref in ["onsite", "any"]:
                    return 90.0
                return 70.0  # User prefers remote but job is onsite nearby
            return 30.0  # Different location

        return 50.0  # Default

    def _calculate_salary_match(self, user: User, job: Job) -> float:
        """Calculate salary match score (0-100)."""
        user_pref = user.preferences
        if not user_pref or not user_pref.min_salary:
            return 50.0  # Neutral if no preference

        user_min = user_pref.min_salary
        user_max = user_pref.max_salary or user_min * 2

        job_min = job.salary_min
        job_max = job.salary_max

        if not job_min and not job_max:
            return 50.0  # Neutral if salary not specified

        # Use job_min or job_max if only one is specified
        if not job_max:
            job_max = job_min * 1.5 if job_min else None
        if not job_min:
            job_min = job_max * 0.7 if job_max else None

        # Check overlap
        if job_max and job_max >= user_min and job_min and job_min <= user_max:
            # Ranges overlap - perfect match
            return 100.0

        # No overlap - calculate distance
        if job_max and job_max < user_min:
            # Job pays less than desired
            deficit_pct = (user_min - job_max) / user_min * 100
            if deficit_pct < 10:
                return 70.0
            elif deficit_pct < 20:
                return 50.0
            else:
                return 30.0

        if job_min and job_min > user_max:
            # Job pays more than desired (not a problem!)
            return 90.0

        return 50.0  # Default

    def _calculate_title_match(self, user: User, job: Job) -> float:
        """Calculate job title match score (0-100)."""
        user_pref = user.preferences
        if not user_pref or not user_pref.job_titles:
            return 50.0  # Neutral if no preference

        job_title = job.job_title.lower()
        user_titles = [title.lower().strip() for title in user_pref.job_titles]

        # Exact match
        if job_title in user_titles:
            return 100.0

        # Fuzzy match
        max_similarity = 0
        for user_title in user_titles:
            similarity = fuzz.ratio(job_title, user_title)
            max_similarity = max(max_similarity, similarity)

        return max_similarity

    def _generate_match_reason(
        self, skill_score, exp_score, loc_score, sal_score, title_score,
        matching_skills, missing_skills
    ) -> str:
        """Generate human-readable match explanation."""
        reasons = []

        # Skills
        if skill_score >= 70:
            reasons.append(f"✓ Skills: {len(matching_skills)} skills matched")
            if missing_skills:
                reasons.append(f"✗ Missing: {', '.join(missing_skills[:3])}")
        else:
            reasons.append(f"⚠ Skills: Only {len(matching_skills)} skills matched")

        # Experience
        if exp_score >= 80:
            reasons.append("✓ Experience: Good fit for your experience level")
        elif exp_score >= 60:
            reasons.append("⚠ Experience: Slightly different level")
        else:
            reasons.append("✗ Experience: May not match your level")

        # Location
        if loc_score >= 80:
            reasons.append("✓ Location: Matches your preference")
        elif loc_score >= 50:
            reasons.append("⚠ Location: Partial match")

        # Salary
        if sal_score >= 80:
            reasons.append("✓ Salary: Within your target range")

        # Title
        if title_score >= 80:
            reasons.append("✓ Title: Matches your preferred roles")

        return "\n".join(reasons)


def compute_job_matches(db: Session, user_id: int) -> int:
    """Compute job matches for a user."""
    engine = MatchingEngine(db)
    return engine.compute_matches(user_id)
