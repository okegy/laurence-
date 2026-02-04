# Deployment and Operations

<cite>
**Referenced Files in This Document**
- [docker-compose.yml](file://docker-compose.yml)
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md)
- [Dockerfile](file://Dockerfile)
- [backend/Dockerfile](file://backend/Dockerfile)
- [frontend/Dockerfile](file://frontend/Dockerfile)
- [.env](file://.env)
- [.env.example](file://.env.example)
- [backend/.env](file://backend/.env)
- [backend/requirements.txt](file://backend/requirements.txt)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [app/core/config.py](file://app/core/config.py)
- [backend/app/db/database.py](file://backend/app/db/database.py)
- [backend/scripts/init-db.sql](file://backend/scripts/init-db.sql)
- [backend/alembic.ini](file://backend/alembic.ini)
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
This document provides a comprehensive guide to deploying and operating OmniFair AI in production using Docker and Docker Compose. It covers the multi-service architecture orchestrated by Docker Compose, including PostgreSQL, Redis, Celery workers and scheduler, and the FastAPI backend with optional Next.js frontend. It documents environment variable configuration, health checks, scaling strategies, database migrations and backups, monitoring, CI/CD integration, security hardening, performance tuning, capacity planning, and operational best practices.

## Project Structure
OmniFair AI is organized into:
- Backend service (FastAPI + Celery) with its own Dockerfile and runtime dependencies
- Frontend service (Next.js) with its own Dockerfile
- Shared Docker Compose orchestration for local and production deployments
- Configuration and environment files for both local and production setups
- Database initialization and Alembic migrations

```mermaid
graph TB
subgraph "Docker Compose Orchestration"
PG["PostgreSQL Service"]
RD["Redis Service"]
BE["FastAPI Backend Service"]
CW["Celery Worker Service"]
CBS["Celery Beat Scheduler Service"]
FE["Next.js Frontend Service"]
end
PG --> BE
RD --> BE
RD --> CW
RD --> CBS
BE --> FE
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L3-L116)

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L1-L116)
- [backend/Dockerfile](file://backend/Dockerfile#L1-L27)
- [frontend/Dockerfile](file://frontend/Dockerfile#L1-L21)

## Core Components
- PostgreSQL: Persistent relational database for users, drivers, deliveries, fairness metrics, and audit logs. Health-checked via readiness probe.
- Redis: In-memory cache and task queue for sessions, real-time data, and Celery task coordination. Health-checked via ping.
- FastAPI Backend: Web API service exposing REST endpoints, authentication, fairness engine, ML services, and external integrations. Runs Uvicorn ASGI server.
- Celery Worker: Background task processor for ML training, traffic/weather updates, auto-assignment, and fairness rebalancing.
- Celery Beat: Periodic scheduler for recurring tasks.
- Next.js Frontend: Optional dashboard UI for demonstration and partial operations.

Key operational characteristics:
- Health checks for database and cache ensure dependent services start only after infrastructure is ready.
- Alembic migrations are executed automatically during backend startup.
- Volumes persist PostgreSQL and Redis data across container restarts.
- Environment variables configure database URLs, Redis URL, API keys, and JWT secret keys.

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L4-L116)
- [backend/app/db/database.py](file://backend/app/db/database.py#L10-L37)
- [backend/scripts/init-db.sql](file://backend/scripts/init-db.sql#L1-L11)
- [backend/alembic.ini](file://backend/alembic.ini#L61-L61)

## Architecture Overview
The system follows a microservice-like Docker Compose topology:
- Backend depends on PostgreSQL and Redis being healthy before starting.
- Celery services depend on PostgreSQL, Redis, and optionally the backend.
- Frontend depends on the backend for API access.
- Migrations and seeding occur during backend startup.

```mermaid
graph TB
subgraph "Infrastructure"
DB["PostgreSQL"]
CACHE["Redis"]
end
subgraph "Application"
API["FastAPI Backend"]
WORKER["Celery Worker"]
SCHED["Celery Beat"]
UI["Next.js Frontend"]
end
DB --> API
CACHE --> API
CACHE --> WORKER
CACHE --> SCHED
API --> UI
DB -. migrations/seeding .-> API
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L35-L116)
- [backend/app/db/database.py](file://backend/app/db/database.py#L10-L37)

## Detailed Component Analysis

### PostgreSQL Service
- Image: official PostgreSQL 15
- Environment: database name, user, and password configured via environment variables
- Persistence: named volume for data directory
- Initialization: optional SQL script mounted under docker-entrypoint-initdb.d
- Health check: uses pg_isready to verify service readiness
- Port exposure: 5432 mapped locally

Operational notes:
- Use strong credentials in production.
- Backups can be performed using pg_dump from within the container.
- Consider enabling WAL archiving and point-in-time recovery for production-grade durability.

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L4-L21)
- [backend/scripts/init-db.sql](file://backend/scripts/init-db.sql#L1-L11)

### Redis Service
- Image: Redis Alpine
- Persistence: named volume for /data
- Health check: ping via redis-cli
- Port exposure: 6379 mapped locally

Operational notes:
- Enable Redis persistence (AOF/RDB) in production.
- Configure memory limits and eviction policies.
- Use Redis Sentinel or clustering for high availability in production.

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L22-L34)

### FastAPI Backend Service
- Build context: backend directory
- Environment:
  - DATABASE_URL pointing to PostgreSQL
  - REDIS_URL pointing to Redis
  - External API keys (HERE, OpenWeather, Mapbox) with defaults
  - JWT_SECRET_KEY for security
- Dependencies:
  - PostgreSQL via SQLAlchemy
  - Redis via redis-py
  - Celery and Redis for background tasks
  - Machine learning libraries (XGBoost, SHAP, scikit-learn)
- Startup sequence:
  - Waits for database connectivity
  - Runs Alembic migrations to latest revision
  - Seeds initial data
  - Starts Uvicorn server with hot reload disabled for production
- Health check: compose-level healthcheck relies on service readiness; ensure the application exposes a /health endpoint if needed

Operational notes:
- Configure production-safe secrets and remove demo keys.
- Use a reverse proxy/load balancer in front of the backend for TLS termination and scaling.
- Monitor database connection pooling and Redis latency.

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L35-L63)
- [backend/Dockerfile](file://backend/Dockerfile#L1-L27)
- [backend/requirements.txt](file://backend/requirements.txt#L1-L43)
- [backend/app/db/database.py](file://backend/app/db/database.py#L10-L37)

### Celery Worker and Beat Services
- Build context: backend directory
- Environment: same database and Redis URLs plus API keys
- Dependencies:
  - Celery application module loaded from app.celery_app
  - Redis as broker and result backend
- Commands:
  - Celery worker: runs the Celery worker process
  - Celery beat: runs the periodic scheduler

Scaling:
- Scale Celery workers horizontally using compose scale to increase throughput for background tasks.

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L65-L98)
- [backend/requirements.txt](file://backend/requirements.txt#L11-L13)

### Next.js Frontend Service
- Build context: frontend directory
- Environment:
  - NEXT_PUBLIC_API_URL pointing to backend API
  - NEXT_PUBLIC_MAPBOX_TOKEN for maps
- Dependencies:
  - Node.js runtime and production dependencies
- Command: starts the Next.js production server

Operational notes:
- Frontend is optional for core API operations.
- For production, serve the frontend behind a reverse proxy and enable HTTPS.

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L99-L116)
- [frontend/Dockerfile](file://frontend/Dockerfile#L1-L21)

### Environment Variable Configuration
Environment files and settings:
- Local development:
  - .env for app-level settings (database, Redis, CORS, superuser)
  - .env.example for production environment variables (API keys, JWT secret, database URL)
  - backend/.env for backend-specific overrides
- Backend configuration:
  - Settings class loads from .env with aliases for JWT_SECRET_KEY and others
  - Database and Redis URLs are configurable
  - Fairness and ML parameters are tunable

Guidance:
- Replace demo keys with production secrets.
- Use separate environment files for different stages (dev, staging, prod).
- Avoid committing secrets to version control.

**Section sources**
- [.env](file://.env#L1-L21)
- [.env.example](file://.env.example#L1-L11)
- [backend/.env](file://backend/.env#L1-L14)
- [backend/app/core/config.py](file://backend/app/core/config.py#L9-L62)
- [app/core/config.py](file://app/core/config.py#L5-L55)

### Health Checks and Readiness
Compose-level health checks:
- PostgreSQL: pg_isready test
- Redis: redis-cli ping test
- Backend: compose does not define an application-level health endpoint; rely on service_healthy dependencies and application logs

Recommendations:
- Implement an application-level /health endpoint returning 200 when dependencies are reachable.
- Use Kubernetes-style probes or equivalent in container orchestrators.

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L16-L33)

### Scaling Strategies
Horizontal scaling:
- Scale Celery workers to handle increased background workload:
  - docker-compose -f docker-compose.prod.yml up -d --scale celery=N
- Consider scaling the FastAPI backend behind a load balancer for vertical and horizontal growth.

Vertical scaling:
- Increase CPU/memory resources for containers.
- Tune database and Redis resource allocations.

**Section sources**
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md#L268-L275)

### Database Migrations and Seeding
Automated migration pipeline:
- On backend startup, the container waits for PostgreSQL connectivity.
- Alembic upgrades the database to the latest revision.
- Initial data seeding is executed programmatically.

Operational notes:
- Use Alembic for schema changes and keep migrations reversible.
- For production, run migrations in a controlled maintenance window or use zero-downtime strategies.

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L53-L63)
- [backend/alembic.ini](file://backend/alembic.ini#L61-L61)

### Backup and Recovery
Backup strategy:
- Use pg_dump from within the PostgreSQL container to export the database.
- Schedule regular backups and store them securely offsite.

Recovery procedure:
- Restore from the latest backup and replay logs if applicable.
- Validate application migrations after restore.

**Section sources**
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md#L277-L287)

### Monitoring Setup
Recommended metrics:
- System-wide fairness score, assignment time, driver satisfaction, ML accuracy, API response time.

Logging and observability:
- Collect container logs centrally.
- Add structured logging and metrics endpoints in the backend.
- Integrate with APM and alerting systems.

**Section sources**
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md#L289-L304)

### CI/CD Integration and Rollout
CI/CD guidance:
- Build images in CI and push to a registry.
- Deploy using docker-compose with stage-specific environment files.
- Automate testing (unit, integration, system tests) before deployment.
- Implement blue/green or rolling updates with health checks.

Rollback procedures:
- Keep previous image tags.
- Re-deploy with a rollback tag and revert database migrations if needed.

**Section sources**
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md#L257-L287)

### Security Hardening
- Secrets management: rotate JWT_SECRET_KEY and external API keys regularly.
- Network security: restrict inbound ports, enable TLS termination, and use private networks.
- Container hardening: run as non-root, minimize base image surface, and scan images.
- Access control: enforce RBAC and rate limiting at the ingress.

**Section sources**
- [.env.example](file://.env.example#L6-L7)
- [backend/app/core/config.py](file://backend/app/core/config.py#L22-L26)

### Performance Tuning
- Database:
  - Optimize connection pooling and query performance.
  - Use appropriate PostgreSQL and Redis sizing.
- Background tasks:
  - Tune concurrency and queues for Celery workers.
- API:
  - Enable gzip compression and efficient serialization.
  - Use asynchronous endpoints where appropriate.

**Section sources**
- [backend/app/db/database.py](file://backend/app/db/database.py#L13-L18)
- [backend/requirements.txt](file://backend/requirements.txt#L11-L13)

### Capacity Planning
- Forecast traffic and background workloads to size Redis and PostgreSQL appropriately.
- Plan for peak assignment bursts and ML training windows.
- Provision buffer for growth and seasonal spikes.

[No sources needed since this section provides general guidance]

## Dependency Analysis
Runtime dependencies and relationships:
- Backend depends on PostgreSQL and Redis for persistence and task queue.
- Celery services depend on Redis and PostgreSQL.
- Frontend depends on the backend API.
- Alembic manages database schema evolution.

```mermaid
graph LR
BE["Backend Service"] --> DB["PostgreSQL"]
BE --> RC["Redis"]
CW["Celery Worker"] --> RC
CBS["Celery Beat"] --> RC
CW --> DB
CBS --> DB
FE["Frontend"] --> BE
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L35-L116)
- [backend/app/db/database.py](file://backend/app/db/database.py#L10-L37)

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L35-L116)
- [backend/app/db/database.py](file://backend/app/db/database.py#L10-L37)

## Performance Considerations
- Use production-grade container runtimes and orchestration platforms for predictable performance.
- Monitor CPU, memory, disk I/O, and network utilization.
- Right-size containers and provision adequate resources for PostgreSQL, Redis, and Celery workers.
- Enable connection pooling and tune database parameters for concurrent workloads.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common deployment issues and resolutions:
- Backend fails to start due to database unavailability:
  - Verify PostgreSQL health and credentials.
  - Check network connectivity between services.
- Migration errors:
  - Review Alembic logs and fix schema conflicts.
  - Ensure DATABASE_URL is correct.
- Redis connectivity problems:
  - Confirm Redis is healthy and accessible.
  - Check firewall and network policies.
- Celery tasks not processed:
  - Verify Redis connectivity and broker URL.
  - Inspect Celery worker logs for errors.
- Frontend cannot reach backend:
  - Confirm NEXT_PUBLIC_API_URL points to the correct backend address.
  - Check CORS configuration and network routing.

Diagnostic commands:
- View service logs: docker-compose logs -f --tail=100
- Health checks: curl http://your-domain.com/health
- Database backup: docker-compose exec postgres pg_dump -U omnifair omnifair > backup.sql

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L16-L33)
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md#L277-L287)

## Conclusion
OmniFair AI’s Dockerized deployment provides a robust foundation for production operations. By following the environment configuration, health checks, scaling, migration, backup, monitoring, and security practices outlined here, teams can reliably operate the system at scale while maintaining fairness, transparency, and explainability.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Appendix A: Production Deployment Example
- Prepare production environment file and edit with secure values.
- Start services with docker-compose and scale Celery workers as needed.

**Section sources**
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md#L257-L275)

### Appendix B: Environment Variables Reference
- API keys and JWT secret keys
- Database and Redis URLs
- CORS and application settings

**Section sources**
- [.env.example](file://.env.example#L1-L11)
- [backend/.env](file://backend/.env#L1-L14)
- [backend/app/core/config.py](file://backend/app/core/config.py#L9-L62)
- [app/core/config.py](file://app/core/config.py#L5-L55)