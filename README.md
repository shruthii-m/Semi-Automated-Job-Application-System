# Semi-Automated Job Application System

A powerful system that automates job discovery, matching, and application submission across LinkedIn, Indeed, Greenhouse, Lever, and company career pages.

## Overview

This system helps you:
- **Automatically discover jobs** from multiple platforms daily
- **Match jobs to your profile** using a multi-factor algorithm (skills, experience, location, salary)
- **Review and approve** jobs in a clean web interface
- **Automate applications** via LinkedIn Easy Apply, Indeed Quick Apply, and ATS forms
- **Track all applications** automatically with no manual data entry

## Features

### ✅ Phase 1: Foundation (Implemented)
- PostgreSQL database with complete schema
- User profile management with skills and preferences
- Resume parser that extracts skills automatically
- LinkedIn job scraper with rate limiting
- Celery background tasks for scheduled scraping
- FastAPI backend with REST API
- React frontend with Material-UI

### 🚧 Phase 2-5: Coming Soon
- Matching engine to score jobs 0-100
- Indeed, Greenhouse, Lever scrapers
- Browser automation for Easy Apply
- Application tracking and analytics
- Email parsing for status updates

## Tech Stack

**Backend:**
- Python 3.10+
- FastAPI (REST API)
- SQLAlchemy (ORM)
- PostgreSQL (Database)
- Redis + Celery (Background tasks)
- Playwright (Browser automation)

**Frontend:**
- React 18
- TypeScript
- Material-UI
- Vite

## Prerequisites

- Python 3.10 or higher
- Node.js 18 or higher
- PostgreSQL 15 or higher
- Redis 7 or higher
- Docker (optional, recommended)

## Quick Start

### 1. Clone and Setup

```bash
cd auto-job-applier
```

### 2. Start Database and Redis (Docker)

```bash
# PostgreSQL
docker run -d --name job-tracker-postgres \
  -e POSTGRES_DB=job_tracker \
  -e POSTGRES_USER=jobuser \
  -e POSTGRES_PASSWORD=jobpass \
  -p 5432:5432 postgres:15

# Redis
docker run -d --name job-tracker-redis -p 6379:6379 redis:7
```

### 3. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Initialize database
python scripts/init_db.py

# Parse your resume (extracts skills automatically)
python scripts/parse_resume.py "../Shruthi Resume.pdf"
```

### 4. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### 5. Start Backend Services

Open 3 separate terminals:

```bash
# Terminal 1: API Server
cd backend && source venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Terminal 2: Celery Worker
cd backend && source venv/bin/activate
celery -A app.tasks.celery_app worker --loglevel=info

# Terminal 3: Celery Beat (Scheduler)
cd backend && source venv/bin/activate
celery -A app.tasks.celery_app beat --loglevel=info
```

### 6. Access the Application

- Frontend: http://localhost:5173
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Configuration

Edit `backend/.env`:

```bash
# Your Profile
USER_EMAIL=your.email@example.com
USER_PHONE=+1234567890
USER_LOCATION=Seattle, WA
USER_LINKEDIN_URL=https://linkedin.com/in/yourprofile
USER_GITHUB_URL=https://github.com/yourprofile

# Job Preferences
PREFERRED_JOB_TITLES=Backend Engineer,Software Engineer,Backend Developer
PREFERRED_LOCATIONS=Seattle,Remote
REMOTE_PREFERENCE=hybrid
MIN_SALARY=150000
MAX_SALARY=200000
REQUIRES_SPONSORSHIP=false

