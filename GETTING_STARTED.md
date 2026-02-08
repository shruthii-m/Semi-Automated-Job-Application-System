# Getting Started Guide

Follow these steps to get your job application system up and running.

## Prerequisites Checklist

- [ ] Python 3.10 or higher installed
- [ ] Node.js 18 or higher installed
- [ ] Docker installed (recommended) OR PostgreSQL + Redis installed manually
- [ ] 8GB+ RAM available
- [ ] Internet connection for package downloads

## Step-by-Step Setup

### 1. Quick Setup (Recommended)

```bash
cd /media/drive/M@hii/WSU/Shruthi/auto-job-applier
./setup.sh
```

This script will:
- ✅ Check prerequisites
- ✅ Start PostgreSQL and Redis containers
- ✅ Create Python virtual environment
- ✅ Install all dependencies
- ✅ Initialize database
- ✅ Parse your resume

**Estimated time:** 5-10 minutes

### 2. Configure Your Profile

Edit `backend/.env` with your information:

```bash
cd backend
nano .env  # or use your preferred editor
```

Update these fields:
- `USER_EMAIL` - Your email address
- `USER_PHONE` - Your phone number
- `USER_LOCATION` - Your location (e.g., "Seattle, WA")
- `USER_LINKEDIN_URL` - Your LinkedIn profile URL
- `USER_GITHUB_URL` - Your GitHub profile URL
- `PREFERRED_JOB_TITLES` - Job titles you're looking for
- `PREFERRED_LOCATIONS` - Locations you're open to
- `MIN_SALARY` / `MAX_SALARY` - Your target salary range

### 3. Start the Application

Open **4 terminal windows** and run:

#### Terminal 1: Backend API
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```
Wait for: "Application startup complete"

#### Terminal 2: Celery Worker
```bash
cd backend
source venv/bin/activate
celery -A app.tasks.celery_app worker --loglevel=info
```
Wait for: "ready"

#### Terminal 3: Celery Beat (Scheduler)
```bash
cd backend
source venv/bin/activate
celery -A app.tasks.celery_app beat --loglevel=info
```
Wait for: "beat: Starting..."

#### Terminal 4: Frontend
```bash
cd frontend
npm run dev
```
Wait for: "Local: http://localhost:5173/"

### 4. Verify Everything Works

1. **Open browser:** http://localhost:5173
   - You should see the Dashboard

2. **Check API:** http://localhost:8000/docs
   - You should see the API documentation

3. **Check database:**
   ```bash
   docker exec -it job-tracker-postgres psql -U jobuser -d job_tracker -c "SELECT COUNT(*) FROM users;"
   ```
   Should return: 1 (your user)

4. **Check Redis:**
   ```bash
   docker exec -it job-tracker-redis redis-cli ping
   ```
   Should return: PONG

### 5. Test LinkedIn Scraping (Optional)

```bash
cd backend
source venv/bin/activate
python -c "from app.scrapers.linkedin_scraper import scrape_linkedin_jobs; from app.database import SessionLocal; db = SessionLocal(); print(f'Testing scraper...'); result = scrape_linkedin_jobs(db, search_query='backend engineer', location='Seattle', max_jobs=5); print(f'Saved {result} jobs')"
```

**Note:** This requires LinkedIn login. For now, it will prompt you to log in manually.

## First Steps After Setup

### 1. Parse Your Resume
```bash
cd backend
source venv/bin/activate
python scripts/parse_resume.py "../Shruthi Resume.pdf"
```

This extracts your skills automatically. Check the output to verify skills were found.

### 2. Set Up LinkedIn Session (Coming in Phase 3)
For now, LinkedIn scraping requires manual login. Browser automation will be added in Phase 3.

### 3. Wait for Jobs to Scrape
Jobs are scraped daily at:
- 2:00 AM - LinkedIn
- 2:30 AM - Indeed (coming in Phase 2)
- 3:00 AM - Greenhouse (coming in Phase 4)
- 3:30 AM - Lever (coming in Phase 4)
- 4:00 AM - Matching engine (coming in Phase 2)

Or manually trigger scraping:
```bash
cd backend
source venv/bin/activate
# Trigger LinkedIn scrape
celery -A app.tasks.celery_app call app.tasks.scraping_tasks.scrape_linkedin_task
```

### 4. Review Jobs in UI
Once jobs are scraped:
1. Open http://localhost:5173/review
2. Review matched jobs
3. Approve or reject each job
4. Apply to approved jobs (automation coming in Phase 3)

## Troubleshooting

### "Database connection failed"
```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# If not running, start it
docker start job-tracker-postgres

# Check logs
docker logs job-tracker-postgres
```

### "Redis connection failed"
```bash
# Check if Redis is running
docker ps | grep redis

# If not running, start it
docker start job-tracker-redis
```

### "Module not found" errors
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

### "Port already in use"
```bash
# Check what's using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>
```

### Frontend won't start
```bash
cd frontend
rm -rf node_modules
npm install
npm run dev
```

### Resume parsing failed
- Ensure your resume is a PDF file
- Try re-exporting your resume as PDF
- Check file permissions

## What's Implemented (Phase 1)

✅ **Backend Infrastructure**
- PostgreSQL database with complete schema
- FastAPI REST API with 12+ endpoints
- Celery background tasks with scheduling
- Redis rate limiting

✅ **Job Scraping**
- LinkedIn scraper (basic implementation)
- Rate limiting and anti-detection
- Job data extraction and storage

✅ **Resume Processing**
- PDF parsing
- Skill extraction (40+ common tech skills)
- Experience level detection

✅ **Frontend UI**
- Dashboard with statistics
- Review Queue for job approval
- Applications list
- Profile management
- Responsive Material-UI design

## What's Coming Next

🚧 **Phase 2** (Weeks 3-4)
- Matching engine with 5-factor scoring
- Job ranking algorithm
- Match explanations

🚧 **Phase 3** (Weeks 5-6)
- LinkedIn Easy Apply automation
- Browser automation with Playwright
- Application tracking

🚧 **Phase 4** (Weeks 7-8)
- Indeed Quick Apply
- Greenhouse/Lever automation
- Company career pages

🚧 **Phase 5** (Weeks 9-10)
- Analytics dashboard
- Email parsing
- Mobile support
- Production hardening

## Getting Help

1. Check the README.md for detailed documentation
2. Review API docs: http://localhost:8000/docs
3. Check logs in each terminal window
4. Look for error messages in browser console (F12)

## Important Notes

- **LinkedIn Rate Limits:** Start with 25 jobs/day and increase gradually
- **Resume Privacy:** Your resume is stored locally, never shared
- **Session Security:** LinkedIn cookies are encrypted (AES-256)
- **Manual Review:** You approve every application before it's submitted
- **Ethical Scraping:** Respects platform rate limits and terms of service

## Next Actions

1. ✅ Run `./setup.sh`
2. ✅ Edit `backend/.env` with your info
3. ✅ Start all 4 terminals
4. ✅ Open http://localhost:5173
5. ✅ Parse your resume
6. ⏳ Wait for jobs to scrape (or trigger manually)
7. ⏳ Review jobs in Review Queue
8. ⏳ Implement Phase 2 (matching engine)

---

**Ready to start?** Run `./setup.sh` and follow the prompts!
