# Getting Started

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [docker-compose.yml](file://docker-compose.yml)
- [.env.example](file://.env.example)
- [requirements.txt](file://requirements.txt)
- [frontend/package.json](file://frontend/package.json)
- [backend/Dockerfile](file://backend/Dockerfile)
- [frontend/Dockerfile](file://frontend/Dockerfile)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [backend/app/db/init_db.py](file://backend/app/db/init_db.py)
- [backend/scripts/init-db.sql](file://backend/scripts/init-db.sql)
- [backend/app/main.py](file://backend/app/main.py)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts)
- [backend/app/celery_app.py](file://backend/app/celery_app.py)
- [setup_local.py](file://setup_local.py)
- [run_demo.py](file://run_demo.py)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Analysis](#dependency-analysis)
7. [Performance Considerations](#performance-considerations)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Conclusion](#conclusion)
10. [Appendices](#appendices)

## Introduction
Welcome to OmniFair AI, a fairness-aware delivery dispatch and pay optimization platform. This guide helps you quickly set up the development environment, choose between Docker Compose and manual setups, and explore the frontend, backend, and API documentation. It also provides demo credentials and troubleshooting tips for common issues.

## Project Structure
OmniFair AI consists of:
- Backend: FastAPI application with PostgreSQL, Redis, Alembic migrations, and Celery workers
- Frontend: Next.js application with TypeScript, TailwindCSS, and Mapbox integration
- Dockerized orchestration via docker-compose for quick local deployment
- Optional external services (traffic, weather, maps) configured via environment variables

```mermaid
graph TB
subgraph "Local Machine"
FE["Frontend (Next.js)<br/>Port 3000"]
BE["Backend (FastAPI)<br/>Port 8000"]
DB["PostgreSQL<br/>Port 5432"]
RC["Redis<br/>Port 6379"]
CB["Celery Worker<br/>Async Tasks"]
CBT["Celery Beat<br/>Scheduler"]
end
FE --> |"HTTP requests"| BE
BE --> DB
BE --> RC
BE --> CB
BE --> CBT
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L1-L116)
- [backend/app/main.py](file://backend/app/main.py#L1-L85)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts#L1-L88)

**Section sources**
- [README.md](file://README.md#L10-L30)
- [docker-compose.yml](file://docker-compose.yml#L1-L116)

## Core Components
- Backend service exposes REST APIs under /api/v1, with automatic database initialization and seeding on startup.
- Frontend connects to the backend via NEXT_PUBLIC_API_URL and provides a dashboard and delivery management UI.
- Docker Compose orchestrates PostgreSQL, Redis, FastAPI, Celery worker, and Celery beat, plus the frontend.
- Environment variables define database connections, Redis, JWT secrets, and optional external API keys.

Key access points:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

Demo credentials:
- Admin: admin@omnifair.ai / admin123
- Dispatcher: dispatcher@omnifair.ai / dispatch123
- Driver: driver@omnifair.ai / driver123

**Section sources**
- [README.md](file://README.md#L78-L123)
- [docker-compose.yml](file://docker-compose.yml#L35-L113)
- [backend/app/db/init_db.py](file://backend/app/db/init_db.py#L40-L79)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts#L3-L10)

## Architecture Overview
The system uses a layered architecture:
- Presentation: Next.js frontend
- API: FastAPI backend with versioned endpoints
- Persistence: PostgreSQL with SQLAlchemy ORM and Alembic migrations
- Caching & Async: Redis and Celery for background tasks
- Optional integrations: HERE Maps, OpenWeather, Mapbox

```mermaid
graph TB
Client["Browser / API Client"] --> FE["Next.js Frontend"]
FE --> API["FastAPI Backend"]
API --> DB["PostgreSQL"]
API --> CACHE["Redis"]
API --> CEL["Celery Workers"]
API --> EXT["External APIs<br/>HERE/OpenWeather/Mapbox"]
```

**Diagram sources**
- [README.md](file://README.md#L10-L30)
- [backend/app/main.py](file://backend/app/main.py#L1-L85)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L1-L28)

## Detailed Component Analysis

### Docker Compose Setup (Recommended for most users)
Follow these steps to start all services with Docker Compose:
1. Prepare environment
   - Copy the environment template and add optional API keys if desired.
2. Start services
   - Bring up all containers in detached mode.
   - View logs to confirm services are healthy.
3. Access applications
   - Frontend at http://localhost:3000
   - Backend API at http://localhost:8000
   - API docs at http://localhost:8000/docs

```mermaid
sequenceDiagram
participant Dev as "Developer"
participant DC as "Docker Compose"
participant PG as "PostgreSQL"
participant RD as "Redis"
participant BE as "FastAPI Backend"
participant CW as "Celery Worker"
participant FE as "Next.js Frontend"
Dev->>DC : "docker-compose up -d"
DC->>PG : "Start and healthcheck"
DC->>RD : "Start and healthcheck"
DC->>BE : "Build and run"
BE->>PG : "Wait until healthy"
BE->>BE : "Run migrations"
BE->>BE : "Seed database"
BE->>FE : "Expose /docs"
DC->>CW : "Start worker after backend"
Dev->>FE : "Open http : //localhost : 3000"
Dev->>BE : "Open http : //localhost : 8000/docs"
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L35-L113)
- [backend/scripts/init-db.sql](file://backend/scripts/init-db.sql#L1-L11)
- [backend/app/db/init_db.py](file://backend/app/db/init_db.py#L15-L38)

**Section sources**
- [README.md](file://README.md#L78-L116)
- [docker-compose.yml](file://docker-compose.yml#L1-L116)
- [backend/scripts/init-db.sql](file://backend/scripts/init-db.sql#L1-L11)

### Manual Development Setup (No Docker)
For environments where Docker is not preferred or available:
1. Prerequisites
   - PostgreSQL and Redis must be running locally.
   - Node.js 18+ and npm for the frontend.
   - Python 3.11+ for the backend.
2. Backend
   - Create a virtual environment and install Python dependencies.
   - Start PostgreSQL and Redis (manually).
   - Run Alembic migrations to create tables.
   - Seed the database with initial users, drivers, and deliveries.
   - Start the FastAPI server with hot reload.
   - Start Celery worker and Celery beat in separate terminals.
3. Frontend
   - Install Node dependencies.
   - Start the Next.js development server.

```mermaid
flowchart TD
Start(["Manual Setup Start"]) --> Prep["Ensure PostgreSQL and Redis running"]
Prep --> Env[".env for backend pointing to localhost"]
Env --> PyEnv["Create Python venv and install requirements"]
PyEnv --> Migrate["Run Alembic migrations"]
Migrate --> Seed["Seed database"]
Seed --> Backend["Start FastAPI server"]
Backend --> Celery["Start Celery worker and beat"]
Celery --> Frontend["Start Next.js dev server"]
Frontend --> Done(["Ready at http://localhost:3000"])
```

**Diagram sources**
- [setup_local.py](file://setup_local.py#L79-L148)
- [backend/app/db/init_db.py](file://backend/app/db/init_db.py#L15-L38)
- [backend/app/main.py](file://backend/app/main.py#L41-L53)

**Section sources**
- [README.md](file://README.md#L125-L165)
- [setup_local.py](file://setup_local.py#L1-L273)
- [requirements.txt](file://requirements.txt#L1-L15)
- [frontend/package.json](file://frontend/package.json#L1-L50)

### Environment Configuration
- Backend reads environment variables from .env via pydantic-settings.
- Example keys include database URL, Redis URL, JWT secret, and optional external API keys.
- Frontend reads NEXT_PUBLIC_API_URL to determine the backend base URL.

```mermaid
graph LR
ENV[".env"] --> CFG["Backend Settings"]
CFG --> APP["FastAPI App"]
CFG --> REDIS["Redis URL"]
CFG --> DBURL["DATABASE_URL"]
CFG --> JWT["JWT_SECRET_KEY"]
FEENV["NEXT_PUBLIC_API_URL"] --> FE["Frontend API Client"]
FE --> APP
```

**Diagram sources**
- [.env.example](file://.env.example#L1-L11)
- [backend/app/core/config.py](file://backend/app/core/config.py#L9-L62)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts#L3-L10)

**Section sources**
- [.env.example](file://.env.example#L1-L11)
- [backend/app/core/config.py](file://backend/app/core/config.py#L9-L62)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts#L3-L10)

### Database Initialization and Seeding
- On first run (Docker Compose), the backend waits for PostgreSQL, runs Alembic migrations, seeds the database, then starts the server.
- The seeding script creates sample users (admin, dispatcher, drivers), driver profiles, and deliveries.

```mermaid
sequenceDiagram
participant BE as "Backend"
participant PG as "PostgreSQL"
participant SEED as "init_db.py"
BE->>PG : "Wait for health"
BE->>BE : "alembic upgrade head"
BE->>SEED : "init_db()"
SEED-->>BE : "Users, Drivers, Deliveries created"
BE->>BE : "Start Uvicorn"
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L53-L63)
- [backend/app/db/init_db.py](file://backend/app/db/init_db.py#L15-L38)

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L53-L63)
- [backend/app/db/init_db.py](file://backend/app/db/init_db.py#L15-L38)

### API Access and Demo Credentials
- Access the API documentation at http://localhost:8000/docs.
- Use the following demo credentials to log in:
  - Admin: admin@omnifair.ai / admin123
  - Dispatcher: dispatcher@omnifair.ai / dispatch123
  - Driver: driver@omnifair.ai / driver123

**Section sources**
- [README.md](file://README.md#L111-L123)
- [backend/app/db/init_db.py](file://backend/app/db/init_db.py#L40-L79)

### Optional External Services
- Optional API keys for traffic (HERE), weather (OpenWeather), and maps (Mapbox) can be added to .env.
- These are passed into services via environment variables and used by backend services for enhanced routing and explanations.

**Section sources**
- [README.md](file://README.md#L84-L87)
- [.env.example](file://.env.example#L1-L4)
- [docker-compose.yml](file://docker-compose.yml#L43-L45)
- [docker-compose.yml](file://docker-compose.yml#L105-L106)

## Dependency Analysis
- Backend Python dependencies are declared in requirements.txt and installed in the backend Dockerfile.
- Frontend Node dependencies are declared in frontend/package.json and installed in the frontend Dockerfile.
- The backend FastAPI app defines allowed hosts for CORS and mounts API routers under /api/v1.
- Celery uses Redis as both broker and result backend.

```mermaid
graph TB
BF["backend/Dockerfile"] --> BREQS["requirements.txt"]
FF["frontend/Dockerfile"] --> FPKG["frontend/package.json"]
APP["backend/app/main.py"] --> CORS["CORS allowed hosts"]
APP --> ROUTER["/api/v1 router"]
CEL["backend/app/celery_app.py"] --> REDIS["Redis URL"]
```

**Diagram sources**
- [backend/Dockerfile](file://backend/Dockerfile#L1-L27)
- [requirements.txt](file://requirements.txt#L1-L15)
- [frontend/Dockerfile](file://frontend/Dockerfile#L1-L21)
- [frontend/package.json](file://frontend/package.json#L1-L50)
- [backend/app/main.py](file://backend/app/main.py#L29-L39)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L9-L28)

**Section sources**
- [requirements.txt](file://requirements.txt#L1-L15)
- [frontend/package.json](file://frontend/package.json#L1-L50)
- [backend/app/main.py](file://backend/app/main.py#L29-L39)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L9-L28)

## Performance Considerations
- Use Docker Compose for predictable resource isolation and faster startup.
- For manual setup, ensure PostgreSQL and Redis are tuned for development workloads.
- Celery workers should be scaled appropriately for background tasks in production-like scenarios.
- Keep frontend and backend on the same machine to minimize network latency.

## Troubleshooting Guide
Common issues and resolutions:
- PostgreSQL not reachable
  - Symptom: Backend fails to connect during migrations.
  - Resolution: Start PostgreSQL locally and verify DATABASE_URL in .env points to the correct host/port.
- Redis not reachable
  - Symptom: Celery workers fail to start or tasks queue indefinitely.
  - Resolution: Start Redis locally and verify REDIS_URL in .env points to the correct host/port.
- Port conflicts
  - Symptom: Ports 3000, 8000, 5432, 6379 already in use.
  - Resolution: Stop conflicting services or adjust exposed ports in docker-compose.yml and .env.
- Missing environment variables
  - Symptom: Backend starts but external features disabled.
  - Resolution: Add optional API keys (HERE, OpenWeather, Mapbox) to .env and restart services.
- Alembic migration errors
  - Symptom: Migration fails on first run.
  - Resolution: Ensure PostgreSQL is healthy and retry migrations; the Docker Compose command includes a wait loop.
- Frontend cannot reach backend
  - Symptom: Network errors loading data.
  - Resolution: Confirm NEXT_PUBLIC_API_URL matches the backend address (default http://localhost:8000).

**Section sources**
- [setup_local.py](file://setup_local.py#L57-L76)
- [docker-compose.yml](file://docker-compose.yml#L46-L50)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts#L3-L10)
- [backend/app/main.py](file://backend/app/main.py#L64-L81)

## Conclusion
You now have multiple pathways to get OmniFair AI running locally:
- Docker Compose for a turnkey experience
- Manual setup for granular control
Whichever path you choose, you can access the frontend at http://localhost:3000, the backend API at http://localhost:8000, and the interactive docs at http://localhost:8000/docs. Use the provided demo credentials to explore admin, dispatcher, and driver roles.

## Appendices

### Quick Reference: Ports and URLs
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- PostgreSQL: localhost:5432
- Redis: localhost:6379

**Section sources**
- [README.md](file://README.md#L111-L116)
- [docker-compose.yml](file://docker-compose.yml#L14-L29)

### Demo Credentials
- Admin: admin@omnifair.ai / admin123
- Dispatcher: dispatcher@omnifair.ai / dispatch123
- Driver: driver@omnifair.ai / driver123

**Section sources**
- [README.md](file://README.md#L117-L123)
- [backend/app/db/init_db.py](file://backend/app/db/init_db.py#L40-L79)

### Optional External API Keys
- HERE Maps API key
- OpenWeather API key
- Mapbox token

Add these to .env and restart services to enable enhanced routing and explainability features.

**Section sources**
- [README.md](file://README.md#L84-L87)
- [.env.example](file://.env.example#L1-L4)
- [docker-compose.yml](file://docker-compose.yml#L43-L45)
- [docker-compose.yml](file://docker-compose.yml#L105-L106)