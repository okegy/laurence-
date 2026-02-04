# API Reference

<cite>
**Referenced Files in This Document**
- [api.py](file://app/api/v1/api.py)
- [auth.py](file://app/api/v1/endpoints/auth.py)
- [users.py](file://app/api/v1/endpoints/users.py)
- [deliveries.py](file://app/api/v1/endpoints/deliveries.py)
- [drivers.py](file://app/api/v1/endpoints/drivers.py)
- [assignments.py](file://app/api/v1/endpoints/assignments.py)
- [fairness.py](file://app/api/v1/endpoints/fairness.py)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py)
- [pay.py](file://app/api/v1/endpoints/pay.py)
- [token.py](file://app/schemas/token.py)
- [user.py](file://app/schemas/user.py)
- [delivery.py](file://app/schemas/delivery.py)
- [driver.py](file://app/schemas/driver.py)
- [assignment.py](file://app/schemas/assignment.py)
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
This document describes the OmniFair AI RESTful API, focusing on public endpoints for authentication, user management, delivery lifecycle, driver management, assignment workflows, fairness analytics, dispatch optimization, difficulty evaluation, and pay computation. It specifies HTTP methods, URL patterns, request/response schemas, authentication, rate limiting, security, API versioning, and practical usage guidance.

## Project Structure
The API is organized under a versioned router that mounts feature-specific routers. Authentication and user endpoints are mounted under /api/v1/auth and /api/v1/users respectively. Delivery, driver, assignment, fairness, dispatch, difficulty, and pay endpoints are similarly grouped.

```mermaid
graph TB
V1["API Router /api/v1"] --> AUTH["/auth"]
V1 --> USERS["/users"]
V1 --> DRIVERS["/drivers"]
V1 --> DELIVERIES["/deliveries"]
V1 --> ASSIGNMENTS["/assignments"]
V1 --> FAIRNESS["/fairness"]
V1 --> DISPATCH["/dispatch"]
V1 --> DIFFICULTY["/difficulty"]
V1 --> PAY["/pay"]
```

**Diagram sources**
- [api.py](file://app/api/v1/api.py#L1-L13)

**Section sources**
- [api.py](file://app/api/v1/api.py#L1-L13)

## Core Components
- Authentication and tokens: OAuth2-compatible token issuance and token verification.
- Users: CRUD for users, including self-service profile updates and admin-only listing.
- Deliveries: List, create, fetch by ID, update, and pending retrieval.
- Drivers: List, create, self-view/update, availability lookup, and location/status updates.
- Assignments: List, create, driver-specific queries, acceptance, and completion.
- Fairness: Per-driver and team fairness metrics, recommendations, thresholds, and periodic updates.
- Dispatch: On-demand and batch dispatch optimization, previews, and settings.
- Difficulty: Delivery difficulty evaluation and contextual information.
- Pay: Pay calculation, updates, batch updates, summaries, and configuration.

**Section sources**
- [auth.py](file://app/api/v1/endpoints/auth.py#L14-L41)
- [users.py](file://app/api/v1/endpoints/users.py#L10-L87)
- [deliveries.py](file://app/api/v1/endpoints/deliveries.py#L10-L77)
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L10-L131)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L11-L159)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L18-L254)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L350)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L19-L138)
- [pay.py](file://app/api/v1/endpoints/pay.py#L40-L374)

## Architecture Overview
The API follows a layered FastAPI design:
- Routers define endpoint groups.
- Endpoints depend on SQLAlchemy sessions and dependency injection for current user roles.
- Services encapsulate business logic (dispatch, fairness, difficulty, pay).
- Schemas define request/response contracts.

```mermaid
graph TB
subgraph "Routers"
AUTH_R["/auth"]
USERS_R["/users"]
DRIVERS_R["/drivers"]
DELIV_R["/deliveries"]
ASSIGN_R["/assignments"]
FAIR_R["/fairness"]
DISP_R["/dispatch"]
DIFF_R["/difficulty"]
PAY_R["/pay"]
end
subgraph "Services"
DISP_S["DispatchEngine"]
FAIR_S["FairnessEngine"]
DIFF_S["DifficultyEngine"]
PAY_S["PayEngine"]
end
AUTH_R --> USERS_R
DRIVERS_R --> FAIR_R
DELIV_R --> ASSIGN_R
ASSIGN_R --> PAY_R
DELIV_R --> DIFF_R
DISP_R --> DELIV_R
DISP_R --> DRIVERS_R
FAIR_R --> FAIR_S
DISP_R --> DISP_S
DIFF_R --> DIFF_S
PAY_R --> PAY_S
```

**Diagram sources**
- [api.py](file://app/api/v1/api.py#L1-L13)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L9-L17)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L7-L13)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L7-L14)
- [pay.py](file://app/api/v1/endpoints/pay.py#L9-L18)

## Detailed Component Analysis

### Authentication Endpoints
- POST /api/v1/auth/login
  - Description: OAuth2-compatible token login.
  - Authentication: Form-encoded username/password.
  - Response: Token model with access_token and token_type.
  - Errors: 400 for incorrect credentials or inactive user.
  - Example cURL:
    - curl -X POST "{{API_ROOT}}/api/v1/auth/login" -H "Content-Type: application/x-www-form-urlencoded" -d "username=john@example.com&password=secret"
  - Notes: Returns a bearer token for subsequent protected calls.

- POST /api/v1/auth/test-token
  - Description: Validate access token and return current user.
  - Authentication: Bearer token required.
  - Response: User model.
  - Errors: 401/403 depending on invalid/expired token or insufficient privileges.

**Section sources**
- [auth.py](file://app/api/v1/endpoints/auth.py#L14-L41)
- [token.py](file://app/schemas/token.py#L4-L9)
- [user.py](file://app/schemas/user.py#L28-L33)

### User Management Endpoints
- GET /api/v1/users/
  - Description: List users.
  - Authentication: Bearer token; requires superuser.
  - Query params: skip (int), limit (int).
  - Response: Array of User.

- POST /api/v1/users/
  - Description: Create a user.
  - Authentication: Bearer token; requires superuser.
  - Request body: UserCreate.
  - Response: User.
  - Errors: 400 if email exists.

- GET /api/v1/users/me
  - Description: Get current user profile.
  - Authentication: Bearer token; requires active user.
  - Response: User.

- PUT /api/v1/users/me
  - Description: Update current user (password/email optional).
  - Authentication: Bearer token; requires active user.
  - Query params: password (string), email (string).
  - Response: User.

- GET /api/v1/users/{user_id}
  - Description: Get a specific user by ID.
  - Authentication: Bearer token; requires active user.
  - Errors: 400 if requester lacks privileges; 404 if not found.

**Section sources**
- [users.py](file://app/api/v1/endpoints/users.py#L10-L87)
- [user.py](file://app/schemas/user.py#L13-L29)

### Delivery Management Endpoints
- GET /api/v1/deliveries/
  - Description: List deliveries.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Query params: skip (int), limit (int).
  - Response: Array of Delivery.

- POST /api/v1/deliveries/
  - Description: Create a delivery.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Request body: DeliveryCreate.
  - Response: Delivery.

- GET /api/v1/deliveries/pending
  - Description: Get all pending deliveries.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Response: Array of Delivery.

- GET /api/v1/deliveries/{delivery_id}
  - Description: Get delivery by ID.
  - Authentication: Bearer token; requires active user.
  - Errors: 404 if not found.

- PUT /api/v1/deliveries/{delivery_id}
  - Description: Update a delivery.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Request body: DeliveryUpdate.
  - Errors: 404 if not found.

**Section sources**
- [deliveries.py](file://app/api/v1/endpoints/deliveries.py#L10-L77)
- [delivery.py](file://app/schemas/delivery.py#L29-L55)

### Driver Management Endpoints
- GET /api/v1/drivers/
  - Description: List drivers.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Query params: skip (int), limit (int).
  - Response: Array of Driver.

- POST /api/v1/drivers/
  - Description: Create a driver profile linked to an existing user.
  - Authentication: Bearer token; requires superuser.
  - Request body: DriverCreate.
  - Errors: 404 if user not found; 400 if user is not a driver or profile exists.

- GET /api/v1/drivers/me
  - Description: Get current driver profile.
  - Authentication: Bearer token; requires current driver.
  - Response: Driver.

- PUT /api/v1/drivers/me
  - Description: Update current driver profile.
  - Authentication: Bearer token; requires current driver.
  - Request body: DriverUpdate.
  - Response: Driver.

- GET /api/v1/drivers/available
  - Description: Get all available drivers.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Response: Array of Driver.

- PUT /api/v1/drivers/{driver_id}/location
  - Description: Update driver location (latitude, longitude).
  - Authentication: Bearer token; driver can update own; admin/dispatcher can update any.
  - Query params: latitude (float), longitude (float).
  - Errors: 403 if insufficient privileges; 404 if driver not found.

- PUT /api/v1/drivers/{driver_id}/status
  - Description: Update driver status.
  - Authentication: Bearer token; driver can update own; admin/dispatcher can update any.
  - Query params: status (enum).
  - Errors: 403 if insufficient privileges; 404 if driver not found.

**Section sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L10-L131)
- [driver.py](file://app/schemas/driver.py#L15-L37)

### Assignment Management Endpoints
- GET /api/v1/assignments/
  - Description: List assignments.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Query params: skip (int), limit (int).
  - Response: Array of Assignment.

- POST /api/v1/assignments/
  - Description: Create an assignment.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Request body: AssignmentCreate.
  - Errors: 404 if delivery or driver missing; 400 if delivery already assigned.
  - Side effects: Sets delivery status to ASSIGNED.

- GET /api/v1/assignments/driver/{driver_id}
  - Description: Get assignments for a specific driver.
  - Authentication: Bearer token; driver can view own; admin/dispatcher can view any.
  - Errors: 403 if insufficient privileges.

- GET /api/v1/assignments/driver/{driver_id}/active
  - Description: Get active assignments for a specific driver.
  - Authentication: Bearer token; driver can view own; admin/dispatcher can view any.
  - Errors: 403 if insufficient privileges.

- PUT /api/v1/assignments/{assignment_id}/accept
  - Description: Accept an assignment.
  - Authentication: Bearer token; requires current driver.
  - Errors: 404 if assignment not found; 403 if not assigned to driver; 400 if not in ASSIGNED state.

- PUT /api/v1/assignments/{assignment_id}/complete
  - Description: Complete an assignment.
  - Authentication: Bearer token; requires current driver.
  - Query params: actual_duration (int), actual_distance (float), driver_rating (float, optional).
  - Errors: 404 if assignment not found; 403 if not assigned to driver; 400 if not in ACCEPTED/IN_PROGRESS state.
  - Side effects: Sets delivery status to DELIVERED.

**Section sources**
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L11-L159)
- [assignment.py](file://app/schemas/assignment.py#L21-L54)

### Fairness Analytics Endpoints
- GET /api/v1/fairness/{driver_id}
  - Description: Get fairness evaluation for a specific driver.
  - Authentication: Bearer token; driver can view own; admin/dispatcher can view any.
  - Query params: days_back (int, optional).
  - Response: FairnessResult-like structure.
  - Errors: 403 if insufficient privileges; 404 if driver not found.

- GET /api/v1/fairness/{driver_id}/recommendation
  - Description: Quick fairness recommendation for assignment decisions.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Response: { driver_id, recommendation, description }.

- GET /api/v1/fairness/
  - Description: Get fairness evaluations for all drivers.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Query params: days_back (int, optional), skip (int), limit (int).
  - Response: Array of FairnessResult-like structures.

- GET /api/v1/fairness/team/summary
  - Description: Team-wide fairness summary and statistics.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Query params: days_back (int, optional).
  - Response: Summary object.

- POST /api/v1/fairness/update-metrics
  - Description: Periodic update of fairness metrics for all drivers.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Query params: days_back (int, optional).
  - Response: { message, updated_count, period_days }.

- POST /api/v1/fairness/{driver_id}/update
  - Description: Update fairness metrics for a specific driver.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Query params: days_back (int, optional).
  - Response: { message, driver_id, fairness_index, period_days }.

- GET /api/v1/fairness/thresholds/info
  - Description: Information about fairness thresholds, scoring, and factors.
  - Authentication: Bearer token.
  - Response: Structured thresholds and factor weights.

- GET /api/v1/fairness/drivers/needing-attention
  - Description: Drivers needing attention based on fairness metrics.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Query params: days_back (int, optional).
  - Response: { drivers[], count, period_days }.

**Section sources**
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L18-L254)

### Dispatch Optimization Endpoints
- POST /api/v1/dispatch/assign
  - Description: Optimize assignment of specific deliveries to available drivers.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Request body: { delivery_ids: int[], context?, constraints?, create_assignments: bool }.
  - Validation: All deliveries must exist and be PENDING.
  - Response: DispatchResult; if create_assignments=true, includes created_assignment_ids.
  - Errors: 404 for missing deliveries; 400 for non-pending or empty input.

- POST /api/v1/dispatch/batch
  - Description: Batch dispatch of pending deliveries with optional filters.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Request body: { max_deliveries?, priority_filter?, context?, constraints?, create_assignments: bool }.
  - Response: DispatchResult; if create_assignments=true, includes created_assignment_ids.

- GET /api/v1/dispatch/preview/{delivery_id}
  - Description: Preview potential assignments for a single delivery.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Query params: traffic_level, weather_condition, is_rush_hour.
  - Response: { delivery_id, available_assignments, context, summary }.

- GET /api/v1/dispatch/available-drivers
  - Description: Get list of drivers available for assignment with recent fairness info.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Response: { available_drivers[], total_count }.

- GET /api/v1/dispatch/pending-deliveries
  - Description: Get list of pending deliveries ready for assignment.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Query params: priority_filter?, limit?.
  - Response: { pending_deliveries[], total_count, priority_filter }.

- GET /api/v1/dispatch/optimization-settings
  - Description: Get current optimization settings and constraints.
  - Authentication: Bearer token.
  - Response: Settings including cost weights, constraints, context options, and pay rates.

- POST /api/v1/dispatch/simulate
  - Description: Simulate dispatch optimization without creating assignments.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Request body: { delivery_ids, context?, constraints? }.
  - Response: { simulation_result, message }.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Dispatch Endpoint"
participant DB as "Database"
participant Engine as "DispatchEngine"
Client->>API : POST /api/v1/dispatch/assign
API->>DB : Validate deliveries (PENDING)
API->>Engine : dispatch_deliveries(...) or create_optimized_assignments(...)
Engine-->>API : DispatchResult
API-->>Client : DispatchResult (with created_assignment_ids if applicable)
```

**Diagram sources**
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L78)

**Section sources**
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L350)

### Difficulty Evaluation Endpoints
- POST /api/v1/difficulty/evaluate
  - Description: Evaluate delivery difficulty based on provided factors.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Request body: DifficultyFactors.
  - Response: DifficultyResult.

- POST /api/v1/difficulty/evaluate-delivery/{delivery_id}
  - Description: Evaluate difficulty for an existing delivery with current conditions.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Query params: traffic_level, weather_condition, is_rush_hour, is_night_delivery, is_weekend.
  - Response: DifficultyResult.

- GET /api/v1/difficulty/levels
  - Description: Get information about difficulty levels and their thresholds.
  - Authentication: Bearer token.
  - Response: Levels and factor weights.

- GET /api/v1/difficulty/traffic-levels
  - Description: Get available traffic level options.
  - Authentication: Bearer token.
  - Response: Traffic levels.

- GET /api/v1/difficulty/weather-conditions
  - Description: Get available weather condition options.
  - Authentication: Bearer token.
  - Response: Weather conditions.

**Section sources**
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L19-L138)

### Pay Computation Endpoints
- GET /api/v1/pay/calculate/{assignment_id}
  - Description: Calculate pay breakdown for a specific assignment.
  - Authentication: Bearer token; driver can view own; admin/dispatcher can view any.
  - Query params: traffic_level, weather_condition, delivery_time.
  - Response: PayBreakdown.

- POST /api/v1/pay/calculate
  - Description: Calculate pay with detailed request parameters; optionally update assignment.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Request body: { assignment_id, traffic_level, weather_condition, delivery_time, update_assignment }.
  - Response: PayBreakdown.

- PUT /api/v1/pay/update/{assignment_id}
  - Description: Update pay calculation for a specific assignment.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Query params: traffic_level, weather_condition, delivery_time.
  - Response: { message, assignment_id, final_pay, base_pay, difficulty_bonus, traffic_bonus, weather_bonus, fairness_compensation }.

- POST /api/v1/pay/batch-update
  - Description: Update pay calculation for multiple assignments.
  - Authentication: Bearer token; requires admin or dispatcher.
  - Request body: { assignment_ids[], traffic_level, weather_condition, config? }.
  - Response: { message, updated_count, failed_count, updated_assignments[] }.

- GET /api/v1/pay/summary
  - Description: Get pay summary for driver(s) over a time period.
  - Authentication: Bearer token; driver can view own; admin/dispatcher can view any.
  - Query params: driver_id?, start_date?, end_date?.
  - Response: Summary object.

- GET /api/v1/pay/configuration
  - Description: Get current pay configuration and rates.
  - Authentication: Bearer token.
  - Response: PayConfiguration and descriptions.

- GET /api/v1/pay/driver/{driver_id}/earnings
  - Description: Get detailed earnings breakdown for a specific driver.
  - Authentication: Bearer token; driver can view own; admin/dispatcher can view any.
  - Query params: days_back (optional).
  - Response: Earnings breakdown including totals and daily aggregation.

- GET /api/v1/pay/rates/info
  - Description: Get information about pay rates and calculation methods.
  - Authentication: Bearer token.
  - Response: Base rates, difficulty bonuses, condition bonuses, fairness compensation, and formula.

**Section sources**
- [pay.py](file://app/api/v1/endpoints/pay.py#L40-L374)

## Dependency Analysis
- Router composition: The v1 router aggregates feature routers.
- Endpoint dependencies: Endpoints rely on dependency injection for current user roles and database sessions.
- Service boundaries: Dispatch, fairness, difficulty, and pay engines encapsulate domain logic.
- Schema contracts: Pydantic models define request/response shapes.

```mermaid
graph LR
API["v1 Router"] --> AUTH["/auth"]
API --> USERS["/users"]
API --> DRIVERS["/drivers"]
API --> DELIVERIES["/deliveries"]
API --> ASSIGNMENTS["/assignments"]
API --> FAIRNESS["/fairness"]
API --> DISPATCH["/dispatch"]
API --> DIFFICULTY["/difficulty"]
API --> PAY["/pay"]
DISPATCH --> DELIVERIES
DISPATCH --> DRIVERS
FAIRNESS --> ASSIGNMENTS
PAY --> ASSIGNMENTS
```

**Diagram sources**
- [api.py](file://app/api/v1/api.py#L1-L13)

**Section sources**
- [api.py](file://app/api/v1/api.py#L1-L13)

## Performance Considerations
- Pagination: Use skip and limit parameters on list endpoints to avoid large payloads.
- Filtering: Prefer batch endpoints with filters (e.g., priority_filter) to reduce payload sizes.
- Simulation: Use simulate to test scenarios without creating assignments.
- Metrics updates: Schedule periodic fairness metric updates to minimize real-time computation overhead.
- Caching: Cache frequently accessed configuration endpoints where appropriate.

## Troubleshooting Guide
- Authentication failures:
  - 400 on login indicates incorrect credentials or inactive user.
  - 401/403 on protected endpoints indicate invalid/expired or missing bearer token.
- Authorization errors:
  - 403 when drivers attempt to update others’ data or when non-admin users access admin-only endpoints.
- Resource not found:
  - 404 for missing deliveries, drivers, or assignments.
- Business rule violations:
  - 400 for attempting to accept/complete assignments in invalid states or assigning already-assigned deliveries.

**Section sources**
- [auth.py](file://app/api/v1/endpoints/auth.py#L24-L28)
- [deliveries.py](file://app/api/v1/endpoints/deliveries.py#L58-L60)
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L94-L100)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L111-L116)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L33-L36)

## Conclusion
OmniFair AI’s API provides a comprehensive set of endpoints for managing deliveries, drivers, assignments, fairness, dispatch, difficulty, and pay. By following the documented authentication, schemas, and usage patterns, clients can integrate efficiently while adhering to role-based access controls and operational best practices.

## Appendices

### Authentication Methods
- OAuth2 Bearer Token:
  - Obtain token via POST /api/v1/auth/login.
  - Include Authorization: Bearer <access_token> header for protected endpoints.

### API Versioning and Rate Limiting
- Versioning: All endpoints are under /api/v1.
- Rate limiting: Not explicitly defined in the provided code; implement at gateway/proxy as needed.

### Security Considerations
- Always transmit tokens over HTTPS.
- Enforce role checks server-side; never trust client-provided roles.
- Sanitize and validate all inputs; use Pydantic models for request validation.

### Common Use Cases and Examples
- Driver login and profile update:
  - curl -X POST "{{API_ROOT}}/api/v1/auth/login" -H "Content-Type: application/x-www-form-urlencoded" -d "username=<email>&password=<password>"
  - curl -X PUT "{{API_ROOT}}/api/v1/drivers/me" -H "Authorization: Bearer <token>" -H "Content-Type: application/json" -d "{...}"
- Create a delivery and dispatch:
  - POST /api/v1/deliveries with DeliveryCreate.
  - POST /api/v1/dispatch/assign with delivery_ids and optional context/constraints.
- View fairness and pay:
  - GET /api/v1/fairness/{driver_id}?days_back=7
  - GET /api/v1/pay/calculate/{assignment_id}

### Client Implementation Guidelines
- Use bearer tokens for authenticated requests.
- Implement retry/backoff for transient errors.
- Paginate list endpoints; apply filters to reduce payload sizes.
- Cache configuration endpoints where feasible.