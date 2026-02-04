# OmniFair AI - Quick Start Guide (After Fixes)

## ✅ Issues Resolved

1. ✅ **Database Initialization** - Now uses Supabase directly
2. ✅ **Login Functionality** - Authentication service properly integrated
3. ✅ **Dependency Injection** - No more SQLAlchemy ORM dependencies

---

## 🚀 Quick Start

### Step 1: Verify Environment Configuration

**Backend (.env file location: `d:\laurence project folder\backend\.env`)**
```dotenv
SUPABASE_URL=https://cdtyrfizkdpotwtmpyhr.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
SUPABASE_SERVICE_ROLE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
JWT_SECRET_KEY=change-me-in-production
```

**Frontend (.env.local location: `d:\laurence project folder\frontend\.env.local`)**
```dotenv
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Step 2: Install Dependencies (if needed)

```bash
# Backend dependencies
cd "d:\laurence project folder\backend"
pip install -r requirements.txt

# Frontend dependencies
cd "d:\laurence project folder\frontend"
npm install
```

### Step 3: Run Tests

**Test database and login functionality:**
```bash
cd "d:\laurence project folder"
python test_database_login.py
```

Expected output:
```
✓ Supabase Connection - PASSED
✓ Database Initialization - PASSED
✓ Authentication Service - PASSED
✓ Login Endpoint - PASSED
```

### Step 4: Start Backend

```bash
cd "d:\laurence project folder\backend"
python -m uvicorn app.main:app --reload --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

### Step 5: Start Frontend

```bash
cd "d:\laurence project folder\frontend"
npm run dev
```

You should see:
```
> next dev
> Local:        http://localhost:3000
```

### Step 6: Test Login

**Via Browser:**
1. Navigate to http://localhost:3000
2. Click "Sign In"
3. Use credentials:
   - Email: `admin@omnifair.com`
   - Password: `admin123`

**Via API (cURL):**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@omnifair.com&password=admin123"
```

Expected response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

---

## 📋 Available Test Credentials

| Role | Email | Password | Purpose |
|------|-------|----------|---------|
| Admin | admin@omnifair.com | admin123 | Full system access |
| Dispatcher | dispatcher@omnifair.ai | dispatch123 | Dispatch operations |
| Driver | driver@omnifair.ai | driver123 | Driver operations |

---

## 🔍 API Endpoints

### Authentication
- **POST** `/api/v1/auth/login` - Login with email/password
- **POST** `/api/v1/auth/register` - Create new user account
- **GET** `/api/v1/auth/me` - Get current user info

### Users
- **GET** `/api/v1/users` - List all users (admin only)
- **POST** `/api/v1/users` - Create new user (admin only)
- **GET** `/api/v1/users/me` - Get current user
- **PUT** `/api/v1/users/me` - Update current user
- **GET** `/api/v1/users/{user_id}` - Get specific user

### Other Endpoints
See `/api/v1/docs` (Swagger UI) for complete API documentation

---

## 🛠️ Troubleshooting

### Issue: Backend won't start with "SUPABASE_URL and SUPABASE_KEY must be set"

**Solution:**
1. Check that `backend\.env` file exists
2. Verify Supabase credentials are valid
3. Make sure .env is in the correct location

### Issue: Login returns "Incorrect email or password"

**Solution:**
1. Verify credentials are correct
2. Check if admin user was created (see init logs)
3. Use API test: `curl http://localhost:8000/docs`

### Issue: "Could not validate credentials" with Bearer token

**Solution:**
1. Ensure JWT_SECRET_KEY is set in .env
2. Use token immediately (tokens expire after 8 days)
3. Check Authorization header format: `Bearer <token>`

### Issue: Frontend can't connect to backend

**Solution:**
1. Verify backend is running on port 8000
2. Check NEXT_PUBLIC_API_URL in frontend/.env.local
3. Ensure CORS is enabled (FastAPI middleware)

---

## 📊 System Health Check

### Backend Health
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status": "healthy"}
```

### API Documentation
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Database Connection
```bash
# Backend logs should show:
# ✓ Database connection verified
# ✓ Superuser already exists or was created
```

---

## 🧪 Running Individual Tests

### Test Supabase Connection
```python
from app.db.supabase_client import SupabaseClient
supabase = SupabaseClient()
print("✓ Connected")
```

### Test Authentication
```python
from app.services.auth_service import auth_service
user = auth_service.authenticate_user("admin@omnifair.com", "admin123")
print(f"✓ Authenticated: {user}")
```

### Test JWT Token Generation
```python
from app.core.security import create_access_token
token = create_access_token(1)
print(f"✓ Token generated: {token[:50]}...")
```

---

## 📝 Log Files

- **Backend logs** - Console output when running `uvicorn app.main:app`
- **Frontend logs** - Browser console (F12 in Chrome/Firefox)
- **Database logs** - Supabase dashboard (https://app.supabase.com)

---

## 🔐 Security Notes

⚠️ **Before Production Deployment:**
1. Change JWT_SECRET_KEY in .env to a strong random value
2. Remove demo credentials or change passwords
3. Set BACKEND_CORS_ORIGINS appropriately
4. Use HTTPS instead of HTTP
5. Enable rate limiting
6. Set up API key management

---

## 📞 Support

### Key Files for Reference
- [DATABASE_LOGIN_FIX.md](DATABASE_LOGIN_FIX.md) - Detailed fix explanation
- [FINAL_STATUS.md](FINAL_STATUS.md) - Project completion status
- [API Documentation](http://localhost:8000/docs) - Interactive API docs

### Quick Commands

```bash
# Start everything
START_SERVERS.bat  (or run backend & frontend separately)

# Run tests
python test_database_login.py

# Check backend health
curl http://localhost:8000/health

# Check API docs
open http://localhost:8000/docs
```

---

## ✨ Next Steps

1. ✅ Backend running on port 8000
2. ✅ Login working with JWT tokens
3. ✅ Database connected to Supabase
4. 📋 Frontend fully integrated
5. 📋 Run full integration tests
6. 📋 Deploy to production

---

**Last Updated:** February 4, 2026
**Status:** ✅ Database & Login Issues RESOLVED
