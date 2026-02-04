"""
Local setup script for OmniFair AI without Docker
Sets up local PostgreSQL + Redis and runs the complete system
"""

import os
import sys
import subprocess
from pathlib import Path
import socket

def create_env_file():
    """Create a local .env file with PostgreSQL + Redis configuration"""
    print("Creating .env for local PostgreSQL + Redis...")

    env_path = Path("backend/.env")
    if env_path.exists():
        print("backend/.env already exists (leaving unchanged)")
        return

    env_content = """# OmniFair AI (Local)
# Database
DATABASE_URL=postgresql://omnifair:omnifair_password@localhost:5432/omnifair

# Redis
REDIS_URL=redis://localhost:6379

# Security
JWT_SECRET_KEY=change-me-in-production

# External APIs (optional)
HERE_API_KEY=
OPENWEATHER_API_KEY=
"""

    env_path.write_text(env_content, encoding="utf-8")
    print("Created backend/.env")


def print_prerequisites():
    print("Prerequisites (must already be running locally):")
    print("  - PostgreSQL on localhost:5432")
    print("  - Redis on localhost:6379")
    print("  - Node.js 18+ and npm")
    print("  - Python 3.11+")


def _check_tcp_port(host: str, port: int, timeout_seconds: float = 1.5) -> bool:
    """Return True if TCP port is reachable."""
    try:
        with socket.create_connection((host, port), timeout=timeout_seconds):
            return True
    except OSError:
        return False


def verify_local_services():
    """Verify PostgreSQL and Redis are reachable before running migrations."""
    print("Checking local services...")

    pg_ok = _check_tcp_port("localhost", 5432)
    redis_ok = _check_tcp_port("localhost", 6379)

    if not pg_ok:
        print("ERROR: PostgreSQL is not reachable on localhost:5432")
        print("Start PostgreSQL locally, then re-run: python setup_local.py")
        print("If PostgreSQL is running on a different port/host, update backend/.env DATABASE_URL")
        raise RuntimeError("PostgreSQL not reachable")

    if not redis_ok:
        print("ERROR: Redis is not reachable on localhost:6379")
        print("Start Redis locally, then re-run: python setup_local.py")
        print("If Redis is running on a different port/host, update backend/.env REDIS_URL")
        raise RuntimeError("Redis not reachable")

    print("Local services look reachable (PostgreSQL, Redis)")


def install_backend_dependencies():
    """Install backend Python dependencies"""
    print("Installing backend dependencies...")
    
    os.chdir("backend")
    
    # Create virtual environment if it doesn't exist
    if not os.path.exists("venv"):
        subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
    
    # Activate virtual environment and install dependencies
    if os.name == 'nt':  # Windows
        pip_path = "venv\\Scripts\\pip.exe"
        python_path = "venv\\Scripts\\python.exe"
    else:  # Unix/Linux/Mac
        pip_path = "venv/bin/pip"
        python_path = "venv/bin/python"
    
    # Upgrade pip
    subprocess.run([python_path, "-m", "pip", "install", "--upgrade", "pip"], check=True)

    # Ensure build tooling exists (required for some wheels / pyproject builds)
    subprocess.run([python_path, "-m", "pip", "install", "--upgrade", "setuptools", "wheel"], check=True)
    
    # Install requirements
    subprocess.run([pip_path, "install", "-r", "requirements.txt"], check=True)
    
    os.chdir("..")
    print("Backend dependencies installed")
    return python_path


def setup_database_schema(python_path):
    """Setup database schema and seed data"""
    print("Setting up database schema...")
    
    os.chdir("backend")
    
    # Run Alembic migrations
    try:
        subprocess.run([python_path, "-m", "alembic", "upgrade", "head"], check=True)
    except subprocess.CalledProcessError:
        print("Alembic migration failed, creating tables directly...")
        # Create tables directly using SQLAlchemy
        subprocess.run([python_path, "-c", """
from app.db.database import engine
from app.db.base import Base
Base.metadata.create_all(bind=engine)
print('Tables created successfully')
"""], check=True)
    
    # Seed database
    subprocess.run([python_path, "-c", "from app.db.init_db import init_db; init_db()"], check=True)
    
    os.chdir("..")
    print("Database schema and seed data ready")


