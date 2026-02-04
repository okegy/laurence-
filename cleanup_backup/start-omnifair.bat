@echo off
echo 🚀 Starting OmniFair AI - Fairness-Aware Delivery Dispatch System
echo.
echo This will start the complete system with:
echo - PostgreSQL Database
echo - Redis Cache  
echo - FastAPI Backend with ML
echo - Celery Background Workers
echo - Next.js Frontend
echo.

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not running. Please start Docker Desktop first.
    pause
    exit /b 1
)

echo ✅ Docker is running
echo.

REM Check if .env file exists
if not exist .env (
    echo 📝 Creating .env file from template...
    copy .env.example .env
    echo.
    echo ⚠️  Please edit .env file with your API keys for full functionality:
    echo    - HERE_API_KEY for traffic data
    echo    - OPENWEATHER_API_KEY for weather data  
    echo    - MAPBOX_TOKEN for frontend maps
    echo.
    echo 💡 The system will work in demo mode without these keys.
    echo.
)

echo 🐳 Starting Docker containers...
docker-compose up -d

echo.
echo ⏳ Waiting for services to be ready...
timeout /t 30 /nobreak >nul

echo.
echo 🧪 Running system tests...
docker-compose exec backend python test_system.py

echo.
echo 🎯 OmniFair AI is now running!
echo.
echo 📱 Access Points:
echo    Frontend:     http://localhost:3000
echo    Backend API:  http://localhost:8000  
echo    API Docs:     http://localhost:8000/docs
echo.
echo 🔑 Demo Credentials:
echo    Admin:        admin@omnifair.ai / admin123
echo    Dispatcher:   dispatcher@omnifair.ai / dispatch123
echo    Driver:       driver@omnifair.ai / driver123
echo.
echo 📊 To view logs: docker-compose logs -f
echo 🛑 To stop:     docker-compose down
echo.
pause