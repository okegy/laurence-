# Backend Architecture

<cite>
**Referenced Files in This Document**
- [app/main.py](file://app/main.py)
- [app/api/v1/api.py](file://app/api/v1/api.py)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py)
- [app/api/deps.py](file://app/api/deps.py)
- [app/core/config.py](file://app/core/config.py)
- [app/core/security.py](file://app/core/security.py)
- [app/db/session.py](file://app/db/session.py)
- [app/db/init_db.py](file://app/db/init_db.py)
- [app/db/base.py](file://app/db/base.py)
- [app/crud/base.py](file://app/crud/base.py)
- [app/models/driver.py](file://app/models/driver.py)
- [app/schemas/driver.py](file://app/schemas/driver.py)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py)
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

## Introduction
This document describes the backend architecture of the OmniFair AI FastAPI system. It covers the layered architecture (presentation, business logic, and data access), modular API design with versioned endpoints, dependency injection patterns, SQLAlchemy ORM modeling, configuration management, middleware stack, lifecycle and health checks, error handling, and the service layer composed of dispatch, fairness, difficulty, and pay engines.

## Project Structure
The backend is organized into clear layers and modules:
- Presentation Layer: FastAPI application and versioned routers with endpoint handlers
- Business Logic Layer: Service engines implementing domain logic
- Data Access Layer: SQLAlchemy ORM models, CRUD base, and database session management
- Configuration and Security: Environment-driven settings and JWT utilities
- Middleware and Lifecycle: CORS, authentication, startup initialization, and health endpoints

```mermaid
graph TB
subgraph "Presentation Layer"
M["app/main.py"]
V1["app/api/v1/api.py"]
EP["app/api/v1/endpoints/dispatch.py"]
DEPS["app/api/deps.py"]
end
subgraph "Business Logic Layer"
DIS["app/services/dispatch_engine.py"]
FAIR["app/services/fairness_engine.py"]
DIFF["app/services/difficulty_engine.py"]
end
subgraph "Data Access Layer"
CFG["app/core/config.py"]
SEC["app/core/security.py"]
SES["app/db/session.py"]
INIT["app/db/init_db.py"]
BASEMOD["app/db/base.py"]
CRUDBASE["app/crud/base.py"]
MODELS["app/models/driver.py"]
SCHEMAS["app/schemas/driver.py"]
end
M --> V1
V1 --> EP
EP --> DEPS
EP --> DIS
DIS --> FAIR
DIS --> DIFF
EP --> SES
DIS --> SES
FAIR --> SES
INIT --> SES
INIT --> BASEMOD
SES --> CFG
SES --> CRUDBASE
CRUDBASE --> MODELS
MODELS --> SCHEMAS
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L36)
- [app/api/v1/api.py](file://app/api/v1/api.py#L1-L13)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [app/api/deps.py](file://app/api/deps.py#L1-L77)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)
- [app/db/session.py](file://app/db/session.py#L1-L15)
- [app/db/init_db.py](file://app/db/init_db.py#L1-L27)
- [app/db/base.py](file://app/db/base.py#L1-L9)
- [app/crud/base.py](file://app/crud/base.py#L1-L55)
- [app/models/driver.py](file://app/models/driver.py#L1-L44)
- [app/schemas/driver.py](file://app/schemas/driver.py#L1-L40)
- [app/core/config.py](file://app/core/config.py#L1-L55)
- [app/core/security.py](file://app/core/security.py#L1-L28)

**Section sources**
- [app/main.py](file://app/main.py#L1-L36)
- [app/api/v1/api.py](file://app/api/v1/api.py#L1-L13)

## Core Components
- Application bootstrap and middleware: FastAPI app definition, CORS configuration, router registration, startup event, root and health endpoints
- Versioned API routing: Modular inclusion of endpoint routers under a versioned prefix
- Dependency injection: Database session provider and JWT-based authentication/authorization dependencies
- Configuration management: Environment-based settings for database, Redis, CORS, tokens, and superuser defaults
- Data access: SQLAlchemy engine/session creation, declarative base, and generic CRUD base
- Models and schemas: SQLAlchemy ORM models and Pydantic schemas for typed requests/responses
- Service engines: Dispatch, fairness, difficulty, and pay engines encapsulating business logic

**Section sources**
- [app/main.py](file://app/main.py#L1-L36)
- [app/api/v1/api.py](file://app/api/v1/api.py#L1-L13)
- [app/api/deps.py](file://app/api/deps.py#L1-L77)
- [app/core/config.py](file://app/core/config.py#L1-L55)
- [app/db/session.py](file://app/db/session.py#L1-L15)
- [app/db/base.py](file://app/db/base.py#L1-L9)
- [app/crud/base.py](file://app/crud/base.py#L1-L55)
- [app/models/driver.py](file://app/models/driver.py#L1-L44)
- [app/schemas/driver.py](file://app/schemas/driver.py#L1-L40)

## Architecture Overview
The system follows a layered architecture:
- Presentation Layer: FastAPI endpoints expose versioned APIs and delegate to service engines via dependency-injected database sessions
- Business Logic Layer: Service engines encapsulate dispatch optimization, fairness evaluation, difficulty scoring, and pay calculations
- Data Access Layer: SQLAlchemy ORM models define relationships; CRUD base provides reusable persistence operations; session factory supplies database connections

```mermaid
graph TB
Client["Client"]
App["FastAPI App<br/>app/main.py"]
Router["Versioned Router<br/>app/api/v1/api.py"]
Endpoint["Endpoint Handler<br/>app/api/v1/endpoints/dispatch.py"]
Deps["Dependencies<br/>app/api/deps.py"]
Service["Service Engines<br/>dispatch/fairness/difficulty/pay"]
DB["Database Session<br/>app/db/session.py"]
ORM["Models & CRUD<br/>app/db/base.py, app/crud/base.py, app/models/*, app/schemas/*"]
Client --> App
App --> Router
Router --> Endpoint
Endpoint --> Deps
Endpoint --> Service
Service --> DB
DB --> ORM
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L36)
- [app/api/v1/api.py](file://app/api/v1/api.py#L1-L13)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [app/api/deps.py](file://app/api/deps.py#L1-L77)
- [app/db/session.py](file://app/db/session.py#L1-L15)
- [app/db/base.py](file://app/db/base.py#L1-L9)
- [app/crud/base.py](file://app/crud/base.py#L1-L55)
- [app/models/driver.py](file://app/models/driver.py#L1-L44)
- [app/schemas/driver.py](file://app/schemas/driver.py#L1-L40)

## Detailed Component Analysis

### Presentation Layer: FastAPI Application and Endpoints
- Application initialization sets OpenAPI URL, CORS middleware, registers versioned router, and defines startup and health endpoints
- Versioned router aggregates modular endpoint groups under a shared prefix
- Endpoint handlers validate inputs, enforce authorization, and orchestrate service engines with injected database sessions

```mermaid
sequenceDiagram
participant C as "Client"
participant A as "FastAPI App<br/>app/main.py"
participant R as "Router<br/>app/api/v1/api.py"
participant E as "Endpoint<br/>app/api/v1/endpoints/dispatch.py"
participant D as "Dependencies<br/>app/api/deps.py"
participant S as "Service<br/>dispatch_engine.py"
C->>A : HTTP Request
A->>R : Route by prefix
R->>E : Dispatch to handler
E->>D : Resolve DB session and auth
D-->>E : Session and user
E->>S : Call service with context/constraints
S-->>E : Result
E-->>C : JSON Response
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L36)
- [app/api/v1/api.py](file://app/api/v1/api.py#L1-L13)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [app/api/deps.py](file://app/api/deps.py#L1-L77)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)

**Section sources**
- [app/main.py](file://app/main.py#L1-L36)
- [app/api/v1/api.py](file://app/api/v1/api.py#L1-L13)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [app/api/deps.py](file://app/api/deps.py#L1-L77)

### Business Logic Layer: Service Engines
- Dispatch Engine: Multi-objective optimization combining distance, fairness, fatigue, difficulty, and urgency; produces assignment candidates and pay estimates
- Fairness Engine: Tracks driver workload history, computes fatigue and fairness index, and generates recommendations
- Difficulty Engine: Scores delivery difficulty considering package, distance, accessibility, traffic, weather, and timing
- Pay Engine: Calculates base and final pay with contextual bonuses

```mermaid
classDiagram
class DispatchEngine {
+optimize_assignments()
+create_assignments()
-_evaluate_assignment_candidate()
-_calculate_cost_matrix()
-_solve_assignment_problem()
}
class FairnessEngine {
+calculate_driver_fairness()
+update_fairness_metrics()
+get_team_fairness_summary()
-_calculate_fairness_factors()
-_calculate_fairness_index()
}
class DifficultyEngine {
+calculate_difficulty()
-_calculate_package_difficulty()
-_calculate_distance_difficulty()
-_calculate_accessibility_difficulty()
-_calculate_traffic_difficulty()
-_calculate_weather_difficulty()
-_calculate_timing_difficulty()
}
class PayEngine {
+calculate_pay()
}
DispatchEngine --> FairnessEngine : "uses"
DispatchEngine --> DifficultyEngine : "uses"
```

**Diagram sources**
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L67-L578)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)

**Section sources**
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)

### Data Access Layer: SQLAlchemy ORM and CRUD
- Declarative base imports all models for Alembic and runtime
- Generic CRUD base provides get/get_multi/create/update/remove operations
- Models define relationships and enums; schemas define Pydantic models for serialization and validation
- Session factory creates engine and scoped sessions; Redis client configured via settings

```mermaid
classDiagram
class Base {
<<declarative_base>>
}
class CRUDBase~ModelType, CreateSchemaType, UpdateSchemaType~ {
+get(db, id)
+get_multi(db, skip, limit)
+create(db, obj_in)
+update(db, db_obj, obj_in)
+remove(db, id)
}
class Driver {
+id
+user_id
+name
+status
+assignments
+fairness_metrics
}
CRUDBase <|-- CRUDUser
CRUDBase <|-- CRUDDriver
CRUDBase <|-- CRUDDelivery
CRUDBase <|-- CRUDAssignment
Driver --> User : "back_populates"
Driver --> Assignment : "back_populates"
Driver --> FairnessMetric : "back_populates"
```

**Diagram sources**
- [app/db/base.py](file://app/db/base.py#L1-L9)
- [app/crud/base.py](file://app/crud/base.py#L1-L55)
- [app/models/driver.py](file://app/models/driver.py#L1-L44)
- [app/schemas/driver.py](file://app/schemas/driver.py#L1-L40)

**Section sources**
- [app/db/base.py](file://app/db/base.py#L1-L9)
- [app/crud/base.py](file://app/crud/base.py#L1-L55)
- [app/models/driver.py](file://app/models/driver.py#L1-L44)
- [app/schemas/driver.py](file://app/schemas/driver.py#L1-L40)
- [app/db/session.py](file://app/db/session.py#L1-L15)

### Configuration Management and Security
- Settings: Environment-driven configuration for database URI, Redis, CORS origins, tokens, and initial superuser
- Security: JWT utilities for token creation and password hashing/verification

```mermaid
flowchart TD
Env[".env"] --> Settings["Settings<br/>app/core/config.py"]
Settings --> DBURI["SQLALCHEMY_DATABASE_URI"]
Settings --> CORS["BACKEND_CORS_ORIGINS"]
Settings --> TokenCfg["ACCESS_TOKEN_EXPIRE_MINUTES"]
Settings --> Superuser["FIRST_SUPERUSER / PASSWORD"]
Settings --> RedisCfg["REDIS_HOST/PORT/DB"]
Settings --> Secret["SECRET_KEY"]
Secret --> JWT["create_access_token()<br/>app/core/security.py"]
```

**Diagram sources**
- [app/core/config.py](file://app/core/config.py#L1-L55)
- [app/core/security.py](file://app/core/security.py#L1-L28)

**Section sources**
- [app/core/config.py](file://app/core/config.py#L1-L55)
- [app/core/security.py](file://app/core/security.py#L1-L28)

### Middleware Stack and Lifecycle
- CORS: Enabled based on environment configuration
- Authentication: JWT bearer dependency validates tokens against secret key and algorithm
- Startup: Initializes database tables and seeds the first superuser
- Health: Basic GET health endpoint

```mermaid
flowchart TD
Start(["App Startup"]) --> InitDB["init_db()<br/>app/db/init_db.py"]
InitDB --> Tables["Create tables if needed<br/>app/db/base.py"]
Tables --> Seed["Seed superuser if missing<br/>app/db/init_db.py"]
Seed --> Ready(["Application Ready"])
```

**Diagram sources**
- [app/main.py](file://app/main.py#L26-L28)
- [app/db/init_db.py](file://app/db/init_db.py#L8-L27)
- [app/db/base.py](file://app/db/base.py#L1-L9)

**Section sources**
- [app/main.py](file://app/main.py#L1-L36)
- [app/db/init_db.py](file://app/db/init_db.py#L1-L27)

### Error Handling Strategies
- Endpoint-level validation and HTTP exceptions for invalid inputs, unauthorized access, inactive users, and missing resources
- Dependency-level credential decoding/validation and role checks
- Service-level fallbacks and error logging for fairness computations

**Section sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L138)
- [app/api/deps.py](file://app/api/deps.py#L22-L77)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L564-L578)

## Dependency Analysis
The system exhibits clean separation of concerns with explicit dependencies:
- Presentation depends on business logic and dependencies
- Business logic depends on data access and each other (dispatch uses fairness and difficulty)
- Data access depends on configuration and SQLAlchemy
- Dependencies depend on configuration and security utilities

```mermaid
graph LR
Presentation["Presentation<br/>app/main.py, api/v1/*"] --> Business["Business Logic<br/>services/*"]
Business --> Data["Data Access<br/>db/*, models/*, schemas/*"]
Data --> Config["Configuration<br/>core/config.py"]
Presentation --> Deps["Dependencies<br/>api/deps.py"]
Deps --> Security["Security<br/>core/security.py"]
Deps --> Data
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L36)
- [app/api/v1/api.py](file://app/api/v1/api.py#L1-L13)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [app/api/deps.py](file://app/api/deps.py#L1-L77)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)
- [app/db/session.py](file://app/db/session.py#L1-L15)
- [app/db/base.py](file://app/db/base.py#L1-L9)
- [app/crud/base.py](file://app/crud/base.py#L1-L55)
- [app/models/driver.py](file://app/models/driver.py#L1-L44)
- [app/schemas/driver.py](file://app/schemas/driver.py#L1-L40)
- [app/core/config.py](file://app/core/config.py#L1-L55)
- [app/core/security.py](file://app/core/security.py#L1-L28)

**Section sources**
- [app/api/deps.py](file://app/api/deps.py#L1-L77)
- [app/db/session.py](file://app/db/session.py#L1-L15)
- [app/core/config.py](file://app/core/config.py#L1-L55)

## Performance Considerations
- Dispatch optimization uses a greedy assignment approach with a cost matrix; consider scaling to larger datasets with more sophisticated algorithms
- Fairness computation aggregates recent assignments; caching or periodic updates can reduce repeated computation
- Difficulty scoring is deterministic and lightweight; keep external condition fetches efficient
- Database queries should leverage indexes on frequently filtered fields (status, priority, timestamps)
- Session pooling and connection reuse are handled by SQLAlchemy; monitor pool sizes and timeouts

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- CORS errors: Verify BACKEND_CORS_ORIGINS matches the frontend origin
- Authentication failures: Confirm SECRET_KEY correctness and token algorithm alignment
- Database connectivity: Validate SQLALCHEMY_DATABASE_URI and network access
- Missing tables: Run migrations or ensure init_db creates tables on startup
- Health checks: Confirm GET /health returns healthy status after startup

**Section sources**
- [app/core/config.py](file://app/core/config.py#L10-L20)
- [app/core/security.py](file://app/core/security.py#L9-L22)
- [app/db/session.py](file://app/db/session.py#L6-L7)
- [app/db/init_db.py](file://app/db/init_db.py#L8-L12)
- [app/main.py](file://app/main.py#L34-L36)

## Conclusion
The backend employs a clean, layered architecture with strong separation between presentation, business logic, and data access. Versioned endpoints, dependency injection, and environment-driven configuration support maintainability and scalability. The service engines encapsulate complex dispatch, fairness, and difficulty logic, while SQLAlchemy ORM and generic CRUD provide robust persistence. The middleware stack, lifecycle hooks, and health checks complete a production-ready foundation.