# Rate Limits (adjust if needed)
LINKEDIN_RATE_LIMIT=30
INDEED_RATE_LIMIT=60
GREENHOUSE_RATE_LIMIT=100
```

## Project Structure

```
auto-job-applier/
├── backend/
│   ├── app/
│   │   ├── api/              # REST API endpoints
│   │   │   ├── jobs.py       # Job matching endpoints
│   │   │   ├── applications.py
│   │   │   └── profile.py
│   │   ├── models/           # Database models
│   │   │   ├── user.py
│   │   │   ├── job.py
│   │   │   ├── matching.py
│   │   │   └── application.py
│   │   ├── services/         # Business logic
│   │   │   ├── resume_parser.py
│   │   │   └── matching_engine.py
│   │   ├── scrapers/         # Job scrapers
│   │   │   ├── linkedin_scraper.py
│   │   │   ├── indeed_scraper.py
│   │   │   ├── greenhouse_scraper.py
│   │   │   └── lever_scraper.py
│   │   ├── automation/       # Browser automation
│   │   │   ├── linkedin_applicator.py
│   │   │   └── browser_manager.py
│   │   ├── tasks/           # Celery tasks
│   │   │   ├── scraping_tasks.py
│   │   │   └── matching_tasks.py
│   │   └── utils/           # Utilities
│   │       ├── rate_limiter.py
│   │       ├── encryption.py
│   │       └── text_processing.py
│   ├── scripts/             # CLI scripts
│   │   ├── init_db.py
│   │   └── parse_resume.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── pages/           # React pages
│   │   │   ├── Dashboard.tsx
│   │   │   ├── ReviewQueue.tsx
│   │   │   ├── Applications.tsx
│   │   │   └── Profile.tsx
│   │   ├── components/      # Reusable components
│   │   │   ├── Navbar.tsx
│   │   │   └── JobCard.tsx
│   │   ├── services/        # API clients
│   │   │   ├── jobService.ts
│   │   │   └── applicationService.ts
│   │   └── App.tsx
│   └── package.json
└── README.md
```

## Usage

### Daily Workflow

1. **Automated Scraping** (runs at 2-4 AM daily via Celery Beat)
   - LinkedIn: 2:00 AM
   - Indeed: 2:30 AM
   - Greenhouse: 3:00 AM
   - Lever: 3:30 AM
   - Matching Engine: 4:00 AM

2. **Review Jobs** (your part)
   - Open Review Queue in browser
   - Review matched jobs sorted by score
   - Approve jobs you want to apply to
   - Reject jobs you're not interested in

3. **Apply** (automated, Phase 3+)
   - Click "Apply" on approved jobs
   - System fills and submits application
   - Application automatically tracked

### Manual Scraping (Testing)

```bash
# Scrape LinkedIn now
cd backend
python -m app.scrapers.linkedin_scraper

# Run matching engine
python -m app.services.matching_engine
```

## Database Schema

### Core Tables

- **users** - Your profile information
- **user_skills** - Skills extracted from resume
- **user_preferences** - Job search preferences
- **jobs** - Scraped job postings
- **job_skills** - Required skills for each job
- **job_matches** - Computed matches with scores
- **applications** - Submitted applications
- **platform_credentials** - Encrypted session cookies

## API Endpoints

### Jobs
- `GET /api/jobs/matched` - Get matched jobs sorted by score
- `GET /api/jobs/{id}` - Get job details
- `POST /api/jobs/{id}/approve` - Approve job for application
- `POST /api/jobs/{id}/reject` - Reject job
- `POST /api/jobs/{id}/apply` - Apply to job (triggers automation)

### Applications
- `GET /api/applications/` - List applications
- `GET /api/applications/stats` - Application statistics

### Profile
- `GET /api/profile/` - Get user profile
- `PUT /api/profile/preferences` - Update preferences
- `POST /api/profile/resume` - Upload and parse resume

## Matching Algorithm

Jobs are scored 0-100 based on:

- **Skills (40%)** - Required and preferred skills match
- **Experience (25%)** - Years of experience vs. job requirements
- **Location (15%)** - Location and remote work preferences
- **Salary (10%)** - Salary range alignment
- **Title (10%)** - Job title similarity

## Development

### Running Tests

```bash
cd backend
pytest
```

### Code Quality

```bash
# Format code
black .

# Lint code
ruff check .
```

### Database Migrations

```bash
# Create migration
alembic revision --autogenerate -m "description"

# Run migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Troubleshooting

### Database Connection Error
```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# Restart PostgreSQL
docker restart job-tracker-postgres
```

### Redis Connection Error
```bash
# Check if Redis is running
docker ps | grep redis

# Restart Redis
docker restart job-tracker-redis
```

### Celery Tasks Not Running
```bash
# Check Celery worker logs
celery -A app.tasks.celery_app inspect active

# Purge queue
celery -A app.tasks.celery_app purge
```

### Resume Parsing Failed
- Ensure resume is a PDF file
- Check that pdfplumber can read the PDF
- Try re-exporting PDF from original source

## Security

- Session cookies are encrypted (AES-256)
- Database credentials stored in environment variables
- Rate limiting prevents account blocks
- No passwords or tokens logged

## Rate Limits

Conservative defaults to avoid platform restrictions:
- LinkedIn: 30 requests/minute
- Indeed: 60 requests/minute
- Greenhouse/Lever: 100 requests/minute

## Roadmap

- [x] Phase 1: Foundation & LinkedIn Scraping
- [ ] Phase 2: Matching Engine & Review Queue
- [ ] Phase 3: LinkedIn Easy Apply Automation
- [ ] Phase 4: Indeed & ATS Automation
- [ ] Phase 5: Polish & Advanced Features

## Contributing

This is a personal project. Feel free to fork and customize for your needs.

## License

MIT License - See LICENSE file for details

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review logs in terminal windows
3. Check API documentation at http://localhost:8000/docs

---

**Note:** This system is designed to assist with job applications, not replace human judgment. Always review jobs before applying and customize applications as needed.
