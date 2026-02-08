import re
from typing import List, Set
from rapidfuzz import fuzz


def extract_skills_from_text(text: str, known_skills: List[str]) -> Set[str]:
    """
    Extract skills from text by matching against known skills.

    Args:
        text: Text to extract skills from
        known_skills: List of known skills to search for

    Returns:
        Set of found skills
    """
    text_lower = text.lower()
    found_skills = set()

    for skill in known_skills:
        skill_lower = skill.lower()
        # Use word boundaries to match whole words
        pattern = r'\b' + re.escape(skill_lower) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.add(skill)

    return found_skills


def calculate_text_similarity(text1: str, text2: str) -> float:
    """
    Calculate similarity between two texts (0-100).

    Uses fuzzy string matching to handle variations.
    """
    if not text1 or not text2:
        return 0.0

    return fuzz.ratio(text1.lower(), text2.lower())


def normalize_skill_name(skill: str) -> str:
    """Normalize skill name for comparison."""
    # Convert to lowercase
    skill = skill.lower()

    # Remove special characters
    skill = re.sub(r'[^\w\s.-]', '', skill)

    # Normalize whitespace
    skill = ' '.join(skill.split())

    # Common normalizations
    normalizations = {
        'nodejs': 'node.js',
        'nextjs': 'next.js',
        'reactjs': 'react',
        'vuejs': 'vue',
        'postgresql': 'postgres',
        'k8s': 'kubernetes',
    }

    return normalizations.get(skill, skill)


def extract_salary_from_text(text: str) -> tuple[int, int]:
    """
    Extract salary range from text.

    Returns:
        Tuple of (min_salary, max_salary) or (None, None)
    """
    if not text:
        return None, None

    # Pattern to match salary ranges like "$100K - $150K" or "$100,000 - $150,000"
    patterns = [
        r'\$?(\d{1,3})[,]?(\d{3})[,]?(\d{3})?\s*[-–to]\s*\$?(\d{1,3})[,]?(\d{3})[,]?(\d{3})?',
        r'\$?(\d{2,3})[kK]\s*[-–to]\s*\$?(\d{2,3})[kK]',
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            groups = match.groups()
            if 'k' in text.lower() or 'K' in text:
                # Handle "100K" format
                min_sal = int(groups[0]) * 1000
                max_sal = int(groups[1]) * 1000
            else:
                # Handle "$100,000" format
                min_sal = int(''.join(filter(str.isdigit, ''.join(groups[:3]))))
                max_sal = int(''.join(filter(str.isdigit, ''.join(groups[3:]))))

            return min_sal, max_sal

    return None, None


def extract_experience_level(text: str) -> str:
    """
    Extract experience level from job description.

    Returns:
        One of: "entry", "mid", "senior", "lead", "staff"
    """
    if not text:
        return "mid"  # Default

    text_lower = text.lower()

    # Patterns for each level
    if any(word in text_lower for word in ['entry level', 'junior', 'graduate', '0-2 years', '0-1 year']):
        return "entry"
    elif any(word in text_lower for word in ['staff engineer', 'principal', 'distinguished']):
        return "staff"
    elif any(word in text_lower for word in ['lead', 'tech lead', 'engineering manager']):
        return "lead"
    elif any(word in text_lower for word in ['senior', 'sr.', '5+ years', '7+ years']):
        return "senior"
    elif any(word in text_lower for word in ['mid-level', 'intermediate', '2-5 years', '3-5 years']):
        return "mid"

    return "mid"  # Default


def clean_company_name(company: str) -> str:
    """Clean and normalize company name."""
    if not company:
        return ""

    # Remove common suffixes
    suffixes = [' Inc.', ' Inc', ' LLC', ' Ltd.', ' Ltd', ' Corporation', ' Corp.', ' Corp']
    for suffix in suffixes:
        if company.endswith(suffix):
            company = company[:-len(suffix)]

    return company.strip()
