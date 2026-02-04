# Driver Management Endpoints

<cite>
**Referenced Files in This Document**
- [drivers.py](file://app/api/v1/endpoints/drivers.py)
- [fairness.py](file://app/api/v1/endpoints/fairness.py)
- [driver.py](file://app/schemas/driver.py)
- [fairness_metric.py](file://app/schemas/fairness_metric.py)
- [crud_driver.py](file://app/crud/crud_driver.py)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py)
- [driver.py](file://app/models/driver.py)
- [fairness_metric.py](file://app/models/fairness_metric.py)
- [fairness_engine.py](file://app/services/fairness_engine.py)
- [api.py](file://app/api/v1/api.py)
- [assignments.py](file://app/api/v1/endpoints/assignments.py)
- [deliveries.py](file://app/api/v1/endpoints/deliveries.py)
- [assignment.py](file://app/models/assignment.py)
- [delivery.py](file://app/models/delivery.py)
- [crud_assignment.py](file://app/crud/crud_assignment.py)
- [crud_delivery.py](file://app/crud/crud_delivery.py)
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
This document provides comprehensive API documentation for driver management endpoints. It covers driver listing with pagination, driver details retrieval, driver fairness metrics, driver location updates, availability status changes, and performance metrics endpoints. It also documents request/response schemas for driver profiles, fairness calculations, and workload statistics, along with query parameters for filtering and examples of driver allocation scenarios and fairness score interpretations.

## Project Structure
The driver management APIs are organized under the FastAPI router with modular endpoint files and supporting CRUD, model, and service layers.

```mermaid
graph TB
API["API Router<br/>/api/v1"] --> Drivers["Drivers Endpoints<br/>/api/v1/drivers"]
API --> Fairness["Fairness Endpoints<br/>/api/v1/fairness"]
API --> Assignments["Assignments Endpoints<br/>/api/v1/assignments"]
API --> Deliveries["Deliveries Endpoints<br/>/api/v1/deliveries"]
Drivers --> CRUD_Driver["CRUD Driver"]
Fairness --> Fairness_Engine["Fairness Engine"]
Fairness --> CRUD_Fairness["CRUD Fairness Metric"]
Assignments --> CRUD_Assignment["CRUD Assignment"]
Deliveries --> CRUD_Delivery["CRUD Delivery"]
```

**Diagram sources**
- [api.py](file://app/api/v1/api.py#L1-L13)
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L1-L131)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L254)

**Section sources**
- [api.py](file://app/api/v1/api.py#L1-L13)

## Core Components
- Driver endpoints: listing, creation, profile retrieval, availability filtering, location updates, and status updates.
- Fairness endpoints: per-driver fairness evaluation, team fairness summary, recommendation, and metrics updates.
- Supporting models and schemas define driver profiles, fairness metrics, and assignment/delivery structures.

**Section sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L10-L131)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L18-L254)
- [driver.py](file://app/models/driver.py#L25-L44)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)

## Architecture Overview
The driver management system integrates FastAPI endpoints with SQLAlchemy models via CRUD layers and a fairness engine for workload and fairness computations.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI Router"
participant Drivers as "Drivers Endpoint"
participant Fairness as "Fairness Endpoint"
participant CRUD as "CRUD Layer"
participant Model as "SQLAlchemy Models"
participant Engine as "Fairness Engine"
Client->>API : HTTP Request
API->>Drivers : Route to drivers endpoints
API->>Fairness : Route to fairness endpoints
Drivers->>CRUD : Query/Create/Update driver
CRUD->>Model : ORM operations
Fairness->>Engine : Evaluate fairness
Engine->>CRUD : Read assignment metrics
CRUD->>Model : ORM operations
Engine-->>Fairness : FairnessResult
Fairness-->>API : Response
CRUD-->>Drivers : Driver object(s)
API-->>Client : JSON response
```

**Diagram sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L10-L131)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L18-L254)
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L131)
- [crud_driver.py](file://app/crud/crud_driver.py#L7-L43)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L28)

## Detailed Component Analysis

### Driver Listing and Filtering
- Endpoint: GET /api/v1/drivers/
- Query parameters:
  - skip: integer, default 0
  - limit: integer, default 100
- Authentication: Requires admin or dispatcher role
- Response: Array of driver profiles (schema: Driver)

Notes:
- Pagination is supported via skip and limit.
- Filtering by region, rating, or availability is not exposed as query parameters in the current implementation.

**Section sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L10-L21)
- [driver.py](file://app/schemas/driver.py#L36-L40)

### Driver Details Retrieval
- Endpoint: GET /api/v1/drivers/{id}
- Path parameter:
  - id: integer, driver identifier
- Authentication: Requires active user role
- Response: Driver profile (schema: Driver)

Permissions:
- Drivers can access their own profile via dedicated endpoints (see Driver Profile Access).

**Section sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L10-L21)
- [driver.py](file://app/schemas/driver.py#L36-L40)

### Driver Profile Access
- Endpoint: GET /api/v1/drivers/me
- Authentication: Requires current driver context
- Response: Driver profile (schema: Driver)

- Endpoint: PUT /api/v1/drivers/me
- Authentication: Requires current driver context
- Request body: DriverUpdate schema
- Response: Updated Driver profile

**Section sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L48-L69)
- [driver.py](file://app/schemas/driver.py#L21-L22)

### Driver Availability Filtering
- Endpoint: GET /api/v1/drivers/available
- Authentication: Requires admin or dispatcher role
- Response: Array of available drivers (schema: Driver)

Availability criteria:
- Driver status equals AVAILABLE
- Driver verification flag equals true

**Section sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L71-L80)
- [crud_driver.py](file://app/crud/crud_driver.py#L11-L15)

### Driver Location Updates
- Endpoint: PUT /api/v1/drivers/{driver_id}/location
- Path parameter:
  - driver_id: integer
- Query parameters:
  - latitude: float
  - longitude: float
- Authentication: Driver can update their own location; admin/dispatcher can update any driver
- Response: Success message

Validation:
- Non-admin users can only update their own driver profile's location.

**Section sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L82-L106)
- [crud_driver.py](file://app/crud/crud_driver.py#L20-L30)

### Driver Availability Status Changes
- Endpoint: PUT /api/v1/drivers/{driver_id}/status
- Path parameter:
  - driver_id: integer
- Query parameter:
  - status: enum value (AVAILABLE, BUSY, OFFLINE, ON_BREAK)
- Authentication: Driver can update their own status; admin/dispatcher can update any driver
- Response: Success message

Validation:
- Non-admin users can only update their own driver profile's status.

**Section sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L108-L131)
- [crud_driver.py](file://app/crud/crud_driver.py#L32-L41)

### Driver Fairness Metrics
- Endpoint: GET /api/v1/fairness/{driver_id}
- Path parameter:
  - driver_id: integer
- Query parameters:
  - days_back: optional integer, default 7
- Authentication: Active user; drivers can only view their own metrics
- Response: FairnessResult (schema below)

FairnessResult schema:
- driver_id: integer
- fairness_index: float (0.0 to 1.0)
- workload_level: string ("underworked", "balanced", "overworked")
- recommendation: string ("prioritize", "normal", "rest")
- explanation: string
- factors: FairnessFactors (see below)
- vs_team_average: object with ratios

FairnessFactors schema:
- driver_id: integer
- total_assignments: integer
- total_distance: float
- total_duration: integer
- total_earnings: float
- l1_count: integer
- l2_count: integer
- l3_count: integer
- l4_count: integer
- average_difficulty: float
- extreme_route_count: integer
- fatigue_score: float
- fairness_index: float
- consecutive_difficult_days: integer
- rest_periods: integer
- overtime_hours: float

Recommendation endpoint:
- Endpoint: GET /api/v1/fairness/{driver_id}/recommendation
- Response: Object with driver_id, recommendation, and description

Team fairness summary:
- Endpoint: GET /api/v1/fairness/team/summary
- Query parameters:
  - days_back: optional integer, default 7
- Response: Team summary with counts and distribution

Bulk fairness metrics update:
- Endpoint: POST /api/v1/fairness/update-metrics
- Query parameters:
  - days_back: optional integer, default 7
- Response: Object with message, updated_count, and period_days

Per-driver fairness metrics update:
- Endpoint: POST /api/v1/fairness/{driver_id}/update
- Path parameter:
  - driver_id: integer
- Query parameters:
  - days_back: optional integer, default 7
- Response: Object with message, driver_id, fairness_index, and period_days

Fairness thresholds and scoring information:
- Endpoint: GET /api/v1/fairness/thresholds/info
- Response: Object with fairness levels, workload levels, recommendations, and factor weights

Drivers needing attention:
- Endpoint: GET /api/v1/fairness/drivers/needing-attention
- Query parameters:
  - days_back: optional integer, default 7
- Response: Object with drivers array (including detailed metrics), count, and period_days

**Section sources**
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L18-L254)
- [fairness_engine.py](file://app/services/fairness_engine.py#L54-L65)
- [fairness_engine.py](file://app/services/fairness_engine.py#L26-L52)
- [fairness_engine.py](file://app/services/fairness_engine.py#L182-L223)
- [fairness_engine.py](file://app/services/fairness_engine.py#L551-L578)
- [fairness_metric.py](file://app/schemas/fairness_metric.py#L5-L43)

### Driver Allocation Scenarios and Fairness Interpretations
Example scenario: Assigning a new delivery to an available driver
- Step 1: Retrieve available drivers
  - GET /api/v1/drivers/available
- Step 2: Evaluate fairness for candidates
  - GET /api/v1/fairness/{driver_id}?days_back=7
- Step 3: Choose driver based on recommendation
  - Recommendation values:
    - "prioritize": Driver should be prioritized for next assignments
    - "normal": Driver can receive assignments normally
    - "rest": Driver should be given lighter workload or rest
- Step 4: Create assignment
  - POST /api/v1/assignments/

Fairness score interpretation:
- Index range and levels:
  - 0.9 - 1.0: Excellent fairness
  - 0.7 - 0.9: Good fairness
  - 0.5 - 0.7: Fair treatment
  - 0.3 - 0.5: Poor fairness
  - 0.0 - 0.3: Critical unfairness

Workload levels relative to team average:
- Severely underworked: < 50%
- Underworked: 50-80%
- Balanced: 80-120%
- Overworked: 120-150%
- Severely overworked: > 150%

Recommendations:
- Prioritize for assignments when fairness is low or workload is underworked
- Rest when fatigue is high or workload is overworked
- Normal otherwise

**Section sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L72-L88)
- [fairness_engine.py](file://app/services/fairness_engine.py#L81-L88)
- [fairness_engine.py](file://app/services/fairness_engine.py#L468-L480)
- [fairness_engine.py](file://app/services/fairness_engine.py#L160-L181)

## Dependency Analysis
The driver management endpoints depend on CRUD layers and models, while fairness endpoints integrate with the fairness engine and CRUD fairness metrics.

```mermaid
graph TB
Drivers_Endpoint["Drivers Endpoint"] --> CRUD_Driver
CRUD_Driver --> Model_Driver["Driver Model"]
Fairness_Endpoint["Fairness Endpoint"] --> Engine["Fairness Engine"]
Engine --> CRUD_Assignment
Engine --> CRUD_Fairness
CRUD_Assignment --> Model_Assignment["Assignment Model"]
CRUD_Fairness --> Model_Fairness["FairnessMetric Model"]
Fairness_Endpoint --> CRUD_Driver
```

**Diagram sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L1-L131)
- [crud_driver.py](file://app/crud/crud_driver.py#L7-L43)
- [driver.py](file://app/models/driver.py#L25-L44)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L254)
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L131)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L28)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)

**Section sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L1-L131)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L254)
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L131)
- [crud_driver.py](file://app/crud/crud_driver.py#L7-L43)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L28)

## Performance Considerations
- Pagination: Use skip and limit to avoid large payloads.
- Filtering: Current driver listing does not expose filters by region, rating, or availability; consider adding filters if needed.
- Fairness computation: Periodic batch updates reduce real-time load; schedule daily updates with update-metrics endpoint.
- Concurrency: Ensure thread-safe access to shared metrics during updates.

## Troubleshooting Guide
Common errors and resolutions:
- Insufficient privileges:
  - Error occurs when non-admin users attempt to update other drivers' locations/status or access restricted fairness endpoints.
  - Resolution: Authenticate as admin or dispatcher, or ensure the request targets the current user.
- Driver not found:
  - Error occurs when driver_id is invalid or driver does not exist.
  - Resolution: Verify driver_id and existence in the system.
- Delivery already assigned:
  - Error occurs when attempting to assign an already-assigned delivery.
  - Resolution: Check delivery status and remove existing assignment if appropriate.
- Assignment acceptance/completion constraints:
  - Error occurs when accepting or completing assignments outside allowed statuses.
  - Resolution: Ensure assignment status is correct before performing actions.

**Section sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L94-L100)
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L119-L125)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L30-L36)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L34-L42)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L114-L116)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L145-L147)

## Conclusion
The driver management endpoints provide robust capabilities for listing, retrieving, updating driver profiles, managing availability and location, and evaluating fairness metrics. The fairness engine offers comprehensive workload analysis and actionable recommendations to maintain equitable assignment distribution. Integrate these endpoints with assignment and delivery management to support efficient and fair dispatch operations.