# API Routing System

<cite>
**Referenced Files in This Document**
- [main.py](file://app/main.py)
- [api.py](file://app/api/v1/api.py)
- [deps.py](file://app/api/deps.py)
- [config.py](file://app/core/config.py)
- [security.py](file://app/core/security.py)
- [auth.py](file://app/api/v1/endpoints/auth.py)
- [deliveries.py](file://app/api/v1/endpoints/deliveries.py)
- [drivers.py](file://app/api/v1/endpoints/drivers.py)
- [users.py](file://app/api/v1/endpoints/users.py)
- [assignments.py](file://app/api/v1/endpoints/assignments.py)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py)
- [fairness.py](file://app/api/v1/endpoints/fairness.py)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py)
- [pay.py](file://app/api/v1/endpoints/pay.py)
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
This document describes the FastAPI application’s API routing system, focusing on the modular router structure under versioned endpoints (/api/v1), dependency injection patterns, and endpoint organization by domain. It explains how endpoints are grouped by functional domains (auth, deliveries, drivers, assignments, difficulty, fairness, dispatch, pay), their HTTP methods, request/response characteristics, and authentication/authorization requirements. It also covers router registration, path/query parameter handling, CORS configuration, and the API versioning strategy with backward compatibility considerations.

## Project Structure
The API is organized around a versioned router mounted at /api/v1. Each functional domain is implemented as a separate router module under app/api/v1/endpoints, and the v1 API router aggregates them with domain-specific prefixes and tags.

```mermaid
graph TB
A_main["app/main.py<br/>FastAPI app, CORS, include_router"] --> B_api_v1["app/api/v1/api.py<br/>v1 API router"]
B_api_v1 --> C_auth["endpoints/auth.py"]
B_api_v1 --> D_users["endpoints/users.py"]
B_api_v1 --> E_drivers["endpoints/drivers.py"]
B_api_v1 --> F_deliveries["endpoints/deliveries.py"]
B_api_v1 --> G_assignments["endpoints/assignments.py"]
B_api_v1 --> H_difficulty["endpoints/difficulty.py"]
B_api_v1 --> I_fairness["endpoints/fairness.py"]
B_api_v1 --> J_dispatch["endpoints/dispatch.py"]
B_api_v1 --> K_pay["endpoints/pay.py"]
L_deps["app/api/deps.py<br/>Dependency injection"] --> C_auth
L_deps --> D_users
L_deps --> E_drivers
L_deps --> F_deliveries
L_deps --> G_assignments
L_deps --> H_difficulty
L_deps --> I_fairness
L_deps --> J_dispatch
L_deps --> K_pay
```

**Diagram sources**
- [main.py](file://app/main.py#L1-L36)
- [api.py](file://app/api/v1/api.py#L1-L13)
- [deps.py](file://app/api/deps.py#L1-L77)
- [auth.py](file://app/api/v1/endpoints/auth.py#L1-L41)
- [users.py](file://app/api/v1/endpoints/users.py#L1-L87)
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L1-L131)
- [deliveries.py](file://app/api/v1/endpoints/deliveries.py#L1-L77)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L1-L159)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L1-L138)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L254)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [pay.py](file://app/api/v1/endpoints/pay.py#L1-L374)

**Section sources**
- [main.py](file://app/main.py#L1-L36)
- [api.py](file://app/api/v1/api.py#L1-L13)

## Core Components
- Versioned API router: Mounted at /api/v1 via app/api/v1/api.py and registered in app/main.py.
- Domain routers: Each domain (auth, users, drivers, deliveries, assignments, difficulty, fairness, dispatch, pay) defines its own APIRouter with prefixed paths and tags.
- Dependency injection: Centralized in app/api/deps.py with reusable dependencies for database sessions, JWT bearer auth, and role-based access checks.
- Security: Token creation and verification utilities in app/core/security.py, configured by app/core/config.py.

Key implementation references:
- Router registration and CORS: [main.py](file://app/main.py#L1-L36)
- v1 router composition: [api.py](file://app/api/v1/api.py#L1-L13)
- Dependencies: [deps.py](file://app/api/deps.py#L1-L77)
- Security constants: [security.py](file://app/core/security.py#L1-L28)
- Configuration: [config.py](file://app/core/config.py#L1-L55)

**Section sources**
- [main.py](file://app/main.py#L1-L36)
- [api.py](file://app/api/v1/api.py#L1-L13)
- [deps.py](file://app/api/deps.py#L1-L77)
- [security.py](file://app/core/security.py#L1-L28)
- [config.py](file://app/core/config.py#L1-L55)

## Architecture Overview
The application initializes a FastAPI app, configures CORS middleware, mounts the v1 API router at /api/v1, and sets up a startup event to initialize the database. Each domain endpoint module defines CRUD-like operations with explicit HTTP methods and response models, and enforces authentication and authorization via injected dependencies.

```mermaid
graph TB
subgraph "Application Startup"
M["app/main.py<br/>FastAPI app, CORS, include_router"] --> R["app/api/v1/api.py<br/>APIRouter.include_router(...)"]
end
subgraph "Versioned API (/api/v1)"
R --> AUTH["/auth"]
R --> USERS["/users"]
R --> DRIVERS["/drivers"]
R --> DELIV["/deliveries"]
R --> ASSIGN["/assignments"]
R --> DIFF["/difficulty"]
R --> FAIR["/fairness"]
R --> DISP["/dispatch"]
R --> PAY["/pay"]
end
subgraph "Dependencies"
D["app/api/deps.py<br/>get_db, get_current_*"] --> AUTH
D --> USERS
D --> DRIVERS
D --> DELIV
D --> ASSIGN
D --> DIFF
D --> FAIR
D --> DISP
D --> PAY
end
```

**Diagram sources**
- [main.py](file://app/main.py#L1-L36)
- [api.py](file://app/api/v1/api.py#L1-L13)
- [deps.py](file://app/api/deps.py#L1-L77)

**Section sources**
- [main.py](file://app/main.py#L1-L36)
- [api.py](file://app/api/v1/api.py#L1-L13)

## Detailed Component Analysis

### Authentication and Authorization Endpoints
- Module: app/api/v1/endpoints/auth.py
- Methods:
  - POST /api/v1/auth/login: OAuth2-compatible token login returning access token and token type.
  - POST /api/v1/auth/test-token: Validates current access token and returns user info.
- Authentication:
  - Uses HTTP bearer token dependency.
  - Validates JWT signature and decodes user identity.
  - Requires active user for login.
- Response model: Token for login; User for token test.

```mermaid
sequenceDiagram
participant Client as "Client"
participant Auth as "auth.py"
participant Deps as "deps.py"
participant Sec as "security.py"
participant DB as "Database"
Client->>Auth : POST /api/v1/auth/login
Auth->>Deps : get_db()
Auth->>DB : authenticate(email, password)
DB-->>Auth : User or None
Auth->>Sec : create_access_token(user.id)
Sec-->>Auth : access_token
Auth-->>Client : {access_token, token_type}
Client->>Auth : POST /api/v1/auth/test-token
Auth->>Deps : get_current_user()
Deps-->>Auth : User
Auth-->>Client : User
```

**Diagram sources**
- [auth.py](file://app/api/v1/endpoints/auth.py#L14-L41)
- [deps.py](file://app/api/deps.py#L22-L46)
- [security.py](file://app/core/security.py#L11-L22)

**Section sources**
- [auth.py](file://app/api/v1/endpoints/auth.py#L1-L41)
- [deps.py](file://app/api/deps.py#L22-L46)
- [security.py](file://app/core/security.py#L11-L22)

### Users Management Endpoints
- Module: app/api/v1/endpoints/users.py
- Methods:
  - GET /api/v1/users: List users (superuser required).
  - POST /api/v1/users: Create user (superuser required).
  - GET /api/v1/users/me: Get current user profile.
  - PUT /api/v1/users/me: Update current user profile.
  - GET /api/v1/users/{user_id}: Get specific user (self or superuser).
- Authentication/Authorization:
  - Superuser required for listing and creating users.
  - Active user required for self-read/update.
  - Additional checks for cross-user access.

**Section sources**
- [users.py](file://app/api/v1/endpoints/users.py#L1-L87)
- [deps.py](file://app/api/deps.py#L41-L55)

### Drivers Management Endpoints
- Module: app/api/v1/endpoints/drivers.py
- Methods:
  - GET /api/v1/drivers: List drivers (admin/dispatcher required).
  - POST /api/v1/drivers: Create driver profile (superuser required).
  - GET /api/v1/drivers/me: Get current driver profile (driver required).
  - PUT /api/v1/drivers/me: Update current driver profile (driver required).
  - GET /api/v1/drivers/available: Get available drivers (admin/dispatcher required).
  - PUT /api/v1/drivers/{driver_id}/location: Update driver location (driver/self or admin/dispatcher).
  - PUT /api/v1/drivers/{driver_id}/status: Update driver status (driver/self or admin/dispatcher).
- Authentication/Authorization:
  - Role-specific dependencies enforce driver-only or admin/dispatcher access.
  - Self-update restrictions apply for location/status endpoints.

**Section sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L1-L131)
- [deps.py](file://app/api/deps.py#L57-L77)

### Deliveries Management Endpoints
- Module: app/api/v1/endpoints/deliveries.py
- Methods:
  - GET /api/v1/deliveries: List deliveries with pagination (admin/dispatcher required).
  - POST /api/v1/deliveries: Create delivery (admin/dispatcher required).
  - GET /api/v1/deliveries/pending: Get pending deliveries (admin/dispatcher required).
  - GET /api/v1/deliveries/{delivery_id}: Get delivery by ID (active user required).
  - PUT /api/v1/deliveries/{delivery_id}: Update delivery (admin/dispatcher required).
- Authentication/Authorization:
  - Admin/dispatcher for write operations.
  - Active user for read operations.

**Section sources**
- [deliveries.py](file://app/api/v1/endpoints/deliveries.py#L1-L77)
- [deps.py](file://app/api/deps.py#L41-L46)

### Assignments Management Endpoints
- Module: app/api/v1/endpoints/assignments.py
- Methods:
  - GET /api/v1/assignments: List assignments (admin/dispatcher required).
  - POST /api/v1/assignments: Create assignment (admin/dispatcher required).
  - GET /api/v1/assignments/driver/{driver_id}: Get assignments for a driver (driver/self or admin/dispatcher).
  - GET /api/v1/assignments/driver/{driver_id}/active: Get active assignments (driver/self or admin/dispatcher).
  - PUT /api/v1/assignments/{assignment_id}/accept: Accept assignment (driver required).
  - PUT /api/v1/assignments/{assignment_id}/complete: Complete assignment (driver required).
- Authentication/Authorization:
  - Driver-specific dependency for acceptance/completion.
  - Role checks for driver-specific queries.

**Section sources**
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L1-L159)
- [deps.py](file://app/api/deps.py#L57-L68)

### Difficulty Evaluation Endpoints
- Module: app/api/v1/endpoints/difficulty.py
- Methods:
  - POST /api/v1/difficulty/evaluate: Evaluate difficulty from factors (admin/dispatcher required).
  - POST /api/v1/difficulty/evaluate-delivery/{delivery_id}: Evaluate difficulty for existing delivery (admin/dispatcher required).
  - GET /api/v1/difficulty/levels: Get difficulty level descriptions (active user required).
  - GET /api/v1/difficulty/traffic-levels: Get traffic options (active user required).
  - GET /api/v1/difficulty/weather-conditions: Get weather options (active user required).
- Authentication/Authorization:
  - Admin/dispatcher for evaluation endpoints.
  - Active user for informational endpoints.

**Section sources**
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L1-L138)
- [deps.py](file://app/api/deps.py#L41-L46)

### Fairness Metrics Endpoints
- Module: app/api/v1/endpoints/fairness.py
- Methods:
  - GET /api/v1/fairness/{driver_id}: Get fairness metrics for a driver (driver/self or admin/dispatcher).
  - GET /api/v1/fairness/{driver_id}/recommendation: Get quick recommendation (admin/dispatcher required).
  - GET /api/v1/fairness/: Get fairness metrics for all drivers (admin/dispatcher required).
  - GET /api/v1/fairness/team/summary: Team fairness summary (admin/dispatcher required).
  - POST /api/v1/fairness/update-metrics: Update metrics for all drivers (admin/dispatcher required).
  - POST /api/v1/fairness/{driver_id}/update: Update metrics for a specific driver (admin/dispatcher required).
  - GET /api/v1/fairness/thresholds/info: Fairness thresholds and scoring (active user required).
  - GET /api/v1/fairness/drivers/needing-attention: Drivers needing attention (admin/dispatcher required).
- Authentication/Authorization:
  - Driver self-view restriction.
  - Admin/dispatcher for administrative actions.

**Section sources**
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L254)
- [deps.py](file://app/api/deps.py#L41-L55)

### Dispatch Optimization Endpoints
- Module: app/api/v1/endpoints/dispatch.py
- Methods:
  - POST /api/v1/dispatch/assign: Optimize assignment for specific deliveries (admin/dispatcher required).
  - POST /api/v1/dispatch/batch: Batch dispatch of pending deliveries (admin/dispatcher required).
  - GET /api/v1/dispatch/preview/{delivery_id}: Preview potential assignments (admin/dispatcher required).
  - GET /api/v1/dispatch/available-drivers: Available drivers with fairness info (admin/dispatcher required).
  - GET /api/v1/dispatch/pending-deliveries: Pending deliveries with filters (admin/dispatcher required).
  - GET /api/v1/dispatch/optimization-settings: Current optimization settings (active user required).
  - POST /api/v1/dispatch/simulate: Simulation mode without creating assignments (admin/dispatcher required).
- Authentication/Authorization:
  - Admin/dispatcher for operational endpoints.
  - Active user for informational endpoints.

**Section sources**
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [deps.py](file://app/api/deps.py#L41-L55)

### Pay Calculation and Management Endpoints
- Module: app/api/v1/endpoints/pay.py
- Methods:
  - GET /api/v1/pay/calculate/{assignment_id}: Calculate pay breakdown (driver/self or admin/dispatcher).
  - POST /api/v1/pay/calculate: Calculate pay with request body (admin/dispatcher required).
  - PUT /api/v1/pay/update/{assignment_id}: Update pay calculation (admin/dispatcher required).
  - POST /api/v1/pay/batch-update: Batch update pay (admin/dispatcher required).
  - GET /api/v1/pay/summary: Pay summary for driver(s) (driver/self or admin/dispatcher).
  - GET /api/v1/pay/configuration: Pay configuration (active user required).
  - GET /api/v1/pay/driver/{driver_id}/earnings: Detailed earnings breakdown (driver/self or admin/dispatcher).
  - GET /api/v1/pay/rates/info: Pay rates and calculation info (active user required).
- Authentication/Authorization:
  - Driver self-view restriction for pay and earnings.
  - Admin/dispatcher for administrative actions.

**Section sources**
- [pay.py](file://app/api/v1/endpoints/pay.py#L1-L374)
- [deps.py](file://app/api/deps.py#L41-L55)

## Dependency Analysis
The dependency injection system centralizes database sessions and authentication/authorization checks. Each endpoint composes dependencies to obtain a database session and validated user context, then applies role-based guards.

```mermaid
graph TB
D_get_db["deps.get_db()<br/>Generator yielding Session"] --> All["All Endpoints"]
D_bearer["deps.security_scheme<br/>HTTPBearer()"] --> D_get_current_user["deps.get_current_user()"]
D_get_current_user --> D_get_current_active_user["deps.get_current_active_user()"]
D_get_current_user --> D_get_current_driver["deps.get_current_driver()"]
D_get_current_user --> D_get_current_admin_or_dispatcher["deps.get_current_admin_or_dispatcher()"]
D_get_current_active_user --> All
D_get_current_driver --> All
D_get_current_admin_or_dispatcher --> All
```

**Diagram sources**
- [deps.py](file://app/api/deps.py#L15-L77)

**Section sources**
- [deps.py](file://app/api/deps.py#L15-L77)

## Performance Considerations
- Pagination: Many list endpoints support skip/limit parameters to control result sizes.
- Conditional computation: Some endpoints rely on service engines (difficulty, fairness, dispatch, pay) that may perform complex calculations; consider caching or background tasks for heavy computations.
- Batch operations: Batch endpoints reduce request overhead for bulk updates.
- CORS: Broad allow-all headers simplify cross-origin access but should be restricted in production environments.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Authentication failures:
  - Ensure the Authorization header contains a valid bearer token.
  - Verify token decoding and user existence.
- Insufficient privileges:
  - Confirm user roles align with endpoint requirements (driver, admin, dispatcher).
- Resource not found:
  - Validate IDs passed as path parameters and ensure resources exist.
- Validation errors:
  - Review request schemas and query parameters for required fields and types.

**Section sources**
- [auth.py](file://app/api/v1/endpoints/auth.py#L26-L38)
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L94-L100)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L107-L112)
- [pay.py](file://app/api/v1/endpoints/pay.py#L125-L127)

## Conclusion
The API routing system employs a clean, modular structure with versioned endpoints under /api/v1, organized by functional domains. Dependency injection ensures consistent database access and robust authentication/authorization across endpoints. The design supports scalability and maintainability while providing clear separation of concerns. For production, tighten CORS policies, implement rate limiting, and consider background task processing for intensive computations.