def install_frontend_dependencies():
    """Install frontend Node.js dependencies"""
    print("Installing frontend dependencies...")
    
    os.chdir("frontend")
    
    # Install npm dependencies
    subprocess.run(["npm", "install"], check=True)
    
    os.chdir("..")
    print("Frontend dependencies installed")


def create_startup_scripts():
    """Create startup scripts for the system"""
    print("Creating startup scripts...")
    
    # Windows startup script
    with open("start_backend.bat", "w") as f:
        f.write("""@echo off
echo Starting OmniFair AI Backend...
cd backend
venv\\Scripts\\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
""")
    
    # Windows Celery script
    with open("start_celery.bat", "w") as f:
        f.write("""@echo off
echo Starting Celery Worker...
cd backend
venv\\Scripts\\python.exe -m celery -A app.celery_app worker --loglevel=info --pool=solo
""")

    # Windows Celery Beat script
    with open("start_celery_beat.bat", "w") as f:
        f.write("""@echo off
echo Starting Celery Beat...
cd backend
venv\\Scripts\\python.exe -m celery -A app.celery_app beat --loglevel=info
""")
    
    # Windows frontend script
    with open("start_frontend.bat", "w") as f:
        f.write("""@echo off
echo Starting Frontend...
cd frontend
npm run dev
""")
    
    # Master startup script
    with open("start_omnifair_local.bat", "w") as f:
        f.write("""@echo off
echo Starting OmniFair AI - Complete System
echo.
echo IMPORTANT: Ensure PostgreSQL (localhost:5432) and Redis (localhost:6379) are running before continuing.
echo.
echo Starting backend server...
start "OmniFair Backend" cmd /k start_backend.bat
timeout /t 5 /nobreak >nul

echo Starting Celery worker...
start "OmniFair Celery" cmd /k start_celery.bat
timeout /t 3 /nobreak >nul

echo Starting Celery beat...
start "OmniFair Celery Beat" cmd /k start_celery_beat.bat
timeout /t 2 /nobreak >nul

echo Starting frontend...
start "OmniFair Frontend" cmd /k start_frontend.bat

echo.
echo OmniFair AI is starting up!
echo.
echo Access Points:
echo    Frontend:     http://localhost:3000
echo    Backend API:  http://localhost:8000
echo    API Docs:     http://localhost:8000/docs
echo.
echo Demo Credentials:
echo    Admin:        admin@omnifair.ai / admin123
echo    Dispatcher:   dispatcher@omnifair.ai / dispatch123
echo    Driver:       driver@omnifair.ai / driver123
echo.
pause
""")
    
    print("Startup scripts created")


def main():
    """Main setup function"""
    print("OmniFair AI - Local Setup (No Docker)")
    print("=" * 50)
    
    try:
        print_prerequisites()

        # Create local environment file
        create_env_file()

        # Verify PostgreSQL/Redis are reachable before proceeding
        verify_local_services()
        
        # Install backend dependencies
        python_path = install_backend_dependencies()
        
        # Setup database schema
        setup_database_schema(python_path)
        
        # Install frontend dependencies
        install_frontend_dependencies()
        
        # Create startup scripts
        create_startup_scripts()
        
        print("=" * 50)
        print("Setup Complete!")
        print()
        print("To start OmniFair AI:")
        print("  Windows: start_omnifair_local.bat")
        print("  Or manually:")
        print("    1. start_backend.bat")
        print("    2. start_celery.bat") 
        print("    3. start_frontend.bat")
        print()
        print("Access URLs:")
        print("  Frontend: http://localhost:3000")
        print("  Backend:  http://localhost:8000")
        print("  API Docs: http://localhost:8000/docs")
        
    except Exception as e:
        print(f"Setup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()