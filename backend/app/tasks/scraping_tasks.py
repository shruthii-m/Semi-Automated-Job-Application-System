from celery import Task
from app.tasks.celery_app import celery_app
from app.database import SessionLocal
from app.scrapers.linkedin_scraper import scrape_linkedin_jobs
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class DatabaseTask(Task):
    """Base task with database session management."""

    _db = None

    @property
    def db(self):
        if self._db is None:
            self._db = SessionLocal()
        return self._db

    def after_return(self, *args, **kwargs):
        if self._db is not None:
            self._db.close()


@celery_app.task(base=DatabaseTask, bind=True, name="app.tasks.scraping_tasks.scrape_linkedin_task")
def scrape_linkedin_task(self):
    """Celery task to scrape LinkedIn jobs."""
    logger.info("Starting LinkedIn scraping task")

    try:
        # Get preferred job titles and locations from settings
        job_titles = settings.PREFERRED_JOB_TITLES.split(",")
        locations = settings.PREFERRED_LOCATIONS.split(",")

        total_saved = 0

        # Scrape for each combination of job title and location
        for job_title in job_titles[:1]:  # Start with first title to avoid rate limits
            for location in locations[:1]:  # Start with first location
                try:
                    logger.info(f"Scraping LinkedIn: {job_title} in {location}")

                    saved = scrape_linkedin_jobs(
                        db=self.db,
                        search_query=job_title.strip(),
                        location=location.strip(),
                        experience_level="3",  # Associate level (2-5 years)
                        max_jobs=25,  # Conservative to avoid rate limits
                        easy_apply_only=True,
                        posted_within_days=7,
                    )

                    total_saved += saved
                    logger.info(f"Saved {saved} jobs for {job_title} in {location}")

                except Exception as e:
                    logger.error(f"Error scraping {job_title} in {location}: {e}")
                    continue

        logger.info(f"LinkedIn scraping task completed: {total_saved} jobs saved")
        return {"total_saved": total_saved}

    except Exception as e:
        logger.error(f"LinkedIn scraping task failed: {e}")
        raise


@celery_app.task(base=DatabaseTask, bind=True, name="app.tasks.scraping_tasks.scrape_indeed_task")
def scrape_indeed_task(self):
    """Celery task to scrape Indeed jobs."""
    logger.info("Starting Indeed scraping task")
    # TODO: Implement Indeed scraper
    return {"total_saved": 0}


@celery_app.task(base=DatabaseTask, bind=True, name="app.tasks.scraping_tasks.scrape_greenhouse_task")
def scrape_greenhouse_task(self):
    """Celery task to scrape Greenhouse jobs."""
    logger.info("Starting Greenhouse scraping task")
    # TODO: Implement Greenhouse scraper
    return {"total_saved": 0}


@celery_app.task(base=DatabaseTask, bind=True, name="app.tasks.scraping_tasks.scrape_lever_task")
def scrape_lever_task(self):
    """Celery task to scrape Lever jobs."""
    logger.info("Starting Lever scraping task")
    # TODO: Implement Lever scraper
    return {"total_saved": 0}
