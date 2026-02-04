# 🚀 Starting OmniFair AI Servers

## ✅ Servers Started!

I've started both servers in separate PowerShell windows for you.

### Backend Server
- **Window**: New PowerShell window (start_backend.ps1)
- **URL**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### Frontend Server
- **Window**: New PowerShell window (start_frontend.ps1)
- **URL**: http://localhost:3000
- **Status**: Starting...

---

## 📋 What to Do Now

1. **Wait for servers to start** (10-15 seconds)
2. **Check the PowerShell windows** - You should see:
   - Backend: "Uvicorn running on http://0.0.0.0:8000"
   - Frontend: "Ready on http://localhost:3000"

3. **Open your browser** and go to:
   - **Frontend**: http://localhost:3000
   - **API Docs**: http://localhost:8000/docs

4. **Test the system**:
   - Login with demo credentials
   - Create a delivery
   - View dashboard
   - Test all features

---

## 🔑 Demo Credentials

```
Admin:      admin@omnifair.ai / admin123
Dispatcher: dispatcher@omnifair.ai / dispatch123
Driver:     driver@omnifair.ai / driver123
```

---

## 🧪 Quick Test

Once servers are running, test the backend:

```powershell
# Test health endpoint
Invoke-WebRequest -Uri "http://localhost:8000/health"

# Test API docs
Start-Process "http://localhost:8000/docs"
```

---

## ⚠️ If Servers Don't Start

1. **Check the PowerShell windows** for error messages
2. **Verify .env file** exists in `backend/` directory
3. **Check if ports are available**:
   - Port 8000 (backend)
   - Port 3000 (frontend)
4. **Install dependencies** if needed:
   - Backend: `cd backend; pip install -r requirements.txt`
   - Frontend: `cd frontend; npm install`

---

## 🛑 To Stop Servers

Press `Ctrl+C` in each PowerShell window, or close the windows.

---

**Status**: Servers are starting in separate windows! 🚀

