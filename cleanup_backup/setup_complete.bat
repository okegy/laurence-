@echo off
echo ================================================================
echo OmniFair AI - Complete Local Setup
echo ================================================================
echo.
echo This script will:
echo   1. Setup PostgreSQL (create 'omnifair' user and database)
echo   2. Verify Redis is running
echo   3. Install Python dependencies
echo   4. Run database migrations
echo   5. Seed initial data
echo   6. Create startup scripts
echo.
echo PREREQUISITES:
echo   - PostgreSQL running on localhost:5432
echo   - Redis running on localhost:6379
echo.
pause
echo.

REM Check if Redis is running
echo Checking Redis...
netstat -ano | findstr :6379 >nul
if %errorlevel% equ 0 (
    echo [OK] Redis is running on port 6379
) else (
    echo [ERROR] Redis is NOT running on port 6379!
    echo Please start Redis and run this script again.
    pause
    exit /b 1
)
echo.

REM Check if PostgreSQL is running
echo Checking PostgreSQL...
netstat -ano | findstr :5432 >nul
if %errorlevel% equ 0 (
    echo [OK] PostgreSQL is running on port 5432
) else (
    echo [ERROR] PostgreSQL is NOT running on port 5432!
    echo Please start PostgreSQL and run this script again.
    pause
    exit /b 1
)
echo.

REM Setup PostgreSQL database
echo ================================================================
echo PostgreSQL Database Setup
echo ================================================================
echo.
echo A GUI window will open to enter your PostgreSQL password.
echo Please enter the superuser (postgres) password.
echo.
echo If the GUI doesn't open, you can manually run:
echo   python setup_pg_gui.py
echo.
echo Or manually create the database using pgAdmin:
echo   1. Create user 'omnifair' with password 'omnifair_password'
echo   2. Create database 'omnifair' owned by 'omnifair'
echo.
echo Press Ctrl+C to skip database setup if already done
pause

REM Try to run GUI setup
python -c "import tkinter" 2>nul
if %errorlevel% equ 0 (
    python setup_pg_gui.py
) else (
    echo.
    echo [WARNING] tkinter not available, trying psycopg2 installation...
    pip install psycopg2-binary
    python setup_pg_gui.py
)

REM Verify omnifair database exists
echo.
echo Verifying database setup...
python verify_postgres.py
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Could not verify database setup.
    echo Please ensure 'omnifair' user and database exist.
    echo.
    echo Manual setup instructions:
    echo   1. Open pgAdmin or connect to PostgreSQL
    echo   2. Run: CREATE USER omnifair WITH PASSWORD 'omnifair_password';
    echo   3. Run: CREATE DATABASE omnifair OWNER omnifair;
    echo   4. Run: GRANT ALL PRIVILEGES ON DATABASE omnifair TO omnifair;
    echo.
    echo Then run: python setup_local.py
    pause
    exit /b 1
)

echo.
echo [OK] Database setup complete!
echo.

REM Run main setup
echo ================================================================
echo Running setup_local.py...
echo ================================================================
python setup_local.py
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Setup failed!
    pause
    exit /b 1
)

echo.
echo ================================================================
echo Setup Complete!
echo ================================================================
echo.
echo To start OmniFair AI, run:
echo   start_omnifair_local.bat
echo.
echo Or start components individually:
echo   start_backend.bat
echo   start_celery.bat
echo   start_frontend.bat
echo.
pause
