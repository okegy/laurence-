# OmniFair AI - Quick Start Guide

## ✅ COMPLETED AUTOMATICALLY

I've successfully completed the following:

### 1. **Redis Installation & Startup** ✓
- Downloaded Redis for Windows (portable version)
- Extracted to: `d:\laurence project folder\redis\`
- **Redis is NOW RUNNING** on localhost:6379
- PID: Running in background

### 2. **PostgreSQL Verification** ✓
- PostgreSQL 18 is RUNNING on localhost:5432
- Installation path: `C:\Program Files\PostgreSQL\18\`
- Service status: Running

### 3. **Backend Configuration** ✓
- Created `backend/.env` with correct PostgreSQL and Redis URLs
- Updated `backend/alembic.ini` for local database
- Fixed `backend/requirements.txt` for Windows Python 3.12
- Added `psycopg2-binary` for PostgreSQL connectivity

### 4. **Setup Scripts Created** ✓
All automation scripts are ready:
- `setup_postgres_auto.bat` - Creates PostgreSQL user/database
- `setup_local.py` - Installs dependencies, runs migrations, seeds data
- `START_HERE.bat` - Master script (runs everything)
- `start_omnifair_local.bat` - Starts the complete system

---

## 🔄 ONE MANUAL STEP REQUIRED

PostgreSQL needs ONE piece of information from you: **your postgres user password**

This is the password you set when you installed PostgreSQL.

### To Complete Setup:

**Double-click:** `START_HERE.bat`

OR run in PowerShell:
```powershell
.\START_HERE.bat
```

You'll be prompted ONCE for the PostgreSQL password. After that, everything runs automatically:
1. Creates 'omnifair' user and database
2. Installs Python dependencies (backend)
3. Runs database migrations
4. Seeds demo data (users, drivers, deliveries)
5. Installs Node.js dependencies (frontend)
6. Creates startup scripts

---

## 🚀 AFTER SETUP COMPLETES

Start the system:
```powershell
.\start_omnifair_local.bat
```

This opens 4 console windows:
1. **Backend API** - http://localhost:8000
2. **Celery Worker** - Background task processing
3. **Celery Beat** - Scheduled tasks
4. **Frontend** - http://localhost:3000

### Access Points:
- **Frontend Dashboard:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Documentation:** http://localhost:8000/docs (Swagger UI)

### Demo Credentials:
```
Admin:      admin@omnifair.ai / admin123
Dispatcher: dispatcher@omnifair.ai / dispatch123
Driver:     john.driver@omnifair.ai / driver123
```

---

## 📋 ALTERNATIVE METHODS (if START_HERE.bat doesn't work)

### Method 1: GUI Tool
```powershell
python setup_pg_gui.py
```
A window opens → enter postgres password → click "Setup Database"

### Method 2: pgAdmin (No password needed)
1. Open pgAdmin 4
2. Right-click "Login/Group Roles" → Create → Login/Group Role
   - Name: `omnifair`
   - Password: `omnifair_password`
3. Right-click "Databases" → Create → Database
   - Name: `omnifair`
   - Owner: `omnifair`
4. Then run: `python setup_local.py`

### Method 3: Command Line (if psql is in PATH)
```powershell
$env:PGPASSWORD='<your-postgres-password>'
psql -U postgres -c "CREATE USER omnifair WITH PASSWORD 'omnifair_password';"
psql -U postgres -c "CREATE DATABASE omnifair OWNER omnifair;"
python setup_local.py
```

---

## 🧪 SMOKE TESTS (after system starts)

### 1. Health Check
```powershell
curl http://localhost:8000/health
```
Expected: `{"status":"ok"}`

### 2. API Documentation
Open: http://localhost:8000/docs
Should show Swagger UI with all endpoints

### 3. Login Test
```powershell
curl -X POST http://localhost:8000/api/v1/auth/login `
  -H "Content-Type: application/json" `
  -d '{"username":"admin@omnifair.ai","password":"admin123"}'
```
Expected: `{"access_token":"...", "token_type":"bearer"}`

### 4. Frontend
Open: http://localhost:3000
Should show OmniFair dashboard

---

## 📂 PROJECT STRUCTURE

