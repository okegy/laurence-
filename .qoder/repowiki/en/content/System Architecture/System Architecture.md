# System Architecture

<cite>
**Referenced Files in This Document**
- [app/main.py](file://app/main.py)
- [backend/app/main.py](file://backend/app/main.py)
- [docker-compose.yml](file://docker-compose.yml)
- [Dockerfile](file://Dockerfile)
- [backend/Dockerfile](file://backend/Dockerfile)
- [frontend/Dockerfile](file://frontend/Dockerfile)
- [app/core/config.py](file://app/core/config.py)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [app/api/v1/api.py](file://app/api/v1/api.py)
- [backend/app/api/v1/api.py](file://backend/app/api/v1/api.py)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py)
- [backend/app/services/fairness_engine.py](file://backend/app/services/fairness_engine.py)
- [backend/app/celery_app.py](file://backend/app/celery_app.py)
- [app/models/driver.py](file://app/models/driver.py)
- [app/models/delivery.py](file://app/models/delivery.py)
- [app/api/v1/endpoints/auth.py](file://app/api/v1/endpoints/auth.py)
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py)
- [app/db/base.py](file://app/db/base.py)
- [backend/app/db/base.py](file://backend/app/db/base.py)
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
This document describes the OmniFair AI system architecture, a fairness-aware dispatch and pay optimization platform. It combines a FastAPI backend, a Next.js frontend, PostgreSQL for persistence, Redis for caching and Celery for asynchronous task processing. The system emphasizes layered architecture, microservices separation via distinct containers, and event-driven processing for scalable operations. Cross-cutting concerns include JWT-based authentication, health checks, and database migrations.

## Project Structure
The repository is organized into modular components:
- app: Legacy or alternate backend implementation with FastAPI, SQLAlchemy ORM, and domain services.
- backend: Primary FastAPI application with API routers, services, Celery workers, and database configuration.
- frontend: Next.js application with TypeScript, Tailwind CSS, and client-side UI components.
- Infrastructure: docker-compose orchestrates PostgreSQL, Redis, backend, Celery workers, and frontend.

```mermaid
graph TB
subgraph "Infrastructure"
PG["PostgreSQL"]
RD["Redis"]
DC["docker-compose.yml"]
end
subgraph "Backend"
BE["FastAPI Backend"]
CEW["Celery Worker"]
CEB["Celery Beat"]
DB["PostgreSQL Schema"]
RC["Redis Cache"]
end
subgraph "Frontend"
FE["Next.js Frontend"]
end
DC --> PG
DC --> RD
DC --> BE
DC --> CEW
DC --> CEB
DC --> FE
BE --> DB
BE --> RC
CEW --> RC
CEB --> RC
FE --> BE
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L1-L116)

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L1-L116)
- [backend/Dockerfile](file://backend/Dockerfile#L1-L27)
- [frontend/Dockerfile](file://frontend/Dockerfile#L1-L21)
- [Dockerfile](file://Dockerfile#L1-L26)

## Core Components
- FastAPI Backend (primary): Hosts REST API, handles authentication, dispatch/pay logic, and integrates with Celery for async tasks.
- Next.js Frontend: Provides user dashboards, delivery management, and authentication flows.
- PostgreSQL: Persistent storage for users, drivers, deliveries, assignments, and audit logs.
- Redis: Caching and Celery broker/backend for asynchronous job processing.
- Celery Workers: Background task execution for scheduled jobs and long-running ML-related tasks.
- Domain Services: Dispatch engine, fairness engine, difficulty engine, and pay engine encapsulate core logic.

Key configuration and routing:
- Settings: Centralized configuration for database, Redis, JWT, and fairness parameters.
- API Routers: Modular endpoint grouping under API v1 for auth, drivers, deliveries, routes, analytics, etc.
- Health Checks: Lightweight endpoints for readiness and liveness.

**Section sources**
- [backend/app/main.py](file://backend/app/main.py#L20-L82)
- [backend/app/core/config.py](file://backend/app/core/config.py#L9-L63)
- [backend/app/api/v1/api.py](file://backend/app/api/v1/api.py#L1-L16)
- [app/core/config.py](file://app/core/config.py#L1-L55)
- [app/api/v1/api.py](file://app/api/v1/api.py#L1-L13)

## Architecture Overview
OmniFair AI follows a layered, microservices-style containerization:
- Presentation Layer: Next.js frontend consumes the FastAPI backend.
- Application Layer: FastAPI exposes REST endpoints and delegates to services.
- Domain Layer: Dispatch, fairness, difficulty, and pay engines encapsulate business logic.
- Data Access Layer: SQLAlchemy ORM models and Alembic migrations manage schema.
- Infrastructure Layer: PostgreSQL and Redis managed by docker-compose.

```mermaid
graph TB
FE["Next.js Frontend<br/>Port 3000"] --> API["FastAPI Backend<br/>Port 8000"]
API --> DB["PostgreSQL<br/>Alembic Migrations"]
API --> CACHE["Redis<br/>Caching & Celery"]
API --> SVC1["Dispatch Engine"]
API --> SVC2["Fairness Engine"]
API --> SVC3["Difficulty Engine"]
API --> SVC4["Pay Engine"]
API --> CEL["Celery Workers<br/>Beat Scheduler"]
CEL --> CACHE
CEL --> DB
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L35-L113)
- [backend/app/services/fairness_engine.py](file://backend/app/services/fairness_engine.py#L38-L312)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L1-L28)

## Detailed Component Analysis

### Authentication and Security
- JWT-based authentication: Login generates access tokens with expiration configured in settings.
- Password hashing and verification: Implemented in backend security utilities.
- Protected endpoints: Current user retrieval and token testing endpoints.

```mermaid
sequenceDiagram
participant Client as "Next.js Frontend"
participant API as "FastAPI Backend"
participant DB as "PostgreSQL"
participant Sec as "Security Utilities"
Client->>API : POST /api/v1/auth/login
API->>DB : Query user by email/username
DB-->>API : User record
API->>Sec : Verify password hash
Sec-->>API : Verification result
API->>API : Create access token (JWT)
API-->>Client : {access_token, token_type, expires_in}
```

**Diagram sources**
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)
- [backend/app/core/config.py](file://backend/app/core/config.py#L22-L27)

**Section sources**
- [app/api/v1/endpoints/auth.py](file://app/api/v1/endpoints/auth.py#L14-L34)
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)
- [backend/app/core/config.py](file://backend/app/core/config.py#L22-L27)

### Dispatch and Pay Optimization
- Dispatch Engine: Multi-objective optimization balancing distance, fairness, fatigue, difficulty, and urgency. Produces assignment candidates with cost breakdowns and explanations.
- Fairness Engine: Computes driver fairness metrics, workload balance, and pay adjustments.
- Pay Engine: Calculates base and final pay considering difficulty, traffic/weather, and fairness compensation.

```mermaid
flowchart TD
Start(["Dispatch Request"]) --> LoadDrivers["Load Available Drivers"]
LoadDrivers --> LoadDeliveries["Load Deliveries"]
LoadDeliveries --> EvalCandidates["Evaluate Candidates<br/>Cost Matrix"]
EvalCandidates --> Solve["Greedy Assignment<br/>(Hungarian-like)"]
Solve --> CreateAssignments["Create Assignment Records"]
CreateAssignments --> UpdateStatus["Update Delivery Status"]
UpdateStatus --> Metrics["Compute Metrics & Summary"]
Metrics --> End(["Return Results"])
```

**Diagram sources**
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L258-L324)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L423-L452)

**Section sources**
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [backend/app/services/fairness_engine.py](file://backend/app/services/fairness_engine.py#L38-L312)

### Data Models and Persistence
- Core entities: User, Driver, Delivery, Assignment, FairnessMetric, AuditLog.
- Relationships: Drivers link to Users and Assignments; Deliveries link to Assignments.
- Alembic base imports ensure schema detection during migrations.

```mermaid
erDiagram
USER {
int id PK
string email UK
string username UK
string hashed_password
string full_name
enum role
boolean is_active
timestamp created_at
timestamp updated_at
}
DRIVER {
int id PK
int user_id FK
string name
string phone UK
enum vehicle_type
string license_plate
float current_latitude
float current_longitude
enum status
boolean is_verified
float rating
int total_deliveries
timestamp created_at
timestamp updated_at
}
DELIVERY {
int id PK
string pickup_address
float pickup_latitude
float pickup_longitude
string delivery_address
float delivery_latitude
float delivery_longitude
float package_weight
json package_dimensions
float package_value
text special_instructions
float estimated_distance
int estimated_duration
timestamptz delivery_window_start
timestamptz delivery_window_end
enum priority
int pickup_floor
int delivery_floor
boolean has_elevator_pickup
boolean has_elevator_delivery
enum status
string customer_name
string customer_phone
timestamp created_at
timestamp updated_at
}
ASSIGNMENT {
int id PK
int driver_id FK
int delivery_id FK
float difficulty_score
enum difficulty_level
float fairness_score
float base_pay
float final_pay
text explanation
json reasoning_metadata
timestamp created_at
timestamp updated_at
}
FAIRNESS_METRIC {
int id PK
int driver_id FK
float workload_score
float difficulty_average
float pay_per_hour
int recent_assignments
float fairness_adjustment
text explanation
timestamp created_at
timestamp updated_at
}
AUDIT_LOG {
int id PK
int actor_id
string action
json details
timestamp timestamp
}
USER ||--o{ DRIVER : "has_one"
DRIVER ||--o{ ASSIGNMENT : "creates"
DELIVERY ||--|| ASSIGNMENT : "is_assigned_to"
DRIVER ||--o{ FAIRNESS_METRIC : "tracked_by"
```

**Diagram sources**
- [app/models/driver.py](file://app/models/driver.py#L25-L44)
- [app/models/delivery.py](file://app/models/delivery.py#L24-L64)
- [app/db/base.py](file://app/db/base.py#L1-L9)
- [backend/app/db/base.py](file://backend/app/db/base.py#L1-L12)

**Section sources**
- [app/models/driver.py](file://app/models/driver.py#L13-L44)
- [app/models/delivery.py](file://app/models/delivery.py#L11-L64)
- [app/db/base.py](file://app/db/base.py#L1-L9)
- [backend/app/db/base.py](file://backend/app/db/base.py#L1-L12)

### API Surface and Routing
- Backend API v1 groups endpoints for authentication, drivers, deliveries, routes, and analytics.
- Frontend communicates with backend via NEXT_PUBLIC_API_URL.

```mermaid
graph LR
FE["Next.js Frontend"] --> API["FastAPI Backend"]
API --> AUTH["/api/v1/auth/*"]
API --> DRIVERS["/api/v1/drivers/*"]
API --> DELIVERIES["/api/v1/deliveries/*"]
API --> ROUTES["/api/v1/routes/*"]
API --> ANALYTICS["/api/v1/analytics/*"]
```

**Diagram sources**
- [backend/app/api/v1/api.py](file://backend/app/api/v1/api.py#L7-L16)
- [docker-compose.yml](file://docker-compose.yml#L104-L106)

**Section sources**
- [backend/app/api/v1/api.py](file://backend/app/api/v1/api.py#L1-L16)
- [app/api/v1/api.py](file://app/api/v1/api.py#L1-L13)

### Asynchronous Task Processing with Celery
- Celery broker/backend configured to Redis.
- Workers execute tasks defined in tasks module; beat schedules periodic jobs.

```mermaid
sequenceDiagram
participant API as "FastAPI Backend"
participant RB as "Redis Broker"
participant W as "Celery Worker"
participant DB as "PostgreSQL"
API->>RB : Publish task
RB-->>W : Task message
W->>DB : Read/write data
DB-->>W : Result
W-->>RB : Store result
RB-->>API : Task result (optional)
```

**Diagram sources**
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L9-L28)
- [docker-compose.yml](file://docker-compose.yml#L65-L97)

**Section sources**
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L1-L28)
- [docker-compose.yml](file://docker-compose.yml#L65-L97)

## Dependency Analysis
- Container dependencies: Backend waits for database migrations and seeding; Celery workers depend on backend availability.
- Internal dependencies: Dispatch engine depends on difficulty and fairness engines; services rely on SQLAlchemy models and settings.

```mermaid
graph TB
DC["docker-compose.yml"] --> BE["FastAPI Backend"]
DC --> PG["PostgreSQL"]
DC --> RD["Redis"]
DC --> CEW["Celery Worker"]
DC --> CEB["Celery Beat"]
DC --> FE["Next.js Frontend"]
BE --> DB["SQLAlchemy Models"]
BE --> CFG["Settings"]
BE --> SVC["Services"]
SVC --> DIS["Dispatch Engine"]
SVC --> FIR["Fairness Engine"]
CEW --> RD
CEW --> DB
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L46-L82)
- [backend/app/core/config.py](file://backend/app/core/config.py#L30-L33)

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L1-L116)
- [backend/app/core/config.py](file://backend/app/core/config.py#L9-L63)

## Performance Considerations
- Containerization: Separate containers for backend, Celery, and frontend improve isolation and scaling.
- Caching: Redis reduces repeated computation and accelerates hot-path queries.
- Asynchronous tasks: Offload heavy computations (ML training, analytics) to Celery workers.
- Database: Alembic migrations ensure schema consistency; consider connection pooling and indexing for high throughput.
- Frontend: Next.js static generation and server-side rendering reduce initial load times.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Health checks: Backend exposes a root endpoint and a detailed health endpoint that validates database connectivity.
- Logging: Startup/shutdown events log initialization and cleanup steps.
- Environment variables: Ensure DATABASE_URL, REDIS_URL, JWT_SECRET_KEY, and API keys are set in compose environment.

Common checks:
- Verify PostgreSQL and Redis health via compose healthchecks.
- Confirm migrations ran after backend starts.
- Validate JWT secret and CORS settings for frontend-backend communication.

**Section sources**
- [backend/app/main.py](file://backend/app/main.py#L64-L82)
- [docker-compose.yml](file://docker-compose.yml#L16-L33)
- [docker-compose.yml](file://docker-compose.yml#L54-L62)
- [backend/app/core/config.py](file://backend/app/core/config.py#L22-L27)

## Conclusion
OmniFair AI employs a clean layered architecture with clear separation of concerns across the FastAPI backend, Next.js frontend, PostgreSQL, Redis, and Celery. The system’s fairness-aware dispatch and pay optimization are encapsulated in dedicated services, while robust containerization and health checks support operational reliability. Scalability is achieved through asynchronous processing and modular deployment, with Alembic migrations ensuring schema evolution.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Technology Stack Integration Points
- FastAPI: REST API framework with Pydantic models and dependency injection.
- SQLAlchemy: ORM for database modeling and Alembic migrations.
- Celery: Distributed task queue with Redis as broker/backend.
- Next.js: React-based web framework with TypeScript and Tailwind CSS.
- Docker: Container images and orchestration via docker-compose.

**Section sources**
- [backend/app/main.py](file://backend/app/main.py#L1-L27)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L1-L28)
- [frontend/Dockerfile](file://frontend/Dockerfile#L1-L21)
- [backend/Dockerfile](file://backend/Dockerfile#L1-L27)
- [Dockerfile](file://Dockerfile#L1-L26)

### Deployment Topology and Infrastructure Requirements
- Services: PostgreSQL, Redis, FastAPI backend, Celery worker(s), Celery beat scheduler, Next.js frontend.
- Ports: 5432 (PostgreSQL), 6379 (Redis), 8000 (backend), 3000 (frontend).
- Dependencies: Compose ensures dependent services start in order and health checks prevent premature access.

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L1-L116)