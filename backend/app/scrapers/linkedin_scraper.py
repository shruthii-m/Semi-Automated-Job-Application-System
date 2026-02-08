import asyncio
import time
import random
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from playwright.async_api import async_playwright, Page
import logging
from sqlalchemy.orm import Session
from app.scrapers.base_scraper import BaseScraper
from app.utils.rate_limiter import PlatformRateLimiter
from app.config import settings

logger = logging.getLogger(__name__)


class LinkedInScraper(BaseScraper):
    """Scraper for LinkedIn job postings."""

    BASE_URL = "https://www.linkedin.com"
    JOBS_SEARCH_URL = "https://www.linkedin.com/jobs/search/"

    def __init__(self, db: Session):
        super().__init__(db)
        self.rate_limiter = PlatformRateLimiter()

    async def scrape(
        self,
        search_query: str = "backend engineer",
        location: str = "Seattle, WA",
        experience_level: str = "2",  # 1=Internship, 2=Entry level, 3=Associate, 4=Mid-Senior, 5=Director
        max_jobs: int = 50,
        easy_apply_only: bool = True,
        posted_within_days: int = 7,
    ) -> List[Dict]:
        """
        Scrape LinkedIn jobs.

        Args:
            search_query: Job search query (e.g., "backend engineer")
            location: Location to search in
            experience_level: Experience level filter (1-5)
            max_jobs: Maximum number of jobs to scrape
            easy_apply_only: Only get Easy Apply jobs
            posted_within_days: Only get jobs posted within N days

        Returns:
            List of job dictionaries
        """
        logger.info(f"Starting LinkedIn scrape: query='{search_query}', location='{location}'")

        jobs = []

        async with async_playwright() as p:
            browser = await self._create_browser(p)
            page = await browser.new_page()

            try:
                # Load session or login
                await self._load_session(page)

                # Search for jobs
                search_url = self._build_search_url(
                    search_query, location, experience_level, easy_apply_only, posted_within_days
                )
                logger.info(f"Navigating to: {search_url}")

                await page.goto(search_url, wait_until="networkidle")
                await self._random_delay(2, 4)

                # Scroll and load jobs
                job_cards = await self._get_job_cards(page, max_jobs)
                logger.info(f"Found {len(job_cards)} job cards")

                # Extract job details
                for idx, card in enumerate(job_cards[:max_jobs]):
                    try:
                        # Rate limiting
                        if not self.rate_limiter.linkedin_acquire():
                            logger.warning("Rate limit reached, stopping scrape")
                            break

                        job_data = await self._extract_job_data(page, card)
                        if job_data:
                            jobs.append(job_data)
                            logger.info(f"Scraped job {idx + 1}/{max_jobs}: {job_data['job_title']} at {job_data['company_name']}")

                        await self._random_delay(2, 4)

                    except Exception as e:
                        logger.error(f"Error extracting job {idx + 1}: {e}")
                        continue

            except Exception as e:
                logger.error(f"Error during LinkedIn scraping: {e}")
            finally:
                await browser.close()

        logger.info(f"LinkedIn scrape completed: {len(jobs)} jobs scraped")
        return jobs

    async def _create_browser(self, playwright):
        """Create browser with anti-detection."""
        browser = await playwright.chromium.launch(
            headless=settings.HEADLESS_BROWSER,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
            ]
        )
        return browser

    async def _load_session(self, page: Page):
        """Load saved session or require manual login."""
        # TODO: Load saved cookies from database
        # For now, navigate to LinkedIn and wait for manual login if needed
        await page.goto(self.BASE_URL)
        await self._random_delay(1, 2)

        # Check if logged in
        if "feed" not in page.url and "login" in page.url:
            logger.warning("Not logged into LinkedIn. Please log in manually.")
            logger.warning("Waiting 30 seconds for manual login...")
            await asyncio.sleep(30)

    def _build_search_url(
        self,
        query: str,
        location: str,
        experience_level: str,
        easy_apply_only: bool,
        posted_within_days: int,
    ) -> str:
        """Build LinkedIn job search URL with filters."""
        params = {
            "keywords": query,
            "location": location,
            "f_E": experience_level,  # Experience level
        }

        if easy_apply_only:
            params["f_AL"] = "true"  # Easy Apply filter

        if posted_within_days:
            # r604800 = past week, r86400 = past 24 hours
            if posted_within_days <= 1:
                params["f_TPR"] = "r86400"
            elif posted_within_days <= 7:
                params["f_TPR"] = "r604800"
            else:
                params["f_TPR"] = "r2592000"  # Past month

        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        return f"{self.JOBS_SEARCH_URL}?{query_string}"

    async def _get_job_cards(self, page: Page, max_jobs: int) -> List:
        """Get job cards by scrolling the page."""
        job_cards = []

        # Scroll to load more jobs
        for _ in range(max_jobs // 25 + 1):  # LinkedIn shows ~25 jobs per page
            try:
                # Wait for job cards to load
                await page.wait_for_selector(".job-card-container", timeout=5000)

                # Get all job cards
                cards = await page.query_selector_all(".job-card-container")
                job_cards.extend(cards)

                # Scroll down
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await self._random_delay(1, 2)

                # Check if we have enough jobs
                if len(job_cards) >= max_jobs:
                    break

            except Exception as e:
                logger.warning(f"Error loading job cards: {e}")
                break

        return job_cards

    async def _extract_job_data(self, page: Page, card) -> Optional[Dict]:
        """Extract job data from a job card."""
        try:
            # Click on the job card to load details
            await card.click()
            await self._random_delay(1, 2)

            # Wait for job details to load
            await page.wait_for_selector(".job-details", timeout=5000)

            # Extract job ID
            job_id = await card.get_attribute("data-job-id")
            if not job_id:
                return None

            # Extract job URL
            job_url = f"https://www.linkedin.com/jobs/view/{job_id}"

            # Extract company name
            company_elem = await card.query_selector(".job-card-container__company-name")
            company_name = await company_elem.inner_text() if company_elem else "Unknown"

            # Extract job title
            title_elem = await card.query_selector(".job-card-list__title")
            job_title = await title_elem.inner_text() if title_elem else "Unknown"

            # Extract location
            location_elem = await card.query_selector(".job-card-container__metadata-item")
            location = await location_elem.inner_text() if location_elem else ""

            # Extract job description from details panel
            desc_elem = await page.query_selector(".jobs-description__content")
            description = await desc_elem.inner_text() if desc_elem else ""

            # Check if Easy Apply is available
            easy_apply_btn = await page.query_selector(".jobs-apply-button")
            has_easy_apply = easy_apply_btn is not None

            # Extract salary if available
            salary_elem = await card.query_selector(".job-card-container__salary-info")
            salary_text = await salary_elem.inner_text() if salary_elem else ""
            salary_min, salary_max = self.parse_salary(salary_text)

            # Determine remote type
            remote_type = "onsite"
            if any(keyword in description.lower() for keyword in ["remote", "work from home"]):
                remote_type = "remote"
            elif "hybrid" in description.lower():
                remote_type = "hybrid"

            # Extract skills
            skills = self.extract_job_skills(description)

            # Determine experience level
            experience_level = self.determine_experience_level(description, job_title)

            job_data = {
                "external_job_id": f"linkedin_{job_id}",
                "platform": "linkedin",
                "company_name": self.normalize_company_name(company_name.strip()),
                "job_title": job_title.strip(),
                "job_url": job_url,
                "location": location.strip(),
                "remote_type": remote_type,
                "salary_min": salary_min,
                "salary_max": salary_max,
                "job_description": description[:5000],  # Limit to 5000 chars
                "job_requirements": "",
                "experience_level": experience_level,
                "application_method": "easy_apply" if has_easy_apply else "company_site",
                "posted_date": datetime.utcnow(),
                "is_active": True,
                "skills": skills,
            }

            return job_data

        except Exception as e:
            logger.error(f"Error extracting job data: {e}")
            return None

    async def _random_delay(self, min_seconds: float, max_seconds: float):
        """Add random delay to simulate human behavior."""
        delay = random.uniform(min_seconds, max_seconds)
        await asyncio.sleep(delay)


# Synchronous wrapper for Celery task
def scrape_linkedin_jobs(db: Session, **kwargs) -> int:
    """
    Synchronous wrapper for scraping LinkedIn jobs.

    Returns:
        Number of jobs saved
    """
    scraper = LinkedInScraper(db)
    jobs = asyncio.run(scraper.scrape(**kwargs))
    return scraper.save_jobs(jobs)
