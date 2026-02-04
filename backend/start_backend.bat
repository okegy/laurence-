@echo off
echo Starting OmniFair AI Backend...
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies if needed
if not exist "venv\Lib\site-packages\fastapi" (
    echo Installing dependencies...
    pip install -r requirements.txt
)

REM Check for .env file
if not exist ".env" (
    echo WARNING: .env file not found!
    echo Please create .env file with your Supabase credentials
    echo.
    pause
)

REM Start the server
echo Starting FastAPI server...
echo.
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

pause

