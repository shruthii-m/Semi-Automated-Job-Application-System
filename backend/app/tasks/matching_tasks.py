from celery import Task
from app.tasks.celery_app import celery_app
from app.database import SessionLocal
from app.services.matching_engine import compute_job_matches
from app.models.user import User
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


@celery_app.task(base=DatabaseTask, bind=True, name="app.tasks.matching_tasks.compute_matches_task")
def compute_matches_task(self):
    """Celery task to compute job matches for all users."""
    logger.info("Starting matching engine task")

    try:
        # Get all users
        users = self.db.query(User).all()
        logger.info(f"Found {len(users)} users")

        total_matches = 0

        for user in users:
            try:
                matches = compute_job_matches(self.db, user.id)
                total_matches += matches
                logger.info(f"Computed {matches} matches for user {user.id}")
            except Exception as e:
                logger.error(f"Error computing matches for user {user.id}: {e}")
                continue

        logger.info(f"Matching engine task completed: {total_matches} total matches")
        return {"total_matches": total_matches}

    except Exception as e:
        logger.error(f"Matching engine task failed: {e}")
        raise
