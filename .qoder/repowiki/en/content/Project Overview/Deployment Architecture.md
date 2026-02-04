# Deployment Architecture

<cite>
**Referenced Files in This Document**
- [docker-compose.yml](file://docker-compose.yml)
- [backend/Dockerfile](file://backend/Dockerfile)
- [frontend/Dockerfile](file://frontend/Dockerfile)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [backend/app/db/database.py](file://backend/app/db/database.py)
- [backend/app/db/init_db.py](file://backend/app/db/init_db.py)
- [backend/alembic/env.py](file://backend/alembic/env.py)
- [backend/alembic/versions/001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py)
- [backend/alembic.ini](file://backend/alembic.ini)
- [backend/scripts/init-db.sql](file://backend/scripts/init-db.sql)
- [backend/app/celery_app.py](file://backend/app/celery_app.py)
- [backend/app/tasks.py](file://backend/app/tasks.py)
- [backend/.env](file://backend/.env)
- [.env](file://.env)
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
This document describes the containerized microservices deployment architecture for OmniFair AI. It covers the multi-tier stack composed of a FastAPI backend, a Next.js frontend, PostgreSQL for persistence, Redis for caching and task coordination, and Celery workers for background processing. The document explains how Docker Compose orchestrates services, how health checks and dependencies ensure reliability, and how migrations and seeding are executed at startup. It also documents configuration and secrets management, and outlines production deployment considerations for monitoring, logging, and disaster recovery.

## Project Structure
The deployment is organized around a container-first approach:
- A Docker Compose orchestration defines services for PostgreSQL, Redis, FastAPI backend, Celery worker and scheduler, and Next.js frontend.
- Each service has its own Dockerfile for deterministic builds.
- Environment variables are managed via .env files and Docker Compose environment blocks.
- Database migrations are handled by Alembic, with an initial schema defined under alembic/versions.

```mermaid
graph TB
subgraph "Docker Compose Services"
PG["PostgreSQL<br/>postgres:15"]
RD["Redis<br/>redis:7-alpine"]
BE["FastAPI Backend<br/>backend"]
CW["Celery Worker<br/>backend"]
CB["Celery Beat<br/>backend"]
FE["Next.js Frontend<br/>frontend"]
end
subgraph "Volumes"
V1["postgres_data"]
V2["redis_data"]
end
PG --- V1
RD --- V2
BE --> PG
BE --> RD
CW --> RD
CB --> RD
FE --> BE
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L1-L116)

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L1-L116)

## Core Components
- Web Application (FastAPI backend): Serves REST APIs, handles CORS, exposes health checks, and initializes database tables on startup.
- Database (PostgreSQL): Persistent relational store with Alembic migrations and an initialization script.
- Cache (Redis): Session storage and task broker/backend for Celery.
- Task Queue and Workers (Celery): Background processing for ML model training, delivery assignment, and periodic maintenance.
- Frontend (Next.js): React-based UI communicating with the backend API.

Key runtime characteristics:
- Health checks for database and Redis ensure readiness before serving requests.
- Startup sequence runs migrations, seeds data, and starts the Uvicorn server.
- Celery workers and scheduler depend on healthy Redis and database.

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L35-L113)
- [backend/app/main.py](file://backend/app/main.py#L41-L82)
- [backend/app/db/database.py](file://backend/app/db/database.py#L12-L37)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L8-L28)
- [backend/app/tasks.py](file://backend/app/tasks.py#L223-L237)

## Architecture Overview
The system follows a multi-tier deployment pattern:
- Presentation tier: Next.js frontend.
- API tier: FastAPI backend exposing REST endpoints.
- Data tier: PostgreSQL with Alembic-managed migrations.
- Caching and task coordination: Redis.
- Background processing: Celery workers and scheduler.

```mermaid
graph TB
FE["Frontend (Next.js)"] --> API["Backend (FastAPI)"]
API --> DB["PostgreSQL"]
API --> RC["Redis"]
RC --> Q["Task Queue"]
Q --> W1["Celery Worker"]
Q --> W2["Celery Worker"]
Q --> S["Celery Beat (Scheduler)"]
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L35-L113)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L8-L28)

## Detailed Component Analysis

### Database Architecture and Migrations
- PostgreSQL service is configured with environment variables for credentials and exposed on port 5432. A dedicated initialization script ensures required extensions and timezone settings are applied.
- Alembic manages schema migrations. The env.py reads the application settings to derive the database URL, and migrations are executed offline or online depending on context.
- The initial schema includes tables for users, drivers, routes, deliveries, and audit logs, with appropriate indices and foreign keys.

```mermaid
erDiagram
USERS {
integer id PK
string email UK
string username UK
string hashed_password
string full_name
enum role
boolean is_active
boolean is_verified
timestamptz created_at
timestamptz updated_at
}
DRIVERS {
integer id PK
integer user_id FK
string license_number
string vehicle_type
float vehicle_capacity
integer total_deliveries
float total_distance
float total_earnings
float average_rating
float current_workload_score
float weekly_workload_score
float monthly_workload_score
boolean is_available
float current_location_lat
float current_location_lng
json performance_features
json fairness_adjustments
timestamptz created_at
timestamptz updated_at
}
ROUTES {
integer id PK
integer driver_id FK
string name
enum status
float total_distance
integer estimated_duration
integer total_deliveries
float average_difficulty
float workload_score
float fairness_score
string optimization_algorithm
json optimization_parameters
json alternative_assignments
float total_base_pay
float total_bonuses
float total_pay
string assignment_explanation
string fairness_justification
timestamptz created_at
timestamptz started_at
timestamptz completed_at
}
DELIVERIES {
integer id PK
integer driver_id FK
integer route_id FK
string pickup_address
float pickup_lat
float pickup_lng
string delivery_address
float delivery_lat
float delivery_lng
string customer_name
string customer_phone
float package_weight
float package_value
enum priority
float base_distance
float estimated_difficulty
float traffic_factor
float weather_factor
float final_difficulty_score
float base_pay
float difficulty_bonus
float fairness_adjustment
float total_pay
float ml_effort_prediction
float ml_confidence
json shap_explanation
timestamptz created_at
timestamptz assigned_at
timestamptz picked_up_at
timestamptz delivered_at
}
AUDIT_LOGS {
integer id PK
enum action
string entity_type
integer entity_id
integer user_id FK
string user_role
json decision_data
json result_data
string explanation
json fairness_metrics
json ml_features
json ml_predictions
json shap_values
string algorithm_version
string model_version
json system_parameters
string ip_address
string user_agent
string session_id
timestamptz created_at
}
USERS ||--o{ DRIVERS : "has"
DRIVERS ||--o{ ROUTES : "drives"
DRIVERS ||--o{ DELIVERIES : "assigned_to"
ROUTES ||--o{ DELIVERIES : "contains"
USERS ||--o{ AUDIT_LOGS : "involved_in"
```

**Diagram sources**
- [backend/alembic/versions/001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L19-L159)

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L4-L21)
- [backend/scripts/init-db.sql](file://backend/scripts/init-db.sql#L1-L11)
- [backend/alembic/env.py](file://backend/alembic/env.py#L32-L86)
- [backend/alembic/versions/001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L19-L159)

### Caching Layer with Redis
- Redis is used for caching and as the Celery broker/result backend.
- The backend connects to Redis via a URL from settings and exposes a dependency for request-scoped access.
- Health checks ensure Redis availability before the backend considers itself ready.

```mermaid
flowchart TD
Start(["Startup"]) --> CheckRedis["Health check Redis"]
CheckRedis --> RedisOK{"Healthy?"}
RedisOK --> |Yes| InitApp["Initialize FastAPI app"]
RedisOK --> |No| Retry["Retry health check"]
Retry --> CheckRedis
InitApp --> Ready(["Service Ready"])
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L22-L34)
- [backend/app/db/database.py](file://backend/app/db/database.py#L24-L37)

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L22-L34)
- [backend/app/db/database.py](file://backend/app/db/database.py#L24-L37)

### Background Processing with Celery
- Celery is configured with Redis as both broker and backend, and includes task serialization and worker tuning.
- Tasks encapsulate:
  - Traffic and weather updates for deliveries.
  - ML model retraining decisions and execution.
  - Automatic assignment of pending deliveries considering fairness and workload.
  - Driver workload score updates.
- Periodic tasks are scheduled via Celery Beat with fixed intervals.

```mermaid
sequenceDiagram
participant Scheduler as "Celery Beat"
participant Broker as "Redis"
participant Worker as "Celery Worker"
participant DB as "PostgreSQL"
Scheduler->>Broker : "Periodic task message"
Worker->>Broker : "Consume task"
Worker->>DB : "Read/write data"
Worker-->>Broker : "Task result"
Broker-->>Worker : "Result"
```

**Diagram sources**
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L8-L28)
- [backend/app/tasks.py](file://backend/app/tasks.py#L223-L237)

**Section sources**
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L8-L28)
- [backend/app/tasks.py](file://backend/app/tasks.py#L23-L237)

### Multi-Tier Deployment Pattern
- Load balancing: Not explicitly configured in the provided compose file; typically achieved via an external reverse proxy/load balancer in production.
- Health checks: PostgreSQL and Redis services include health checks; backend exposes a health endpoint.
- Scaling: The compose file does not define replicas; horizontal scaling would require external orchestration (e.g., Swarm/Kubernetes) and shared state considerations.

```mermaid
sequenceDiagram
participant Client as "Client"
participant LB as "Load Balancer"
participant API as "FastAPI Backend"
participant DB as "PostgreSQL"
participant Cache as "Redis"
Client->>LB : "HTTP Request"
LB->>API : "Forward to backend"
API->>DB : "SQLAlchemy ORM queries"
API->>Cache : "Redis operations"
API-->>LB : "Response"
LB-->>Client : "Response"
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L35-L113)
- [backend/app/main.py](file://backend/app/main.py#L64-L82)

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L35-L113)
- [backend/app/main.py](file://backend/app/main.py#L64-L82)

### Environment Configuration and Secrets Management
- Backend settings are loaded from a .env file using Pydantic Settings, with explicit aliases for keys like JWT_SECRET_KEY.
- Docker Compose injects environment variables into services, including API keys and URLs.
- Production recommendations:
  - Use Docker secrets or external secret managers (e.g., Vault, KMS).
  - Rotate JWT_SECRET_KEY and API keys regularly.
  - Avoid committing secrets to version control.

**Section sources**
- [backend/app/core/config.py](file://backend/app/core/config.py#L9-L63)
- [backend/.env](file://backend/.env#L1-L14)
- [docker-compose.yml](file://docker-compose.yml#L40-L46)

### Data Persistence Patterns
- SQLAlchemy engine configuration enables pre-ping and recyling for robust connection handling.
- Alembic migrations manage schema evolution; the initial migration creates core tables and indices.
- Database initialization seeds sample users, drivers, and deliveries.

**Section sources**
- [backend/app/db/database.py](file://backend/app/db/database.py#L13-L20)
- [backend/alembic/env.py](file://backend/alembic/env.py#L32-L86)
- [backend/alembic/versions/001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L19-L159)
- [backend/app/db/init_db.py](file://backend/app/db/init_db.py#L15-L38)

## Dependency Analysis
The following diagram shows key dependencies among components and their configuration sources.

```mermaid
graph LR
CFG["Settings (.env)"] --> DBURL["DATABASE_URL"]
CFG --> RURL["REDIS_URL"]
DBURL --> DB["PostgreSQL"]
RURL --> RC["Redis"]
DB --> APP["FastAPI App"]
RC --> APP
APP --> CEL["Celery App"]
CEL --> RC
CEL --> DB
```

**Diagram sources**
- [backend/app/core/config.py](file://backend/app/core/config.py#L29-L34)
- [backend/app/db/database.py](file://backend/app/db/database.py#L13-L25)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L9-L14)

**Section sources**
- [backend/app/core/config.py](file://backend/app/core/config.py#L29-L34)
- [backend/app/db/database.py](file://backend/app/db/database.py#L13-L25)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L9-L14)

## Performance Considerations
- Connection pooling and recycling: SQLAlchemy engine settings improve resilience under load.
- Worker tuning: Celery prefetch multiplier and tasks-per-child limits help distribute work and prevent memory leaks.
- Caching: Redis reduces database load for frequently accessed data and supports task coordination.
- Container resource limits: Define CPU/memory constraints in production deployments to avoid contention.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common operational issues and remedies:
- Database not ready: The backend startup waits for PostgreSQL connectivity before running migrations and starting the server.
- Redis unresponsive: Health checks will fail until Redis becomes reachable; verify network connectivity and credentials.
- Migration failures: Review Alembic logs and ensure DATABASE_URL matches the running PostgreSQL instance.
- Task execution errors: Inspect Celery worker logs for exceptions raised in tasks; ensure Redis is reachable and credentials are correct.

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L53-L63)
- [backend/app/main.py](file://backend/app/main.py#L64-L82)
- [backend/alembic/env.py](file://backend/alembic/env.py#L59-L86)
- [backend/app/tasks.py](file://backend/app/tasks.py#L64-L68)

## Conclusion
OmniFair AI’s deployment architecture leverages Docker Compose to containerize a FastAPI backend, Next.js frontend, PostgreSQL, Redis, and Celery workers. Alembic manages schema migrations, while Redis supports caching and task coordination. Health checks and a structured startup sequence improve reliability. For production, augment with external load balancing, secrets management, monitoring/logging, and disaster recovery procedures.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Appendix A: Startup and Initialization Flow
```mermaid
flowchart TD
A["Compose Up"] --> B["PostgreSQL init script"]
B --> C["PostgreSQL ready"]
A --> D["Redis ready"]
A --> E["Backend wait for DB"]
E --> F["Alembic upgrade head"]
F --> G["Seed database"]
G --> H["Uvicorn server start"]
A --> I["Celery Worker start"]
A --> J["Celery Beat start"]
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L53-L97)
- [backend/scripts/init-db.sql](file://backend/scripts/init-db.sql#L1-L11)
- [backend/app/db/init_db.py](file://backend/app/db/init_db.py#L15-L38)