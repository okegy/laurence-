# Supabase Migration Guide

## Overview
This guide explains the migration from PostgreSQL + SQLAlchemy to Supabase-only architecture.

## Completed Changes

### 1. Removed Docker Files
- ✅ Deleted `docker-compose.yml`
- ✅ Deleted `Dockerfile`
- ✅ Deleted `backend/Dockerfile`
- ✅ Deleted `frontend/Dockerfile`

### 2. Updated Dependencies
- ✅ Removed `psycopg2-binary` from `requirements.txt`
- ✅ Kept `supabase==2.4.5` for database operations
- ✅ Removed SQLAlchemy dependencies (kept for models if needed)

### 3. Configuration Updates
- ✅ Updated `backend/app/core/config.py` to use Supabase settings
- ✅ Updated `backend/app/db/supabase_client.py` to use config settings
- ✅ Created `.env.example` template

### 4. Authentication Fixes
- ✅ Fixed `/me` endpoint to use `get_user_by_id` instead of hardcoded email
- ✅ Added `get_user_by_id` method to SupabaseClient
- ✅ Updated RoleChecker to fetch user roles from Supabase

### 5. Database Schema
- ✅ Created `supabase_schema.sql` with complete schema
- ✅ Created `backend/seed_supabase.py` for initial data seeding

## Required Actions

### Step 1: Set Up Supabase
1. Go to https://supabase.com and create a project
2. Copy your project URL and API keys
3. Run the SQL from `supabase_schema.sql` in Supabase SQL Editor

### Step 2: Configure Environment
1. Copy `backend/.env.example` to `backend/.env`
2. Fill in your Supabase credentials:
   ```
   SUPABASE_URL=https://your-project-id.supabase.co
   SUPABASE_KEY=your-anon-key
   SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
   ```
3. Add your API keys:
   ```
   GOOGLE_MAPS_API_KEY=your-key
   GOOGLE_PLACES_API_KEY=your-key
   OPENWEATHER_API_KEY=your-key
   JWT_SECRET_KEY=your-secret-key
   ```

### Step 3: Seed Database
```bash
cd backend
python seed_supabase.py
```

### Step 4: Update Services (TODO)
The following services still need to be updated to work with Supabase instead of SQLAlchemy:
- `backend/app/services/fairness_engine.py` - Update to use SupabaseClient
- `backend/app/services/ml_service.py` - Update to use SupabaseClient
- `backend/app/services/audit_service.py` - Update to use SupabaseClient

### Step 5: Update Endpoints (TODO)
The following endpoints need to be refactored:
- `backend/app/api/v1/endpoints/deliveries.py` - Replace Session with SupabaseClient
- `backend/app/api/v1/endpoints/drivers.py` - Replace Session with SupabaseClient
- `backend/app/api/v1/endpoints/routes.py` - Replace Session with SupabaseClient
- `backend/app/api/v1/endpoints/analytics.py` - Replace Session with SupabaseClient

## Current Status

### ✅ Working
- Authentication endpoints (login, register, /me)
- Supabase client configuration
- Database schema ready
- Seed script ready

### ⚠️ Needs Updates
- Delivery endpoints (still use SQLAlchemy)
- Driver endpoints (still use SQLAlchemy)
- Route endpoints (still use SQLAlchemy)
- Analytics endpoints (still use SQLAlchemy)
- Service layer (FairnessEngine, MLService, AuditService)

## Next Steps

1. **Test Authentication**: Start the backend and test login/register
2. **Update Services**: Refactor services to use SupabaseClient
3. **Update Endpoints**: Refactor endpoints to use SupabaseClient
4. **Test Endpoints**: Verify all API endpoints work
5. **Connect Frontend**: Update frontend API calls if needed
6. **ML Training**: Set up ML training with Supabase data

## API Keys Required

You need to provide:
- Supabase URL and keys (from Supabase dashboard)
- Google Maps API key
- Google Places API key
- OpenWeather API key
- JWT Secret Key (generate a secure random string)

## Testing

After setup, test the backend:
```bash
cd backend
uvicorn app.main:app --reload
```

Test endpoints:
- `POST /api/v1/auth/login` - Login
- `GET /api/v1/auth/me` - Get current user (requires auth token)
- `GET /health` - Health check

