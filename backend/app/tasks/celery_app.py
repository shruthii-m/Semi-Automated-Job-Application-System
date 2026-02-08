from celery import Celery
from celery.schedules import crontab
from app.config import settings

# Create Celery app
celery_app = Celery(
    "job_tracker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.tasks.scraping_tasks", "app.tasks.matching_tasks"],
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=100,
)

# Celery Beat schedule (daily scraping)
celery_app.conf.beat_schedule = {
    "scrape-linkedin-daily": {
        "task": "app.tasks.scraping_tasks.scrape_linkedin_task",
        "schedule": crontab(hour=2, minute=0),  # 2 AM daily
        "args": (),
    },
    "scrape-indeed-daily": {
        "task": "app.tasks.scraping_tasks.scrape_indeed_task",
        "schedule": crontab(hour=2, minute=30),  # 2:30 AM daily
        "args": (),
    },
    "scrape-greenhouse-daily": {
        "task": "app.tasks.scraping_tasks.scrape_greenhouse_task",
        "schedule": crontab(hour=3, minute=0),  # 3 AM daily
        "args": (),
    },
    "scrape-lever-daily": {
        "task": "app.tasks.scraping_tasks.scrape_lever_task",
        "schedule": crontab(hour=3, minute=30),  # 3:30 AM daily
        "args": (),
    },
    "run-matching-engine-daily": {
        "task": "app.tasks.matching_tasks.compute_matches_task",
        "schedule": crontab(hour=4, minute=0),  # 4 AM daily
        "args": (),
    },
}
