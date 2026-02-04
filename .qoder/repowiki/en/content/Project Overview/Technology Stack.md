# Technology Stack

<cite>
**Referenced Files in This Document**
- [requirements.txt](file://backend/requirements.txt)
- [package.json](file://frontend/package.json)
- [docker-compose.yml](file://docker-compose.yml)
- [Dockerfile](file://backend/Dockerfile)
- [Dockerfile](file://frontend/Dockerfile)
- [main.py](file://backend/app/main.py)
- [database.py](file://backend/app/db/database.py)
- [celery_app.py](file://backend/app/celery_app.py)
- [ml_service.py](file://backend/app/services/ml_service.py)
- [external_apis.py](file://backend/app/services/external_apis.py)
- [api.ts](file://frontend/src/lib/api.ts)
- [tailwind.config.js](file://frontend/tailwind.config.js)
- [layout.tsx](file://frontend/src/app/layout.tsx)
- [providers.tsx](file://frontend/src/components/providers.tsx)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Backend Technology Stack](#backend-technology-stack)
3. [Frontend Technology Stack](#frontend-technology-stack)
4. [Infrastructure and Deployment](#infrastructure-and-deployment)
5. [Technology Rationale and Compatibility](#technology-rationale-and-compatibility)
6. [Performance, Scalability, and Explainability](#performance-scalability-and-explainability)
7. [Conclusion](#conclusion)

## Introduction
This document presents the technology stack for OmniFair AI’s full-stack architecture. It covers backend technologies (FastAPI, SQLAlchemy, XGBoost/SHAP, Redis/Celery), frontend technologies (Next.js, React, TypeScript, TailwindCSS, Mapbox), infrastructure components (PostgreSQL, Redis, Docker), and external integrations (traffic and weather APIs). It also explains the rationale behind each choice, version compatibility, and how the stack supports performance, scalability, and explainability.

## Backend Technology Stack
The backend is a Python-based FastAPI application with a robust data layer, background processing, and machine learning capabilities.

- Web framework and ASGI server
  - FastAPI for high-performance, standards-based API development with automatic OpenAPI documentation
  - Uvicorn as the ASGI server
  - Version alignment: FastAPI 0.104.1, Uvicorn 0.24.0

- Database and ORM
  - SQLAlchemy 2.x for type-safe ORM, connection pooling, and declarative models
  - Alembic for database migrations
  - PostgreSQL via psycopg2-binary for production-grade relational storage

- Caching and background processing
  - Redis for caching and Celery broker/backend for asynchronous task processing
  - Celery worker and scheduler orchestrated via docker-compose

- Authentication and security
  - python-jose for JWT cryptography, passlib with bcrypt for secure password hashing, python-decouple for environment configuration

- HTTP clients and utilities
  - httpx and requests for external API communication and HTTP operations
  - python-dateutil and pytz for timezone-aware date/time handling

- Machine learning and explainability
  - scikit-learn, XGBoost, SHAP, pandas, and numpy for training, inference, and explainable AI
  - Pydantic and Pydantic Settings for data validation and settings management

- Development and testing
  - pytest, pytest-asyncio, black, and isort for quality and formatting

**Section sources**
- [requirements.txt](file://backend/requirements.txt#L1-L43)
- [main.py](file://backend/app/main.py#L1-L85)
- [database.py](file://backend/app/db/database.py#L1-L37)
- [celery_app.py](file://backend/app/celery_app.py#L1-L28)
- [ml_service.py](file://backend/app/services/ml_service.py#L1-L360)
- [external_apis.py](file://backend/app/services/external_apis.py#L1-L234)

## Frontend Technology Stack
The frontend is a modern Next.js application built with React and TypeScript, styled with TailwindCSS and integrated with mapping and charting libraries.

- Framework and runtime
  - Next.js 14 for React SSR/SSG, routing, and API routes
  - React 18 with React DOM for component rendering
  - TypeScript 5 for type safety and developer experience

- Styling and UI primitives
  - TailwindCSS 3 with form and animation plugins for utility-first styling
  - Radix UI components (slots, dialogs, dropdowns, selects, tabs, toasts) for accessible UI
  - Lucide React icons and clsx/tailwind-merge for iconography and class merging

- HTTP client and state
  - Axios for API communication
  - react-query for server state management and caching
  - Zustand for lightweight local state management

- Mapping and visualization
  - mapbox-gl and @mapbox/mapbox-gl-geocoder for interactive maps and geocoding
  - Recharts for data visualization

- Tooling and types
  - ESLint and TypeScript configuration for linting and type checking
  - @types packages for Node, React, and Mapbox

**Section sources**
- [package.json](file://frontend/package.json#L1-L50)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)

## Infrastructure and Deployment
OmniFair AI uses Docker Compose to orchestrate PostgreSQL, Redis, the FastAPI backend, Celery workers/scheduler, and the Next.js frontend.

- PostgreSQL
  - Version 15 with persistent volume for data durability
  - Health checks and initialization via init script

- Redis
  - Version 7 Alpine for in-memory caching and task queue
  - Persistent volume for snapshotting

- FastAPI Backend
  - Python 3.11 slim image with gcc/g++ and libpq-dev for psycopg2
  - Non-root user for security; exposed port 8000
  - Uvicorn runs the FastAPI app with hot reload in development

- Celery
  - Celery worker and beat services using the same backend image
  - Configured with JSON serialization, UTC timezone, and task limits

- Next.js Frontend
  - Node 18 Alpine image with production dependencies installed
  - Builds statically and serves with Next.js start in production
  - Exposed port 3000

- Environment configuration
  - External API keys for HERE Maps and OpenWeather are injected via environment variables
  - JWT secret and Mapbox token are configurable for frontend

```mermaid
graph TB
subgraph "Docker Compose Services"
PG["PostgreSQL 15"]
RD["Redis 7"]
BE["FastAPI Backend<br/>Python 3.11"]
CW["Celery Worker"]
CB["Celery Beat"]
FE["Next.js Frontend<br/>Node 18"]
end
FE --> |"HTTP requests"| BE
BE --> PG
BE --> RD
CW --> RD
CB --> RD
BE --> |"External APIs"| EXT["HERE Maps<br/>OpenWeather"]
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L1-L116)
- [Dockerfile](file://backend/Dockerfile#L1-L27)
- [Dockerfile](file://frontend/Dockerfile#L1-L21)

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L1-L116)
- [Dockerfile](file://backend/Dockerfile#L1-L27)
- [Dockerfile](file://frontend/Dockerfile#L1-L21)

## Technology Rationale and Compatibility
- FastAPI and ASGI
  - Provides excellent performance, automatic OpenAPI/Swagger, and Pydantic integration for robust request validation
  - Compatible with Uvicorn for production-grade ASGI serving

- SQLAlchemy 2.x
  - Modern ORM with type hints and strong typing support
  - Pool pre-ping and recycle reduce stale connections; integrates cleanly with FastAPI dependency injection

- XGBoost + SHAP
  - XGBoost delivers strong tabular regression performance; SHAP enables local and global explanations for transparency and trust
  - Scikit-learn preprocessing and metrics ensure reproducible training pipelines

- Redis + Celery
  - Redis provides low-latency caching and task queuing; Celery handles background jobs reliably with JSON serialization and UTC timezone
  - Worker limits and prefetch controls improve throughput and stability

- Next.js + React + TypeScript
  - Next.js 14 offers efficient builds, ISR/SSR, and API routes; TypeScript ensures safer development
  - TailwindCSS enables rapid UI iteration with utility-first CSS

- Mapbox integration
  - mapbox-gl and geocoder provide interactive mapping and geocoding for route visualization and location search

- External APIs
  - HERE Maps for traffic-aware routing; OpenWeather for weather impact modeling
  - Async HTTPX clients minimize latency and improve reliability

**Section sources**
- [requirements.txt](file://backend/requirements.txt#L1-L43)
- [package.json](file://frontend/package.json#L1-L50)
- [ml_service.py](file://backend/app/services/ml_service.py#L1-L360)
- [external_apis.py](file://backend/app/services/external_apis.py#L1-L234)

## Performance, Scalability, and Explainability
- Performance
  - FastAPI’s async-friendly design and Uvicorn enable high concurrency and low latency
  - SQLAlchemy connection pooling and Redis caching reduce database and computation bottlenecks
  - Asynchronous external API calls prevent blocking during traffic and weather fetches

- Scalability
  - Docker Compose supports horizontal scaling of Celery workers and Redis replicas
  - PostgreSQL 15 with health checks and persistent volumes ensures reliable persistence
  - Next.js static build and CDN-ready deployment improve frontend scalability

- Explainability
  - XGBoost model with SHAP provides feature contributions and human-readable explanations for predictions
  - Model training and evaluation metrics (MSE/R²) are tracked; periodic retraining keeps explanations accurate
  - Traffic and weather factors are surfaced alongside predictions for contextual interpretability

```mermaid
flowchart TD
Start(["Delivery Request"]) --> Fetch["Fetch Traffic & Weather Factors"]
Fetch --> Predict["XGBoost Prediction + SHAP Explanation"]
Predict --> Decision["Dispatch Decision"]
Decision --> Cache["Cache Results in Redis"]
Cache --> End(["Return Response"])
```

**Diagram sources**
- [external_apis.py](file://backend/app/services/external_apis.py#L1-L234)
- [ml_service.py](file://backend/app/services/ml_service.py#L1-L360)

**Section sources**
- [main.py](file://backend/app/main.py#L1-L85)
- [database.py](file://backend/app/db/database.py#L1-L37)
- [celery_app.py](file://backend/app/celery_app.py#L1-L28)
- [ml_service.py](file://backend/app/services/ml_service.py#L1-L360)
- [external_apis.py](file://backend/app/services/external_apis.py#L1-L234)

## Conclusion
OmniFair AI’s technology stack balances performance, scalability, and explainability. The backend leverages FastAPI, SQLAlchemy, Redis, Celery, and XGBoost/SHAP to deliver responsive, fair, and interpretable decisions. The frontend uses Next.js, React, TypeScript, and TailwindCSS with Mapbox for a modern, accessible user experience. Docker Compose streamlines deployment and operational reliability across environments.