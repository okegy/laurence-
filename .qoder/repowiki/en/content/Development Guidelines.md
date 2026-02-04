# Development Guidelines

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [SYSTEM_OVERVIEW.md](file://SYSTEM_OVERVIEW.md)
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md)
- [app/main.py](file://app/main.py)
- [backend/app/main.py](file://backend/app/main.py)
- [app/api/v1/api.py](file://app/api/v1/api.py)
- [backend/app/api/v1/api.py](file://backend/app/api/v1/api.py)
- [app/api/v1/endpoints/auth.py](file://app/api/v1/endpoints/auth.py)
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py)
- [app/models/user.py](file://app/models/user.py)
- [backend/app/models/user.py](file://backend/app/models/user.py)
- [app/schemas/user.py](file://app/schemas/user.py)
- [app/core/config.py](file://app/core/config.py)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [requirements.txt](file://requirements.txt)
- [backend/requirements.txt](file://backend/requirements.txt)
- [frontend/package.json](file://frontend/package.json)
- [tests/test_difficulty_engine.py](file://tests/test_difficulty_engine.py)
- [test-system.py](file://test-system.py)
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
This document defines the development guidelines for OmniFair AI, covering coding standards, architectural principles, and development practices across the backend (Python/FastAPI), database (SQLAlchemy/Alembic), machine learning (XGBoost/SHAP), and frontend (TypeScript/Next.js). It also documents the Git workflow, testing procedures, performance and security practices, and contribution guidelines.

## Project Structure
OmniFair AI follows a modular, layered architecture:
- Backend: FastAPI application with API versioning, dependency injection, and CRUD services
- Database: SQLAlchemy models with Alembic migrations
- Machine Learning: XGBoost/SHAP pipeline integrated into services
- Frontend: Next.js with TypeScript, Zustand for state, and ShadCN UI/Tailwind
- DevOps: Docker/Docker Compose, environment-driven configuration, and health checks

```mermaid
graph TB
subgraph "Backend"
A_main["FastAPI App<br/>app/main.py"]
A_api["API Router<br/>app/api/v1/api.py"]
A_auth["Auth Endpoints<br/>app/api/v1/endpoints/auth.py"]
A_cfg["Settings<br/>app/core/config.py"]
end
subgraph "Backend (Full)"
B_main["FastAPI App<br/>backend/app/main.py"]
B_api["API Router<br/>backend/app/api/v1/api.py"]
B_auth["Auth Endpoints<br/>backend/app/api/v1/endpoints/auth.py"]
B_cfg["Settings<br/>backend/app/core/config.py"]
end
subgraph "Frontend"
FE_pkg["Dependencies<br/>frontend/package.json"]
end
A_main --> A_api --> A_auth
B_main --> B_api --> B_auth
A_cfg --> A_main
B_cfg --> B_main
FE_pkg --> B_main
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L36)
- [backend/app/main.py](file://backend/app/main.py#L1-L85)
- [app/api/v1/api.py](file://app/api/v1/api.py#L1-L13)
- [backend/app/api/v1/api.py](file://backend/app/api/v1/api.py#L1-L16)
- [app/api/v1/endpoints/auth.py](file://app/api/v1/endpoints/auth.py#L1-L41)
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L1-L120)
- [app/core/config.py](file://app/core/config.py#L1-L55)
- [backend/app/core/config.py](file://backend/app/core/config.py#L1-L63)
- [frontend/package.json](file://frontend/package.json#L1-L50)

**Section sources**
- [README.md](file://README.md#L10-L30)
- [SYSTEM_OVERVIEW.md](file://SYSTEM_OVERVIEW.md#L7-L40)
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md#L62-L92)

## Core Components
- FastAPI application initialization, CORS, and health endpoints
- Central API router aggregating endpoint routers
- Authentication endpoints with token creation and user retrieval
- Configuration management via Pydantic settings
- SQLAlchemy models and schemas for typed data exchange
- Frontend dependencies and tooling (Next.js, TypeScript, Zustand)

Key implementation patterns:
- Centralized settings via environment-driven configuration
- Modular API routing with versioned prefixes
- Strong typing with Pydantic models and SQLAlchemy ORM
- Logging and structured health checks

**Section sources**
- [app/main.py](file://app/main.py#L1-L36)
- [backend/app/main.py](file://backend/app/main.py#L16-L82)
- [app/api/v1/api.py](file://app/api/v1/api.py#L1-L13)
- [backend/app/api/v1/api.py](file://backend/app/api/v1/api.py#L1-L16)
- [app/api/v1/endpoints/auth.py](file://app/api/v1/endpoints/auth.py#L14-L34)
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)
- [app/core/config.py](file://app/core/config.py#L5-L54)
- [backend/app/core/config.py](file://backend/app/core/config.py#L9-L62)
- [app/models/user.py](file://app/models/user.py#L10-L24)
- [backend/app/models/user.py](file://backend/app/models/user.py#L11-L32)
- [app/schemas/user.py](file://app/schemas/user.py#L1-L33)
- [frontend/package.json](file://frontend/package.json#L1-L50)

## Architecture Overview
The system is composed of:
- Backend API (FastAPI) with authentication, CRUD, and ML-enabled endpoints
- PostgreSQL for persistence and Alembic for migrations
- Redis for caching and Celery for background jobs
- Next.js frontend with TypeScript, Zustand, and UI components
- External integrations for traffic/weather data

```mermaid
graph TB
Client["Frontend (Next.js)<br/>frontend/package.json"]
API["FastAPI Backend<br/>backend/app/main.py"]
AuthEP["Auth Endpoints<br/>backend/app/api/v1/endpoints/auth.py"]
DB["PostgreSQL"]
Redis["Redis"]
Celery["Celery Workers"]
Client --> API
API --> AuthEP
API --> DB
API --> Redis
Celery --> DB
Celery --> Redis
```

**Diagram sources**
- [backend/app/main.py](file://backend/app/main.py#L20-L48)
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L23-L97)
- [backend/app/api/v1/api.py](file://backend/app/api/v1/api.py#L7-L16)
- [frontend/package.json](file://frontend/package.json#L12-L49)

**Section sources**
- [README.md](file://README.md#L10-L30)
- [SYSTEM_OVERVIEW.md](file://SYSTEM_OVERVIEW.md#L9-L25)
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md#L64-L92)

## Detailed Component Analysis

### Backend API and Routing Standards
- Use a central API router to include all endpoint routers with consistent prefixes and tags
- Keep endpoint functions small, focused, and decorated with appropriate HTTP methods
- Validate inputs using Pydantic models and return typed responses
- Centralize CORS configuration and health checks

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI App"
participant Router as "API Router"
participant AuthEP as "Auth Endpoints"
Client->>API : "POST /api/v1/auth/login"
API->>Router : "Route to auth"
Router->>AuthEP : "Dispatch login()"
AuthEP-->>API : "Token response"
API-->>Client : "JSON response"
```

**Diagram sources**
- [backend/app/main.py](file://backend/app/main.py#L38-L39)
- [backend/app/api/v1/api.py](file://backend/app/api/v1/api.py#L12-L15)
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)

**Section sources**
- [app/api/v1/api.py](file://app/api/v1/api.py#L1-L13)
- [backend/app/api/v1/api.py](file://backend/app/api/v1/api.py#L1-L16)
- [app/api/v1/endpoints/auth.py](file://app/api/v1/endpoints/auth.py#L14-L34)
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)

### Authentication and Security Patterns
- Use OAuth2 password flow with hashed passwords and JWT tokens
- Enforce role-based access control via user roles
- Validate credentials securely and handle inactive users
- Centralize token creation and expiration configuration

```mermaid
flowchart TD
Start(["Login Request"]) --> FetchUser["Fetch user by email/username"]
FetchUser --> VerifyPwd{"Verify password"}
VerifyPwd --> |Fail| Err401["HTTP 401 Unauthorized"]
VerifyPwd --> |Pass| Active{"User active?"}
Active --> |No| Err400["HTTP 400 Inactive user"]
Active --> |Yes| CreateToken["Create access token with expiry"]
CreateToken --> ReturnToken["Return token payload"]
```

**Diagram sources**
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)
- [backend/app/models/user.py](file://backend/app/models/user.py#L16-L32)

**Section sources**
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L23-L97)
- [backend/app/models/user.py](file://backend/app/models/user.py#L11-L32)
- [app/models/user.py](file://app/models/user.py#L10-L24)

### Database and ORM Standards
- Define models with SQLAlchemy declarative base and enums for roles
- Use Pydantic schemas for API serialization and validation
- Centralize database configuration and connection settings
- Use Alembic for migrations and keep schema changes versioned

```mermaid
classDiagram
class UserModel {
+int id
+string email
+string username
+string hashed_password
+UserRole role
+boolean is_active
+DateTime created_at
+DateTime updated_at
}
class UserRole {
<<enum>>
+ADMIN
+DISPATCHER
+DRIVER
}
UserModel --> UserRole : "uses"
```

**Diagram sources**
- [backend/app/models/user.py](file://backend/app/models/user.py#L16-L32)
- [backend/app/models/user.py](file://backend/app/models/user.py#L11-L14)

**Section sources**
- [app/models/user.py](file://app/models/user.py#L10-L24)
- [backend/app/models/user.py](file://backend/app/models/user.py#L16-L32)
- [app/schemas/user.py](file://app/schemas/user.py#L1-L33)
- [app/core/config.py](file://app/core/config.py#L23-L40)
- [backend/app/core/config.py](file://backend/app/core/config.py#L29-L33)

### Machine Learning Integration Standards
- Use XGBoost regressor with SHAP for explainable predictions
- Maintain model settings in configuration (update intervals, sample sizes)
- Log SHAP explanations and feature importance for auditability
- Retrain models periodically based on new data

```mermaid
flowchart TD
Data["Training Data"] --> Train["Train XGBoost Model"]
Train --> SHAPCalc["Compute SHAP Values"]
SHAPCalc --> Store["Store Model & Explanations"]
Store --> Predict["Serve Predictions"]
Predict --> Explain["Generate SHAP Explanations"]
Explain --> Audit["Log for Compliance"]
```

**Diagram sources**
- [backend/app/core/config.py](file://backend/app/core/config.py#L47-L50)
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md#L84-L88)

**Section sources**
- [backend/requirements.txt](file://backend/requirements.txt#L24-L29)
- [backend/app/core/config.py](file://backend/app/core/config.py#L47-L61)
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md#L84-L88)

### Frontend Development Guidelines (TypeScript/Next.js)
- Use Next.js with TypeScript for type-safe components
- Employ Zustand for lightweight global state management
- Style with TailwindCSS and ShadCN UI primitives
- Manage API calls via Axios and form validation with Zod and react-hook-form
- Keep components modular and reusable

```mermaid
graph LR
Next["Next.js App"]
TS["TypeScript"]
Zustand["Zustand Store"]
UI["ShadCN UI + Tailwind"]
API["Axios + Zod Validation"]
Next --> TS
Next --> Zustand
Next --> UI
Next --> API
```

**Diagram sources**
- [frontend/package.json](file://frontend/package.json#L12-L49)

**Section sources**
- [frontend/package.json](file://frontend/package.json#L1-L50)

### Configuration and Environment Management
- Use Pydantic settings with environment files for all secrets and URLs
- Define CORS/hosts, database, Redis, and ML parameters centrally
- Separate development and production configurations

**Section sources**
- [app/core/config.py](file://app/core/config.py#L5-L54)
- [backend/app/core/config.py](file://backend/app/core/config.py#L9-L62)
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md#L224-L255)

### Logging and Health Checks
- Initialize logging at application startup
- Provide health endpoints that validate database connectivity
- Log startup/shutdown events and errors

**Section sources**
- [backend/app/main.py](file://backend/app/main.py#L16-L18)
- [backend/app/main.py](file://backend/app/main.py#L41-L53)
- [backend/app/main.py](file://backend/app/main.py#L64-L81)

## Dependency Analysis
- Backend dependencies include FastAPI, SQLAlchemy, Alembic, Redis, Celery, XGBoost, SHAP, and Pydantic
- Frontend dependencies include Next.js, React, TypeScript, TailwindCSS, Zustand, Axios, and Recharts
- Tests use pytest and httpx for API testing

```mermaid
graph TB
R_be["Backend reqs<br/>backend/requirements.txt"]
R_fe["Frontend reqs<br/>frontend/package.json"]
T_py["Tests<br/>pytest + httpx"]
R_be --> T_py
R_fe --> T_py
```

**Diagram sources**
- [backend/requirements.txt](file://backend/requirements.txt#L1-L43)
- [requirements.txt](file://requirements.txt#L1-L15)
- [frontend/package.json](file://frontend/package.json#L45-L49)

**Section sources**
- [backend/requirements.txt](file://backend/requirements.txt#L1-L43)
- [requirements.txt](file://requirements.txt#L1-L15)
- [frontend/package.json](file://frontend/package.json#L45-L49)

## Performance Considerations
- Use Redis for caching and session management to reduce database load
- Offload heavy computations to Celery workers
- Keep API endpoints stateless and leverage database connection pooling
- Monitor response times and fairness metrics; aim for sub-second assignment times

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Use health endpoints to verify service status and database connectivity
- Check logs via Docker Compose for startup/shutdown and error traces
- Validate environment variables and API keys for external services
- Run system tests to confirm end-to-end functionality

**Section sources**
- [backend/app/main.py](file://backend/app/main.py#L64-L81)
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md#L38-L48)
- [test-system.py](file://test-system.py)

## Conclusion
These guidelines establish a consistent, scalable development process for OmniFair AI. By adhering to FastAPI best practices, SQLAlchemy patterns, ML explainability standards, and frontend conventions, contributors can maintain high-quality, secure, and observable code across the stack.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Python Development Workflow (FastAPI + SQLAlchemy + ML)
- Use Pydantic models for request/response validation
- Keep CRUD operations in dedicated modules and reuse dependencies
- Centralize configuration via settings and environment files
- Integrate XGBoost/SHAP with clear logging and audit trails
- Write unit and integration tests with pytest

**Section sources**
- [app/api/v1/endpoints/auth.py](file://app/api/v1/endpoints/auth.py#L14-L34)
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)
- [app/core/config.py](file://app/core/config.py#L5-L54)
- [backend/app/core/config.py](file://backend/app/core/config.py#L9-L62)
- [tests/test_difficulty_engine.py](file://tests/test_difficulty_engine.py)

### Git Workflow, Branching, and Pull Requests
- Fork the repository and create feature branches from main
- Add tests for new features and bug fixes
- Submit pull requests with clear descriptions and references to issues
- Ensure CI passes and code reviews are completed before merging

**Section sources**
- [README.md](file://README.md#L284-L291)

### Development Environment Setup and Local Testing
- Backend: create venv, install requirements, start Postgres/Redis, run migrations, seed DB, start Uvicorn and Celery worker
- Frontend: install dependencies and start Next.js dev server
- Run system tests and health checks after startup

**Section sources**
- [README.md](file://README.md#L125-L166)
- [DEMO](file://run_demo.py)

### Security Coding Practices
- Use bcrypt for password hashing and JWT for secure tokens
- Enforce role-based access control and validate inputs rigorously
- Store secrets in environment files and avoid committing sensitive data
- Apply CORS policies and rate-limiting where applicable

**Section sources**
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L11-L16)
- [backend/app/core/config.py](file://backend/app/core/config.py#L22-L27)

### Documentation Standards
- Keep API documentation auto-generated via FastAPI OpenAPI/Swagger
- Maintain README, SYSTEM_OVERVIEW, and DEPLOYMENT_GUIDE for high-level context
- Include inline docstrings for modules and functions where helpful

**Section sources**
- [app/main.py](file://app/main.py#L7-L12)
- [backend/app/main.py](file://backend/app/main.py#L21-L27)
- [README.md](file://README.md#L1-L30)
- [SYSTEM_OVERVIEW.md](file://SYSTEM_OVERVIEW.md#L1-L20)
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md#L1-L20)