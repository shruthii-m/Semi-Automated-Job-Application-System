#!/bin/bash

echo "======================================"
echo "Job Application Tracker - Quick Setup"
echo "======================================"
echo ""

# Check prerequisites
echo "Checking prerequisites..."

if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.10+"
    exit 1
fi
echo "✅ Python found: $(python3 --version)"

if ! command -v node &> /dev/null; then
    echo "❌ Node.js not found. Please install Node.js 18+"
    exit 1
fi
echo "✅ Node.js found: $(node --version)"

if ! command -v docker &> /dev/null; then
    echo "⚠️  Docker not found. You'll need to install PostgreSQL and Redis manually."
else
    echo "✅ Docker found"
fi

echo ""
echo "======================================"
echo "Step 1: Starting Database Services"
echo "======================================"

if command -v docker &> /dev/null; then
    # Check if containers already exist
    if docker ps -a | grep -q job-tracker-postgres; then
        echo "PostgreSQL container already exists. Starting it..."
        docker start job-tracker-postgres
    else
        echo "Creating PostgreSQL container..."
        docker run -d --name job-tracker-postgres \
          -e POSTGRES_DB=job_tracker \
          -e POSTGRES_USER=jobuser \
          -e POSTGRES_PASSWORD=jobpass \
          -p 5432:5432 postgres:15
    fi

    if docker ps -a | grep -q job-tracker-redis; then
        echo "Redis container already exists. Starting it..."
        docker start job-tracker-redis
    else
        echo "Creating Redis container..."
        docker run -d --name job-tracker-redis -p 6379:6379 redis:7
    fi

    echo "✅ Database services started"
else
    echo "⚠️  Please start PostgreSQL and Redis manually"
fi

echo ""
echo "======================================"
echo "Step 2: Backend Setup"
echo "======================================"

cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Install Playwright browsers
echo "Installing Playwright browsers..."
playwright install chromium --with-deps > /dev/null 2>&1

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit backend/.env with your settings"
fi

# Wait for PostgreSQL to be ready
echo "Waiting for PostgreSQL to be ready..."
sleep 5

# Initialize database
echo "Initializing database..."
python scripts/init_db.py

# Parse resume if exists
if [ -f "../Shruthi Resume.pdf" ]; then
    echo "Parsing resume..."
    python scripts/parse_resume.py "../Shruthi Resume.pdf"
else
    echo "⚠️  Resume not found. Please run: python scripts/parse_resume.py <resume_path>"
fi

cd ..

echo ""
echo "======================================"
echo "Step 3: Frontend Setup"
echo "======================================"

cd frontend

if [ ! -d "node_modules" ]; then
    echo "Installing Node.js dependencies..."
    npm install
else
    echo "✅ Node modules already installed"
fi

cd ..

echo ""
echo "======================================"
echo "Setup Complete!"
echo "======================================"
echo ""
echo "To start the application, run these commands in separate terminals:"
echo ""
echo "Terminal 1 (API Server):"
echo "  cd backend && source venv/bin/activate"
echo "  uvicorn app.main:app --reload --port 8000"
echo ""
echo "Terminal 2 (Celery Worker):"
echo "  cd backend && source venv/bin/activate"
echo "  celery -A app.tasks.celery_app worker --loglevel=info"
echo ""
echo "Terminal 3 (Celery Beat):"
echo "  cd backend && source venv/bin/activate"
echo "  celery -A app.tasks.celery_app beat --loglevel=info"
echo ""
echo "Terminal 4 (Frontend):"
echo "  cd frontend"
echo "  npm run dev"
echo ""
echo "Then open http://localhost:5173 in your browser"
echo ""
