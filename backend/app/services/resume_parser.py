import re
from typing import Dict, List, Tuple
import pdfplumber
from pathlib import Path


class ResumeParser:
    """Parse resume PDF to extract skills, experience, and profile information."""

    # Common skill categories and their keywords
    SKILL_CATEGORIES = {
        "Programming Language": [
            "python", "java", "javascript", "typescript", "c++", "c#", "go", "golang",
            "ruby", "php", "swift", "kotlin", "rust", "scala", "r", "matlab"
        ],
        "Framework": [
            "spring", "spring boot", "django", "flask", "fastapi", "react", "angular",
            "vue", "node.js", "express", "next.js", "laravel", "rails", ".net", "asp.net"
        ],
        "Database": [
            "postgresql", "mysql", "mongodb", "redis", "cassandra", "dynamodb",
            "elasticsearch", "sql server", "oracle", "sqlite"
        ],
        "Cloud": [
            "aws", "azure", "gcp", "google cloud", "amazon web services", "ec2", "s3",
            "lambda", "cloudformation", "terraform", "kubernetes", "k8s", "docker"
        ],
        "Tool": [
            "git", "jenkins", "gitlab", "github", "bitbucket", "jira", "confluence",
            "docker", "kubernetes", "ansible", "maven", "gradle", "webpack", "npm"
        ],
        "Architecture": [
            "microservices", "rest api", "graphql", "event-driven", "serverless",
            "distributed systems", "system design", "api design"
        ],
        "Messaging": [
            "kafka", "rabbitmq", "redis", "sqs", "sns", "pubsub"
        ],
        "Methodology": [
            "agile", "scrum", "tdd", "ci/cd", "devops", "continuous integration",
            "continuous deployment"
        ]
    }

    def __init__(self, resume_path: str):
        self.resume_path = Path(resume_path)
        self.text = ""
        self.skills = []
        self.experience_years = 0.0

    def parse(self) -> Dict:
        """Parse the resume and extract all information."""
        self.text = self._extract_text()
        self.skills = self._extract_skills()
        self.experience_years = self._calculate_experience()

        return {
            "text": self.text,
            "skills": self.skills,
            "experience_years": self.experience_years,
        }

    def _extract_text(self) -> str:
        """Extract text from PDF."""
        text_parts = []
        try:
            with pdfplumber.open(self.resume_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
        except Exception as e:
            raise ValueError(f"Failed to extract text from PDF: {e}")

        return "\n".join(text_parts)

    def _extract_skills(self) -> List[Dict]:
        """Extract skills from resume text."""
        text_lower = self.text.lower()
        found_skills = []
        skill_set = set()  # To avoid duplicates

        for category, keywords in self.SKILL_CATEGORIES.items():
            for keyword in keywords:
                # Use word boundaries to match whole words
                pattern = r'\b' + re.escape(keyword) + r'\b'
                if re.search(pattern, text_lower):
                    if keyword not in skill_set:
                        skill_set.add(keyword)
                        found_skills.append({
                            "skill_name": keyword.title(),
                            "skill_category": category,
                            "proficiency_level": self._estimate_proficiency(keyword, text_lower),
                        })

        return found_skills

    def _estimate_proficiency(self, skill: str, text: str) -> str:
        """Estimate proficiency level based on context."""
        # Count occurrences
        occurrences = text.count(skill.lower())

        # Simple heuristic: more mentions = higher proficiency
        if occurrences >= 5:
            return "Advanced"
        elif occurrences >= 3:
            return "Intermediate"
        else:
            return "Beginner"

    def _calculate_experience(self) -> float:
        """Calculate years of experience from resume."""
        # Look for experience patterns like "3 years", "3+ years", "2019 - Present"
        experience_patterns = [
            r'(\d+)\+?\s*years?\s+(?:of\s+)?experience',
            r'experience:\s*(\d+)\+?\s*years?',
        ]

        for pattern in experience_patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                return float(match.group(1))

        # Try to find date ranges (e.g., "June 2021 - Present")
        date_pattern = r'(\d{4})\s*[-–]\s*(?:Present|Current|\d{4})'
        matches = re.findall(date_pattern, self.text)

        if matches:
            # Calculate from earliest year
            from datetime import datetime
            current_year = datetime.now().year
            earliest_year = min(int(year) for year in matches)
            return float(current_year - earliest_year)

        # Default to 0 if we can't determine
        return 0.0


def parse_resume(resume_path: str) -> Dict:
    """Parse resume and return extracted information."""
    parser = ResumeParser(resume_path)
    return parser.parse()
