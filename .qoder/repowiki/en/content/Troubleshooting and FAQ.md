# Troubleshooting and FAQ

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md)
- [SYSTEM_OVERVIEW.md](file://SYSTEM_OVERVIEW.md)
- [.env](file://.env)
- [backend/.env](file://backend/.env)
- [docker-compose.yml](file://docker-compose.yml)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/db/database.py](file://backend/app/db/database.py)
- [backend/app/core/security.py](file://backend/app/core/security.py)
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py)
- [backend/app/celery_app.py](file://backend/app/celery_app.py)
- [backend/app/tasks.py](file://backend/app/tasks.py)
- [backend/app/services/external_apis.py](file://backend/app/services/external_apis.py)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py)
- [test-system.py](file://test-system.py)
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
9. [FAQ](#faq)
10. [Conclusion](#conclusion)
11. [Appendices](#appendices)

## Introduction
This Troubleshooting and FAQ section focuses on diagnosing and resolving common issues in OmniFair AI deployment and operation. It covers database connectivity, API authentication, Docker container startup, performance bottlenecks, development environment setup, production deployment, integration with external APIs, dispatch engine and ML model debugging, and frontend rendering issues. It also documents configuration pitfalls, dependency conflicts, environment variable problems, and provides escalation and support resources.

## Project Structure
OmniFair AI consists of:
- Backend (FastAPI) with PostgreSQL, Redis, Celery workers, and ML services
- Frontend (Next.js) for the dashboard
- Docker Compose orchestration for local and production deployments
- Configuration via environment files and Pydantic settings

```mermaid
graph TB
subgraph "Docker Compose"
PG["PostgreSQL"]
RD["Redis"]
BE["FastAPI Backend"]
CW["Celery Worker"]
CB["Celery Beat"]
FE["Next.js Frontend"]
end
FE --> BE
BE --> PG
BE --> RD
CW --> RD
CB --> RD
CW --> PG
CB --> PG
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L1-L116)

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L1-L116)
- [README.md](file://README.md#L10-L30)

## Core Components
- Configuration and environment variables: centralized in settings and environment files
- Database and Redis connections: managed via SQLAlchemy and Redis client
- Authentication and security: JWT-based with password hashing and role checking
- External API integrations: traffic and weather via HERE Maps and OpenWeather
- ML pipeline: XGBoost + SHAP with periodic retraining
- Background tasks: Celery workers and scheduler for auto-assignment and model updates

**Section sources**
- [backend/app/core/config.py](file://backend/app/core/config.py#L9-L63)
- [backend/app/db/database.py](file://backend/app/db/database.py#L10-L37)
- [backend/app/core/security.py](file://backend/app/core/security.py#L1-L95)
- [backend/app/services/external_apis.py](file://backend/app/services/external_apis.py#L15-L234)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L27-L360)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L5-L28)
- [backend/app/tasks.py](file://backend/app/tasks.py#L1-L237)

## Architecture Overview
High-level runtime flow during startup and request handling:

```mermaid
sequenceDiagram
participant User as "Client"
participant FE as "Frontend"
participant API as "FastAPI Backend"
participant DB as "PostgreSQL"
participant Cache as "Redis"
participant Celery as "Celery Worker"
User->>FE : "Open dashboard"
FE->>API : "HTTP requests"
API->>DB : "ORM queries"
API->>Cache : "Read/write cache"
API-->>FE : "JSON responses"
Celery->>DB : "Background tasks"
Celery->>Cache : "Task queue"
```

**Diagram sources**
- [backend/app/main.py](file://backend/app/main.py#L41-L82)
- [backend/app/db/database.py](file://backend/app/db/database.py#L13-L37)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L9-L28)
- [backend/app/tasks.py](file://backend/app/tasks.py#L23-L237)

## Detailed Component Analysis

### Database Connectivity Issues
Symptoms:
- Health check fails
- Startup hangs or crashes
- ORM exceptions in endpoints

Common causes:
- Incorrect DATABASE_URL
- Postgres not healthy or port conflict
- Missing migrations or schema initialization

Diagnostic steps:
- Verify Postgres health via compose healthcheck
- Confirm DATABASE_URL matches service names and credentials
- Check migrations and seeding during backend startup
- Inspect database connection pool settings

Resolution checklist:
- Ensure POSTGRES_* variables match compose environment
- Confirm port 5432 is free locally
- Re-run migrations and seed after fixing credentials
- Validate connection with a simple SELECT statement

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L4-L21)
- [backend/app/db/database.py](file://backend/app/db/database.py#L13-L22)
- [backend/app/main.py](file://backend/app/main.py#L41-L82)
- [backend/app/core/config.py](file://backend/app/core/config.py#L29-L31)

### API Authentication Errors
Symptoms:
- 401/403 responses on protected endpoints
- Token validation failures
- Role-based access denied

Common causes:
- Wrong JWT_SECRET_KEY
- Expired tokens
- Misconfigured allowed origins/CORS
- User inactive or not found

Diagnostic steps:
- Confirm JWT_SECRET_KEY is set consistently across services
- Verify token expiration and client-side storage
- Check ALLOWED_HOSTS and CORS middleware
- Validate user existence and active status

Resolution checklist:
- Replace placeholder JWT_SECRET_KEY with a strong secret
- Ensure clients send Authorization: Bearer token
- Align frontend NEXT_PUBLIC_API_URL with backend address
- Activate users and retry login

**Section sources**
- [backend/.env](file://backend/.env#L9-L9)
- [backend/app/core/config.py](file://backend/app/core/config.py#L22-L27)
- [backend/app/core/security.py](file://backend/app/core/security.py#L20-L47)
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)
- [backend/app/main.py](file://backend/app/main.py#L29-L36)

### Docker Container Startup Problems
Symptoms:
- Containers fail immediately or restart loop
- Backend waits indefinitely for database
- Frontend cannot reach backend

Common causes:
- Port conflicts (3000, 8000, 5432, 6379)
- Environment variables not loaded
- Dependencies missing in images
- Compose service dependencies not satisfied

Diagnostic steps:
- Check docker-compose logs for the failing service
- Verify environment variables substitution
- Ensure init scripts and migrations run
- Confirm service readiness (healthchecks)

Resolution checklist:
- Stop conflicting services and retry
- Provide required environment variables (API keys optional)
- Rebuild images after changes
- Use depends_on with healthchecks for ordering

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L40-L63)
- [docker-compose.yml](file://docker-compose.yml#L104-L110)
- [.env](file://.env#L1-L21)
- [backend/.env](file://backend/.env#L1-L14)

### Performance Bottlenecks
Symptoms:
- Slow assignment times
- High API latency
- Celery task timeouts or backlog

Common causes:
- Database contention
- Missing indexes or inefficient queries
- External API delays
- ML model inference overhead
- Insufficient Celery workers

Diagnostic steps:
- Monitor API response times and DB queries
- Profile ML prediction calls
- Check Redis throughput and task queue length
- Observe external API response times

Resolution checklist:
- Enable SQL echo temporarily for debugging
- Add indexes for frequent filters (driver_id, status)
- Cache frequently accessed data in Redis
- Scale Celery workers and tune prefetch
- Reduce model inference frequency or batch requests

**Section sources**
- [backend/app/db/database.py](file://backend/app/db/database.py#L15-L17)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L45-L83)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L17-L28)
- [backend/app/tasks.py](file://backend/app/tasks.py#L23-L94)

### Dispatch Engine Debugging
Symptoms:
- Deliveries not auto-assigned
- Incorrect difficulty or pay calculations
- Fairness thresholds not respected

Common causes:
- Missing traffic/weather data
- Driver availability issues
- Model not trained or outdated
- Incorrect weights or thresholds

Diagnostic steps:
- Verify external API keys and fallbacks
- Check driver availability and workload scores
- Inspect ML model last training and version
- Review fairness parameters and logs

Resolution checklist:
- Provide HERE_API_KEY and OPENWEATHER_API_KEY or rely on defaults
- Ensure drivers marked available
- Trigger model retraining manually if needed
- Adjust fairness weights and thresholds

**Section sources**
- [backend/app/services/external_apis.py](file://backend/app/services/external_apis.py#L18-L134)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L84-L101)
- [backend/app/tasks.py](file://backend/app/tasks.py#L97-L159)
- [backend/app/core/config.py](file://backend/app/core/config.py#L52-L61)

### Machine Learning Model Performance
Symptoms:
- Predictions unavailable or low confidence
- Training not triggered
- SHAP explanations missing

Common causes:
- Insufficient training data
- Model not saved/loaded properly
- Feature mismatch
- Explainer initialization issues

Diagnostic steps:
- Check training data completeness and timestamps
- Verify model file exists and loads
- Compare feature names and shapes
- Inspect SHAP explainer creation

Resolution checklist:
- Ensure sufficient completed deliveries
- Confirm model save/load paths and permissions
- Align feature engineering with training schema
- Reinitialize explainer after loading model

**Section sources**
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L103-L166)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L310-L350)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L267-L308)

### Frontend Rendering Issues
Symptoms:
- Blank pages or console errors
- API calls failing
- Map rendering problems

Common causes:
- NEXT_PUBLIC_API_URL mismatch
- Missing environment variables
- CORS misconfiguration
- Build artifacts issues

Diagnostic steps:
- Verify NEXT_PUBLIC_API_URL points to backend
- Check MAPBOX token presence
- Confirm allowed origins in backend
- Clear node_modules and reinstall if needed

Resolution checklist:
- Set NEXT_PUBLIC_API_URL to http://localhost:8000
- Provide MAPBOX token or use demo fallback
- Ensure frontend depends_on backend in compose
- Rebuild frontend image after changes

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L104-L110)
- [backend/app/main.py](file://backend/app/main.py#L29-L36)
- [backend/app/core/config.py](file://backend/app/core/config.py#L40-L45)

### Integration Problems with External APIs
Symptoms:
- Default traffic/weather factors used
- API errors logged
- Route explanations degraded

Common causes:
- Missing API keys
- Network restrictions
- Rate limits or quota exceeded
- Timeout or invalid responses

Diagnostic steps:
- Check HERE_API_KEY and OPENWEATHER_API_KEY
- Test API endpoints externally
- Review timeout and error handling logs
- Validate coordinate inputs

Resolution checklist:
- Obtain and set valid API keys
- Increase timeouts if needed
- Implement retry/backoff logic
- Log and alert on persistent failures

**Section sources**
- [backend/app/services/external_apis.py](file://backend/app/services/external_apis.py#L18-L134)
- [backend/app/core/config.py](file://backend/app/core/config.py#L35-L37)

## Dependency Analysis
Runtime dependencies and relationships:

```mermaid
graph LR
Config["Settings (.env)"] --> DB["Database Engine"]
Config --> Redis["Redis Client"]
Config --> JWT["JWT Secret"]
Config --> APIs["External API Keys"]
BE["FastAPI App"] --> DB
BE --> Redis
BE --> JWT
BE --> APIs
Celery["Celery App"] --> Redis
Celery --> DB
CeleryTasks["Tasks"] --> DB
CeleryTasks --> Redis
CeleryTasks --> External["External APIs"]
```

**Diagram sources**
- [backend/app/core/config.py](file://backend/app/core/config.py#L9-L63)
- [backend/app/db/database.py](file://backend/app/db/database.py#L10-L37)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L5-L28)
- [backend/app/tasks.py](file://backend/app/tasks.py#L10-L21)

**Section sources**
- [backend/app/core/config.py](file://backend/app/core/config.py#L9-L63)
- [backend/app/db/database.py](file://backend/app/db/database.py#L10-L37)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L5-L28)
- [backend/app/tasks.py](file://backend/app/tasks.py#L10-L21)

## Performance Considerations
- Database: enable pre-ping and tune pool recycle; monitor slow queries
- Redis: monitor memory and command latency; ensure task serialization
- External APIs: set timeouts; implement circuit breakers; cache results
- ML: batch predictions; persist model; limit explainer computation
- Celery: tune prefetch and worker limits; monitor task time limits

[No sources needed since this section provides general guidance]

## Troubleshooting Guide

### Step-by-Step Diagnostics

- Database connection failures
  - Command: docker-compose logs postgres
  - Check: POSTGRES_* variables and healthcheck
  - Fix: align credentials and expose port 5432

- API authentication errors
  - Command: curl -i -H "Authorization: Bearer <token>" http://localhost:8000/api/v1/auth/me
  - Check: JWT_SECRET_KEY and CORS origins
  - Fix: regenerate token with correct secret

- Docker container startup issues
  - Command: docker-compose ps and docker-compose logs
  - Check: depends_on with healthchecks and port conflicts
  - Fix: resolve port conflicts and missing env vars

- Performance bottlenecks
  - Command: docker stats and psql EXPLAIN ANALYZE
  - Check: query plans and Redis metrics
  - Fix: add indexes and scale workers

- Dispatch engine issues
  - Command: docker-compose logs celery
  - Check: external API keys and driver availability
  - Fix: provide API keys and activate drivers

- ML model problems
  - Command: inspect ml_model.pkl and logs
  - Check: training data and feature names
  - Fix: retrain model and reload explainer

- Frontend rendering issues
  - Command: browser devtools network tab
  - Check: NEXT_PUBLIC_API_URL and CORS
  - Fix: set correct API URL and tokens

- External API integration
  - Command: curl external endpoints with keys
  - Check: timeouts and quotas
  - Fix: increase timeouts and handle errors

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L40-L63)
- [backend/app/core/security.py](file://backend/app/core/security.py#L20-L47)
- [backend/app/services/external_apis.py](file://backend/app/services/external_apis.py#L37-L71)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L103-L166)
- [docker-compose.yml](file://docker-compose.yml#L104-L110)

### Development Environment Setup
- Backend
  - Create venv and install requirements
  - Start Postgres and Redis via Docker
  - Run migrations and seed database
  - Start Uvicorn server and Celery worker

- Frontend
  - Install dependencies
  - Start Next.js dev server

Validation:
- Run system tests to verify structure and components

**Section sources**
- [README.md](file://README.md#L125-L166)
- [test-system.py](file://test-system.py#L12-L41)

### Production Deployment Issues
- Environment variables
  - Provide DATABASE_URL, REDIS_URL, JWT_SECRET_KEY
  - Set API keys for traffic/weather if desired

- Scaling and monitoring
  - Scale Celery workers
  - Backup database regularly
  - Monitor logs and health endpoints

**Section sources**
- [README.md](file://README.md#L235-L283)
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md#L257-L288)

### Integration Problems with External APIs
- Symptoms: default factors used, warnings in logs
- Resolution: set valid API keys; verify network access; adjust timeouts

**Section sources**
- [backend/app/services/external_apis.py](file://backend/app/services/external_apis.py#L33-L35)

### Dispatch Engine Debugging
- Verify auto-assignment task runs
- Check driver availability and workload
- Ensure ML model is trained and loaded

**Section sources**
- [backend/app/tasks.py](file://backend/app/tasks.py#L97-L159)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L327-L350)

### Machine Learning Model Performance
- Retrain model when needed
- Validate feature engineering and saving/loading
- Generate SHAP explanations for predictions

**Section sources**
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L84-L101)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L310-L350)

### Frontend Rendering Issues
- Ensure NEXT_PUBLIC_API_URL matches backend
- Provide MAPBOX token
- Confirm CORS allows frontend origin

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L104-L110)
- [backend/app/main.py](file://backend/app/main.py#L29-L36)

### Common Configuration Mistakes
- Using placeholder secrets
- Mismatched allowed origins
- Incorrect database URLs
- Missing environment variables in compose

Resolution:
- Replace placeholders with secure values
- Align CORS and allowed hosts
- Use service names in DATABASE_URL
- Provide all required env vars

**Section sources**
- [backend/.env](file://backend/.env#L9-L9)
- [backend/app/core/config.py](file://backend/app/core/config.py#L40-L45)
- [docker-compose.yml](file://docker-compose.yml#L41-L45)

### Dependency Conflicts
- Ensure compatible versions of FastAPI, SQLAlchemy, Celery, XGBoost, SHAP
- Pin versions in requirements.txt
- Rebuild images after dependency changes

**Section sources**
- [test-system.py](file://test-system.py#L194-L206)

### Environment Variable Problems
- Missing keys cause fallbacks or degraded features
- Validate all keys before deployment
- Use separate prod env files

**Section sources**
- [backend/app/services/external_apis.py](file://backend/app/services/external_apis.py#L33-L35)
- [backend/.env](file://backend/.env#L11-L14)

## FAQ

Q1: What are the system requirements?
- Docker Desktop, Python 3.11+, Node.js 18+
- Ports 3000, 8000, 5432, 6379 available
- 8GB+ RAM recommended

Q2: How do I start the system quickly?
- docker-compose up -d
- docker-compose logs -f backend
- Access http://localhost:3000 and http://localhost:8000/docs

Q3: How do I reset the database?
- docker-compose down -v
- docker-compose up -d
- Migrations and seed run automatically

Q4: How do I scale Celery workers?
- docker-compose -f docker-compose.prod.yml up -d --scale celery=3

Q5: How do I back up the database?
- docker-compose exec postgres pg_dump -U omnifair omnifair > backup.sql

Q6: How do I trigger ML retraining?
- Call analytics endpoint or inspect model info

Q7: What are the feature limitations?
- Without API keys, traffic/weather use defaults
- Fairness-first optimization balances efficiency and equity

Q8: How do I migrate from development to production?
- Use production compose file and set secure environment variables
- Provide valid API keys for full functionality

Q9: How do I contribute?
- Fork, create feature branch, add tests, submit PR

Q10: Where can I get support?
- Review API docs, audit logs, and contact the team

**Section sources**
- [README.md](file://README.md#L78-L124)
- [README.md](file://README.md#L235-L283)
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md#L19-L61)
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md#L257-L288)
- [README.md](file://README.md#L284-L302)

## Conclusion
This guide provides practical, step-by-step solutions for the most common OmniFair AI deployment and operational issues. By following the diagnostics and resolutions here, you can quickly identify and fix problems across databases, authentication, containers, performance, dispatch engines, ML models, and frontend rendering. For deeper insights, consult the architecture and configuration references.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Escalation Procedures and Support Resources
- Internal escalation: team leads
- Community support: GitHub Discussions
- Documentation: API docs and audit logs

**Section sources**
- [README.md](file://README.md#L296-L302)

### Community Contribution Guidelines
- Fork repository
- Create feature branch
- Add tests
- Submit pull request

**Section sources**
- [README.md](file://README.md#L284-L291)