from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://jobuser:jobpass@localhost:5432/job_tracker"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"

    # Security
    SECRET_KEY: str = "change-this-in-production"
    ENCRYPTION_KEY: str = "change-this-in-production"

    # User Profile
    USER_EMAIL: str = "user@example.com"
    USER_PHONE: str = "+1234567890"
    USER_LOCATION: str = "Seattle, WA"
    USER_LINKEDIN_URL: str = ""
    USER_GITHUB_URL: str = ""

    # Job Search Preferences
    PREFERRED_JOB_TITLES: str = "Backend Engineer,Software Engineer,Backend Developer"
    PREFERRED_LOCATIONS: str = "Seattle,Remote"
    REMOTE_PREFERENCE: str = "hybrid"
    MIN_SALARY: int = 150000
    MAX_SALARY: int = 200000
    REQUIRES_SPONSORSHIP: bool = False

    # Rate Limits
    LINKEDIN_RATE_LIMIT: int = 30
    INDEED_RATE_LIMIT: int = 60
    GREENHOUSE_RATE_LIMIT: int = 100

    # Proxy Settings
    USE_PROXY: bool = False
    PROXY_URL: str = ""

    # Browser Settings
    HEADLESS_BROWSER: bool = True
    BROWSER_TIMEOUT: int = 30000

    # Application
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
