@echo off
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
