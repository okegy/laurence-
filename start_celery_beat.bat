@echo off
echo Starting Celery Beat...
cd backend
venv\Scripts\python.exe -m celery -A app.celery_app beat --loglevel=info