```
d:\laurence project folder\
├── redis\                      # Redis server (running)
├── backend\
│   ├── app\                    # FastAPI application
│   ├── venv\                   # Python virtual environment (created by setup)
│   ├── .env                    # Environment configuration ✓
│   ├── requirements.txt        # Python dependencies ✓
│   └── alembic.ini             # Database migrations config ✓
├── frontend\
│   ├── src\                    # Next.js application
│   └── package.json            # Node.js dependencies
├── START_HERE.bat              # 👈 RUN THIS FIRST
├── start_omnifair_local.bat    # 👈 RUN THIS TO START SYSTEM
└── setup_local.py              # Main setup script
```

---

## ⚙️ WHAT SETUP_LOCAL.PY DOES

When you run `START_HERE.bat`, it eventually calls `setup_local.py`, which:

1. **Verifies services** (PostgreSQL & Redis reachable)
2. **Creates backend venv** in `backend/venv/`
3. **Installs Python packages** from `backend/requirements.txt`
4. **Runs Alembic migrations** (creates database tables)
5. **Seeds data**:
   - 3 users (admin, dispatcher, driver)
   - 5 drivers (John, Maria, Ahmed, Sarah, Chen)
   - 10 sample deliveries
   - Sample routes and assignments
6. **Installs Node.js packages** (`npm install` in frontend/)
7. **Creates startup scripts**:
   - `start_backend.bat`
   - `start_celery.bat`
   - `start_celery_beat.bat`
   - `start_frontend.bat`
   - `start_omnifair_local.bat` (master)

---

## 🔧 CONFIGURATION

### Database Connection
```
Host:     localhost
Port:     5432
Database: omnifair
User:     omnifair
Password: omnifair_password
```

Configured in: `backend/.env`
```env
DATABASE_URL=postgresql://omnifair:omnifair_password@localhost:5432/omnifair
```

### Redis Connection
```
Host:     localhost
Port:     6379
```

Configured in: `backend/.env`
```env
REDIS_URL=redis://localhost:6379
```

---

## 📝 REMAINING WORK (after system runs)

Once the system is running, these enhancements are recommended:

### 1. **Fairness Memory Engine**
- Implement 7-day rolling statistics from database
- Track: avg difficulty, L4 count, workload score, fatigue
- Remove placeholder constants

### 2. **Dispatch Optimizer**
- Upgrade from scoring to batch assignment (Hungarian algorithm)
- Optimize: distance + fairness penalty + fatigue
- Add constraints: availability, vehicle compatibility

### 3. **Explainability**
- Standardize explanation JSON structure
- Include: reasons[], fairness_score, difficulty_breakdown, confidence

### 4. **Audit & Bias Detection**
- Log all decisions with full inputs/outputs
- Detect repeated extreme assignments
- Admin endpoints for audit trail and fairness reports

### 5. **Frontend Wiring**
- Driver dashboard with routes and pay breakdown
- Route detail with "why this route" explanation
- Admin fairness heatmap and audit log UI

### 6. **ML Training**
- Need 100-5000 historical deliveries for meaningful ML
- ML must respect fairness constraints (cannot override)
- XGBoost + SHAP for explainability

---

## 🆘 TROUBLESHOOTING

### "Redis connection refused"
```powershell
# Start Redis manually
Start-Process redis\redis-server.exe redis\redis.windows.conf
```

### "PostgreSQL connection refused"
Check if service is running:
```powershell
Get-Service postgresql*
```
If stopped: Start from Services app or PostgreSQL menu

### "psycopg2 module not found"
```powershell
pip install psycopg2-binary
```

### "Module not found" errors in backend
```powershell
cd backend
.\venv\Scripts\activate
pip install -r requirements.txt
```

### "npm command not found"
Install Node.js: https://nodejs.org/ (LTS version)

---

## ✨ SUMMARY

**What's Ready:**
- ✅ Redis running (port 6379)
- ✅ PostgreSQL running (port 5432)
- ✅ Configuration files updated
- ✅ All setup scripts created

**What You Need to Do:**
1. **Run `START_HERE.bat`**
2. Enter your PostgreSQL password when prompted
3. Wait for setup to complete (~2-5 minutes)
4. **Run `start_omnifair_local.bat`**
5. Open http://localhost:3000

That's it! 🎉
