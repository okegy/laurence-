# Deployment and Infrastructure

<cite>
**Referenced Files in This Document**
- [docker-compose.yml](file://docker-compose.yml)
- [Dockerfile](file://Dockerfile)
- [backend/Dockerfile](file://backend/Dockerfile)
- [frontend/Dockerfile](file://frontend/Dockerfile)
- [.env](file://.env)
- [backend/.env](file://backend/.env)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/celery_app.py](file://backend/app/celery_app.py)
- [backend/app/tasks.py](file://backend/app/tasks.py)
- [backend/requirements.txt](file://backend/requirements.txt)
- [requirements.txt](file://requirements.txt)
- [backend/alembic.ini](file://backend/alembic.ini)
- [backend/scripts/start.sh](file://backend/scripts/start.sh)
- [backend/scripts/start.bat](file://backend/scripts/start.bat)
- [backend/scripts/init-db.sql](file://backend/scripts/init-db.sql)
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
This document describes the deployment topology and infrastructure design for the OmniFair AI platform. It covers the Dockerized microservices architecture with PostgreSQL database, Redis cache, Celery workers, and the main application containers. It documents container orchestration via Docker Compose with health checks, restart policies, and service dependencies. It explains environment configuration management using .env files and secrets handling. It also outlines scaling considerations, load balancing strategies, resource allocation, CI/CD pipeline integration, automated testing, deployment automation scripts, monitoring and logging architecture, backup strategies, disaster recovery procedures, and maintenance windows for database migrations and service updates.

## Project Structure
The platform consists of:
- Backend service (FastAPI + Uvicorn) with Celery workers and scheduler
- PostgreSQL database with initialization scripts
- Redis cache
- Frontend service (Next.js) consuming the backend API
- Shared requirements and Dockerfiles for building images
- Environment configuration files for local and containerized deployments

```mermaid
graph TB
subgraph "Compose Services"
PG["PostgreSQL"]
RD["Redis"]
BE["Backend (FastAPI)"]
CW["Celery Worker"]
CBS["Celery Beat"]
FE["Frontend (Next.js)"]
end
subgraph "Volumes"
V1["postgres_data"]
V2["redis_data"]
end
BE --> PG
BE --> RD
CW --> RD
CW --> PG
CBS --> RD
CBS --> PG
FE --> BE
PG --- V1
RD --- V2
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L3-L116)

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L1-L116)
- [backend/Dockerfile](file://backend/Dockerfile#L1-L27)
- [frontend/Dockerfile](file://frontend/Dockerfile#L1-L21)
- [Dockerfile](file://Dockerfile#L1-L26)

## Core Components
- PostgreSQL service with health checks and persistent volumes
- Redis service with health checks and persistence
- Backend service (FastAPI) with database migrations, seeding, and Uvicorn server
- Celery worker and scheduler (Beat) using Redis as broker/backend
- Frontend service (Next.js) with development mode and API URL configuration

Key operational behaviors:
- Health checks ensure dependent services start only after Postgres and Redis are healthy
- Backend waits for database readiness, runs Alembic migrations, seeds initial data, then starts the server
- Celery workers depend on backend being started to consume tasks
- Persistent volumes protect data across container restarts

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L5-L116)
- [backend/scripts/start.sh](file://backend/scripts/start.sh#L1-L39)
- [backend/scripts/start.bat](file://backend/scripts/start.bat#L1-L14)

## Architecture Overview
The system follows a containerized microservices pattern:
- Backend exposes REST endpoints and internal Celery task queues
- Celery workers process background jobs asynchronously
- Redis acts as the broker and result backend for Celery
- PostgreSQL stores application data
- Frontend communicates with the backend API

```mermaid
graph TB
Client["Client Browser/App"]
FE["Frontend (Next.js)"]
API["Backend API (FastAPI)"]
DB["PostgreSQL"]
CACHE["Redis"]
WKR["Celery Worker"]
BEAT["Celery Beat"]
Client --> FE
FE --> API
API --> DB
API --> CACHE
WKR --> CACHE
WKR --> DB
BEAT --> CACHE
BEAT --> DB
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L35-L113)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L1-L28)
- [backend/app/tasks.py](file://backend/app/tasks.py#L1-L237)

## Detailed Component Analysis

### Backend Service (FastAPI)
Responsibilities:
- Hosts REST API endpoints under /api/v1
- Manages database initialization and migrations
- Provides health check endpoints
- Runs in development mode with hot reload

Configuration and runtime:
- Reads environment variables for database, Redis, and external API keys
- Uses Pydantic settings with .env file loading
- Starts Uvicorn server on port 8000
- Includes CORS middleware configured from settings

Health checks:
- Root endpoint returns platform metadata
- /health endpoint validates database connectivity

```mermaid
sequenceDiagram
participant Compose as "Docker Compose"
participant Backend as "Backend Container"
participant DB as "PostgreSQL"
participant Migrator as "Alembic"
participant Seeder as "init_db"
Compose->>Backend : "Start container"
Backend->>DB : "Wait for database readiness"
Backend->>Migrator : "Run migrations"
Backend->>Seeder : "Seed initial data"
Backend-->>Compose : "Server ready"
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L35-L63)
- [backend/scripts/start.sh](file://backend/scripts/start.sh#L7-L39)
- [backend/app/main.py](file://backend/app/main.py#L41-L54)

**Section sources**
- [backend/app/main.py](file://backend/app/main.py#L1-L85)
- [backend/app/core/config.py](file://backend/app/core/config.py#L9-L63)
- [backend/requirements.txt](file://backend/requirements.txt#L1-L43)
- [backend/Dockerfile](file://backend/Dockerfile#L1-L27)

### Celery Workers and Scheduler
Responsibilities:
- Background processing of traffic/weather updates, ML model retraining, auto-assignment, and workload scoring
- Periodic scheduling via Celery Beat

Configuration:
- Broker and result backend set to Redis URL
- Task serialization and time limits configured
- Beat schedule defines periodic tasks and intervals

```mermaid
flowchart TD
Start(["Beat Schedule"]) --> CheckModel["Periodic ML Model Check"]
Start --> AutoAssign["Periodic Auto Assignment"]
Start --> Workload["Periodic Workload Update"]
CheckModel --> Retrain["Retrain ML Model Task"]
AutoAssign --> Assign["Auto Assign Pending Deliveries Task"]
Workload --> Score["Update Driver Workload Scores Task"]
Retrain --> Redis["Redis Broker"]
Assign --> Redis
Score --> Redis
```

**Diagram sources**
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L1-L28)
- [backend/app/tasks.py](file://backend/app/tasks.py#L207-L237)

**Section sources**
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L1-L28)
- [backend/app/tasks.py](file://backend/app/tasks.py#L1-L237)

### Database and Migration Management
- PostgreSQL initialized with UUID extension and UTC timezone
- Alembic configuration for SQLAlchemy URL and logging
- Initialization script executed at container start

```mermaid
flowchart TD
Init(["PostgreSQL Init"]) --> Ext["Enable uuid-ossp extension"]
Init --> TZ["Set UTC timezone"]
Init --> Ready["Container ready for connections"]
```

**Diagram sources**
- [backend/scripts/init-db.sql](file://backend/scripts/init-db.sql#L1-L11)

**Section sources**
- [backend/alembic.ini](file://backend/alembic.ini#L61-L61)
- [backend/scripts/init-db.sql](file://backend/scripts/init-db.sql#L1-L11)

### Frontend Service (Next.js)
Responsibilities:
- Serves the React-based UI
- Connects to the backend API via NEXT_PUBLIC_API_URL
- Runs in development mode with hot reload

**Section sources**
- [frontend/Dockerfile](file://frontend/Dockerfile#L1-L21)
- [docker-compose.yml](file://docker-compose.yml#L99-L113)

## Dependency Analysis
Runtime dependencies among services:
- Backend depends on PostgreSQL and Redis health
- Celery worker depends on Redis, PostgreSQL, and backend availability
- Celery Beat depends on Redis and PostgreSQL
- Frontend depends on backend

```mermaid
graph LR
PG["PostgreSQL"] --> BE["Backend"]
RD["Redis"] --> BE
RD --> CW["Celery Worker"]
PG --> CW
BE --> CW
RD --> CBS["Celery Beat"]
PG --> CBS
BE --> FE["Frontend"]
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L46-L113)

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L46-L113)

## Performance Considerations
- Database and cache health checks prevent premature startup and reduce failure cascading
- Celery worker configuration includes prefetch and task limits to balance throughput and stability
- Backend uses hot reload in development; production should disable reload and scale horizontally
- Consider CPU/memory limits per service in production deployments
- Use read replicas and connection pooling for PostgreSQL in high-load scenarios
- Redis persistence and eviction policies should be tuned for workload patterns

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Database not ready: Backend waits for database readiness; verify credentials and network connectivity
- Migration failures: Check Alembic logs and database permissions
- Celery task failures: Inspect Redis connectivity and task logs
- Health check failures: Verify database connectivity and service endpoints

**Section sources**
- [backend/app/main.py](file://backend/app/main.py#L64-L82)
- [backend/scripts/start.sh](file://backend/scripts/start.sh#L9-L27)

## Conclusion
The deployment architecture leverages Docker Compose to orchestrate a cohesive microservices stack with clear service dependencies, health checks, and persistent storage. The backend integrates Celery for asynchronous processing, while the frontend consumes the API. Environment configuration is managed via .env files and Compose environment blocks. For production, add explicit restart policies, resource limits, load balancing, and centralized monitoring/logging.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Environment Configuration Management
- Local .env files define default values for database, Redis, security, and CORS settings
- Backend .env sets DATABASE_URL and REDIS_URL for local development
- Compose environment variables override defaults and inject secrets placeholders

Secrets handling:
- External API keys and JWT secret keys are sourced from environment variables
- Recommended: Use Docker secrets or external secret managers in production

**Section sources**
- [.env](file://.env#L1-L21)
- [backend/.env](file://backend/.env#L1-L14)
- [docker-compose.yml](file://docker-compose.yml#L40-L46)

### Scaling and Load Balancing
- Horizontal scaling: Increase replica counts for backend service; ensure shared Redis and PostgreSQL support concurrent connections
- Load balancing: Place a reverse proxy/load balancer in front of backend instances
- Stateful services: Keep PostgreSQL and Redis clustered or managed externally for HA

[No sources needed since this section provides general guidance]

### CI/CD Pipeline Integration
- Build stages: Use backend/Dockerfile and frontend/Dockerfile to build images
- Testing: Leverage pytest dependencies in requirements files
- Deployment: Automate docker-compose up/down with environment-specific overrides

**Section sources**
- [backend/requirements.txt](file://backend/requirements.txt#L40-L43)
- [requirements.txt](file://requirements.txt#L12-L12)

### Monitoring and Logging Architecture
- Health endpoints: Use / and /health for basic and detailed health checks
- Logging: Configure application logging and Celery worker logs
- Centralized logging: Aggregate container logs using a log collector (e.g., ELK or similar)
- Metrics: Add Prometheus metrics exporters and Grafana dashboards for key KPIs

**Section sources**
- [backend/app/main.py](file://backend/app/main.py#L55-L82)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L17-L28)

### Backup Strategies and Disaster Recovery
- PostgreSQL: Regular logical backups using pg_dump; restore procedures with downtime windows
- Redis: Enable RDB/AOF persistence; snapshot backups for point-in-time recovery
- Application data: Versioned migrations and seed scripts for reproducible environments

[No sources needed since this section provides general guidance]

### Maintenance Windows and Rollouts
- Database migrations: Schedule during low-traffic periods; use zero-downtime strategies where possible
- Rolling updates: Gradually replace backend containers; keep Celery workers running during transitions
- Blue/green deployments: Alternate between two identical environments for seamless switchover

[No sources needed since this section provides general guidance]