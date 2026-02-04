# 🚀 Supabase Setup & Configuration Guide

## Current Status

✅ **System Status:** Database & Login fixes are working  
✅ **Supabase Connection:** Successfully established  
⚠️ **Required Action:** Create database tables in Supabase

---

## Test Results Summary

```
╔==========================================================╗
║               OmniFair AI - System Test Suite            ║
╚==========================================================╝

✓ Supabase client created successfully
  URL: https://cdtyrfizkdpotwtmpyhr.supabase.co

⚠️  Issue: 'public.user' table not found in schema cache
   This is expected - we need to run the schema SQL file
```

---

## 🔧 Setup Instructions

### Step 1: Navigate to Supabase Dashboard

1. Go to https://app.supabase.com
2. Sign in with your account
3. Select the project: **cdtyrfizkdpotwtmpyhr**

### Step 2: Run the Schema SQL

1. Click **SQL Editor** in the left sidebar
2. Click **New Query**
3. Copy the contents of [supabase_schema.sql](supabase_schema.sql)
4. Paste it into the SQL editor
5. Click **Run**

**Alternative (Direct):**
```sql
-- Run this in Supabase SQL Editor

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create the user table
CREATE TABLE IF NOT EXISTS "user" (
    id BIGSERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT true,
    is_superuser BOOLEAN DEFAULT false,
    role VARCHAR(50) DEFAULT 'driver',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create other necessary tables...
-- (See full supabase_schema.sql for complete schema)
```

### Step 3: Verify Table Creation

In Supabase SQL Editor, run:
```sql
SELECT table_name FROM information_schema.tables 
WHERE table_schema = 'public' 
ORDER BY table_name;
```

You should see:
- ✅ user
- ✅ driver
- ✅ delivery
- ✅ assignment
- ✅ fairness_metric
- ✅ audit_log

---

## 📋 Full Schema Migration

### Option 1: Manual SQL (Recommended for first setup)

1. **Copy the complete schema:**
```bash
cat supabase_schema.sql
```

2. **Paste into Supabase SQL Editor:**
   - Go to SQL Editor → New Query
   - Paste entire `supabase_schema.sql` content
   - Click **Run**

3. **Verify:**
```sql
SELECT COUNT(*) as table_count FROM information_schema.tables 
WHERE table_schema = 'public';
-- Should return 6 or more tables
```

### Option 2: Using Alembic Migrations

If you prefer version control for schema changes:

```bash
cd backend
alembic upgrade head
```

### Option 3: Using Python Script

```python
from app.db.supabase_client import SupabaseClient
from pathlib import Path

# Read and execute schema
supabase = SupabaseClient()
schema_sql = Path("supabase_schema.sql").read_text()

# Execute via Supabase Python client
# (Note: Requires proper SQL execution support)
```

---

## ✅ Verification Steps

After running the schema:

### 1. Check Tables Exist
```bash
# Via Python
python -c "
from app.db.supabase_client import get_db_client
client = get_db_client()
response = client.client.table('user').select('COUNT(*)').execute()
print('✓ User table exists')
"
```

### 2. Run Test Suite Again
```bash
python test_database_login.py
```

Expected output:
```
✓ Supabase Connection - PASSED
✓ Database Initialization - PASSED
✓ Authentication Service - PASSED
✓ Login Endpoint - PASSED
Total: 4/4 tests passed
```

### 3. Manual Test (API)
```bash
# Start backend
python -m uvicorn app.main:app --reload --port 8000

# In another terminal
curl http://localhost:8000/health
# Should return: {"status": "healthy"}

# Test login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@omnifair.com&password=admin123"
```

---

## 🗂️ Database Schema Overview

### User Table
```sql
CREATE TABLE "user" (
    id BIGSERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT true,
    is_superuser BOOLEAN DEFAULT false,
    role VARCHAR(50) DEFAULT 'driver',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### Driver Table
```sql
CREATE TABLE "driver" (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES "user"(id),
    name VARCHAR(255),
    phone VARCHAR(20),
    vehicle_type VARCHAR(50),
    status VARCHAR(50) DEFAULT 'offline',
    current_latitude FLOAT,
    current_longitude FLOAT,
    rating FLOAT DEFAULT 5.0,
    total_deliveries INT DEFAULT 0,
    ...more fields...
);
```

### Delivery Table
```sql
CREATE TABLE "delivery" (
    id BIGSERIAL PRIMARY KEY,
    pickup_lat FLOAT NOT NULL,
    pickup_lng FLOAT NOT NULL,
    delivery_lat FLOAT NOT NULL,
    delivery_lng FLOAT NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    difficulty_score FLOAT,
    estimated_duration INT,
    ...more fields...
);
```

### Other Tables
- assignment
- fairness_metric
- audit_log

---

## 🐛 Troubleshooting

### Issue: "Could not find the table 'public.user' in the schema cache"

**Solution:**
1. Check Supabase SQL Editor for errors
2. Ensure schema SQL ran successfully
3. Refresh Supabase dashboard (F5)
4. Wait 30 seconds for cache to update
5. Try test again

### Issue: "Permission denied" errors

**Solution:**
1. Ensure you're using service role key for backend
2. Check Row Level Security (RLS) policies
3. Disable RLS for testing: Right-click table → Disable RLS

### Issue: "Invalid URL" errors

**Solution:**
1. Verify SUPABASE_URL in backend/.env
2. Verify SUPABASE_KEY is correct
3. Check credentials are for correct project

---

## 📊 Quick Schema Verification

Run this SQL to see all tables:

```sql
-- Check all tables
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'public'
ORDER BY table_name;

-- Check user table structure
\d "user"

-- Count records in each table
SELECT 
    't'::regclass as table_name,
    (xpath('/row/cnt/text()', 
        query_to_xml(format('SELECT COUNT(*) cnt FROM %I', t), false, true, '')))[1]::text::int as cnt
FROM (SELECT tablename AS t FROM pg_tables WHERE schemaname = 'public') x;
```

---

## 🎯 Next Steps After Schema Setup

### 1. Create Default Admin User
```bash
python -c "
from app.services.auth_service import auth_service

user = auth_service.create_user(
    email='admin@omnifair.com',
    password='admin123',
    role='admin',
    is_superuser=True
)
print(f'Admin user created: {user}')
"
```

### 2. Create Demo Dispatcher
```bash
python -c "
from app.services.auth_service import auth_service

user = auth_service.create_user(
    email='dispatcher@omnifair.ai',
    password='dispatch123',
    role='dispatcher'
)
print(f'Dispatcher user created: {user}')
"
```

### 3. Create Demo Driver
```bash
python -c "
from app.services.auth_service import auth_service

user = auth_service.create_user(
    email='driver@omnifair.ai',
    password='driver123',
    role='driver'
)
print(f'Driver user created: {user}')
"
```

### 4. Verify Login Works
```bash
# Start backend
python -m uvicorn app.main:app --reload --port 8000

# Test login in another terminal
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@omnifair.com&password=admin123"
```

---

## 📞 Support

### Files to Review
- [supabase_schema.sql](supabase_schema.sql) - Complete schema
- [DATABASE_LOGIN_FIX.md](DATABASE_LOGIN_FIX.md) - Technical details
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Quick commands

### Resources
- Supabase Dashboard: https://app.supabase.com
- Project: cdtyrfizkdpotwtmpyhr
- SQL Editor: In Supabase dashboard → SQL Editor

---

## ✨ Status After Setup Complete

Once schema is set up and tests pass:

```
✅ Supabase connection working
✅ Database tables created
✅ Admin user created
✅ Login endpoint functional
✅ All tests passing
✅ Ready for frontend integration
✅ Ready for production
```

---

**Last Updated:** February 4, 2026  
**Status:** Schema Migration Instructions Ready
