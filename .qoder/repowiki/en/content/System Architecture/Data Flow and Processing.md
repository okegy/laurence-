# Data Flow and Processing

<cite>
**Referenced Files in This Document**
- [app/main.py](file://app/main.py)
- [backend/app/main.py](file://backend/app/main.py)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py)
- [app/services/pay_engine.py](file://app/services/pay_engine.py)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py)
- [app/api/v1/endpoints/pay.py](file://app/api/v1/endpoints/pay.py)
- [app/models/delivery.py](file://app/models/delivery.py)
- [app/models/assignment.py](file://app/models/assignment.py)
- [app/crud/crud_assignment.py](file://app/crud/crud_assignment.py)
- [backend/app/tasks.py](file://backend/app/tasks.py)
- [backend/app/celery_app.py](file://backend/app/celery_app.py)
- [app/db/session.py](file://app/db/session.py)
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
This document explains the data flow architecture within OmniFair AI, focusing on three primary pathways:
- Dispatch flow: delivery request → difficulty scoring → fairness metrics → assignment optimization
- Pay processing pipeline: assignment → pay calculation with contextual bonuses
- Background processing workflows: scheduled tasks → Celery workers → database updates

It also covers real-time vs batch processing patterns, data transformations, inter-service communication, audit and compliance tracking, and the Redis-backed cache layer. Sequence diagrams illustrate typical user workflows and system interactions.

## Project Structure
OmniFair AI is organized into:
- API layer (FastAPI routers) for dispatch and pay endpoints
- Services layer implementing domain engines (dispatch, fairness, pay)
- Data models and CRUD for persistence
- Background processing via Celery with Redis as broker/backend
- Database session management and Redis client initialization

```mermaid
graph TB
subgraph "API Layer"
DAPI["Dispatch Endpoints"]
PAPI["Pay Endpoints"]
end
subgraph "Services"
DE["DispatchEngine"]
FE["FairnessEngine"]
PE["PayEngine"]
end
subgraph "Data Layer"
Models["Models: Delivery, Assignment"]
CRUD["CRUD: Assignment"]
end
subgraph "Background"
Celery["Celery App"]
Tasks["Tasks Module"]
end
subgraph "Infra"
DB["SQLAlchemy Engine"]
Redis["Redis Client"]
end
DAPI --> DE
DAPI --> FE
PAPI --> PE
DE --> FE
DE --> CRUD
PE --> CRUD
CRUD --> DB
Tasks --> DB
Celery --> Tasks
Celery --> Redis
```

**Diagram sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [app/api/v1/endpoints/pay.py](file://app/api/v1/endpoints/pay.py#L1-L374)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L1-L486)
- [app/models/delivery.py](file://app/models/delivery.py#L1-L64)
- [app/models/assignment.py](file://app/models/assignment.py#L1-L63)
- [app/crud/crud_assignment.py](file://app/crud/crud_assignment.py#L1-L56)
- [backend/app/tasks.py](file://backend/app/tasks.py#L1-L237)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L1-L28)
- [app/db/session.py](file://app/db/session.py#L1-L15)

**Section sources**
- [app/main.py](file://app/main.py#L1-L36)
- [backend/app/main.py](file://backend/app/main.py#L1-L85)
- [app/db/session.py](file://app/db/session.py#L1-L15)

## Core Components
- DispatchEngine: Computes feasibility and costs per driver-delivery pair, applies weights, and produces assignment candidates and optimization summaries.
- FairnessEngine: Aggregates driver workload history and generates fairness index, fatigue score, and recommendations.
- PayEngine: Calculates pay with configurable rates, contextual bonuses, and insurance, returning a detailed breakdown.
- API endpoints: Validate inputs, orchestrate service calls, and return structured results.
- Background tasks: Periodic maintenance and automation tasks executed asynchronously via Celery.

**Section sources**
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L67-L578)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L112-L486)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L23-L350)
- [app/api/v1/endpoints/pay.py](file://app/api/v1/endpoints/pay.py#L23-L374)

## Architecture Overview
The system supports both real-time and batch processing:
- Real-time: API requests trigger dispatch and pay calculations synchronously.
- Batch: Scheduled tasks handle traffic/weather updates, ML model checks, auto-assignment, and driver workload updates.

Inter-service communication occurs through:
- API endpoints invoking service engines
- Service engines using CRUD for persistence
- Celery tasks accessing the database and external APIs

```mermaid
graph TB
Client["Client/Browser"] --> API["FastAPI Endpoints"]
API --> SvcDispatch["DispatchEngine"]
API --> SvcPay["PayEngine"]
SvcDispatch --> SvcFairness["FairnessEngine"]
SvcDispatch --> CRUDAssig["CRUD Assignment"]
SvcPay --> CRUDAssig
CRUDAssig --> DB["Database"]
subgraph "Background"
Scheduler["Celery Beat"]
Worker["Celery Worker"]
TaskTraffic["Task: update_traffic_and_weather"]
TaskAuto["Task: auto_assign_pending_deliveries"]
TaskML["Task: retrain_ml_model"]
TaskWork["Task: update_driver_workload_scores"]
end
Scheduler --> Worker
Worker --> TaskTraffic
Worker --> TaskAuto
Worker --> TaskML
Worker --> TaskWork
TaskTraffic --> DB
TaskAuto --> DB
TaskML --> DB
TaskWork --> DB
```

**Diagram sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L138)
- [app/api/v1/endpoints/pay.py](file://app/api/v1/endpoints/pay.py#L40-L182)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L121-L183)
- [backend/app/tasks.py](file://backend/app/tasks.py#L23-L237)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L9-L28)

## Detailed Component Analysis

### Dispatch Flow: Request → Scoring → Fairness → Optimization
End-to-end dispatch processing:
- Input validation and context preparation
- Candidate evaluation per driver-delivery pair
- Cost matrix construction and assignment selection
- Creation of assignment records and status updates

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Dispatch Endpoint"
participant DE as "DispatchEngine"
participant FE as "FairnessEngine"
participant DB as "Database"
Client->>API : POST /dispatch/assign
API->>DE : dispatch_deliveries(valid_ids, context, constraints)
DE->>FE : evaluate_driver_fairness(driver_id)
FE-->>DE : fairness_result
DE->>DE : _calculate_cost_matrix(...)
DE->>DE : _solve_assignment_problem(...)
DE-->>API : DispatchResult
API-->>Client : {assignments, summary, unassigned}
```

**Diagram sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L77)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L93-L130)

**Section sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L23-L174)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L258-L324)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L93-L130)

### Pay Processing Pipeline: Assignment → Contextual Pay → Breakdown
Real-time pay calculation with configurable rules and contextual bonuses.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Pay Endpoint"
participant PE as "PayEngine"
participant DB as "Database"
Client->>API : GET /pay/calculate/{id}?traffic&weather&time
API->>PE : calculate_assignment_pay(id, traffic, weather, time)
PE->>PE : _calculate_base_pay/_distance_pay/_bonuses
PE->>PE : _calculate_insurance_fee/_fairness_compensation
PE-->>API : PayBreakdown
API-->>Client : {final_pay, breakdown, explanation}
```

**Diagram sources**
- [app/api/v1/endpoints/pay.py](file://app/api/v1/endpoints/pay.py#L40-L110)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L121-L183)

**Section sources**
- [app/api/v1/endpoints/pay.py](file://app/api/v1/endpoints/pay.py#L23-L110)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L112-L183)

### Background Processing Workflows: Scheduled Tasks → Celery Workers → DB Updates
Periodic tasks maintain system health and fairness:
- Traffic/weather updates for deliveries
- Auto-assignment of pending deliveries
- ML model retraining checks
- Driver workload score updates

```mermaid
flowchart TD
Start(["Scheduler Tick"]) --> ChooseTask{"Task Type"}
ChooseTask --> |Traffic/Weather| T1["update_traffic_and_weather"]
ChooseTask --> |Auto-Assign| T2["auto_assign_pending_deliveries"]
ChooseTask --> |ML Retrain| T3["retrain_ml_model"]
ChooseTask --> |Workload Scores| T4["update_driver_workload_scores"]
T1 --> DB["Update Delivery Factors"]
T2 --> DB
T3 --> DB
T4 --> DB
DB --> End(["Commit & Log"])
```

**Diagram sources**
- [backend/app/tasks.py](file://backend/app/tasks.py#L23-L237)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L9-L28)

**Section sources**
- [backend/app/tasks.py](file://backend/app/tasks.py#L23-L237)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L1-L28)

### Data Models and Transformations
Core entities and their roles:
- Delivery: encapsulates pickup/delivery locations, package attributes, priority, and status
- Assignment: links driver and delivery, stores difficulty/fairness scores, pay components, and metadata

```mermaid
erDiagram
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
float estimated_distance
int estimated_duration
datetime delivery_window_start
datetime delivery_window_end
enum priority
enum status
}
ASSIGNMENT {
int id PK
int driver_id FK
int delivery_id FK
enum status
datetime assigned_at
datetime accepted_at
datetime started_at
datetime completed_at
float difficulty_score
enum difficulty_level
float fairness_score
float base_pay
float difficulty_bonus
float traffic_bonus
float weather_bonus
float fairness_compensation
float final_pay
text explanation
json reasoning_metadata
int actual_duration
float actual_distance
float driver_rating
}
DRIVER {
int id PK
string name
enum vehicle_type
enum status
float current_latitude
float current_longitude
float weekly_workload_score
float monthly_workload_score
}
DELIVERY ||--o{ ASSIGNMENT : "has"
DRIVER ||--o{ ASSIGNMENT : "performs"
```

**Diagram sources**
- [app/models/delivery.py](file://app/models/delivery.py#L24-L64)
- [app/models/assignment.py](file://app/models/assignment.py#L25-L63)

**Section sources**
- [app/models/delivery.py](file://app/models/delivery.py#L1-L64)
- [app/models/assignment.py](file://app/models/assignment.py#L1-L63)
- [app/crud/crud_assignment.py](file://app/crud/crud_assignment.py#L1-L56)

### Inter-Service Communication Protocols
- API endpoints depend on SQLAlchemy sessions for database access and invoke service-layer functions
- Services coordinate CRUD operations and cross-service calls (e.g., fairness engine invoked by dispatch engine)
- Background tasks use a dedicated SQLAlchemy session and Celery app configured with Redis

```mermaid
sequenceDiagram
participant API as "Dispatch Endpoint"
participant DE as "DispatchEngine"
participant FE as "FairnessEngine"
participant DB as "Database Session"
API->>DE : optimize_assignments(ids, context)
DE->>DB : query drivers/deliveries
DE->>FE : evaluate_driver_fairness(driver_id)
FE->>DB : query recent assignments
FE-->>DE : fairness_result
DE->>DB : create Assignment records
DE-->>API : DispatchResult
```

**Diagram sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L77)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L93-L130)

**Section sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)

### Audit Trail and Compliance Tracking
- Assignment reasoning and metadata capture contextual factors and optimization details
- Pay breakdown includes calculation timestamps and configuration snapshots
- Background tasks log outcomes and errors for traceability

Recommendations:
- Persist audit logs alongside assignments and deliveries
- Include request/response envelopes for all sensitive operations
- Enforce role-based access controls at the API boundary

**Section sources**
- [app/models/assignment.py](file://app/models/assignment.py#L52-L54)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L165-L183)
- [backend/app/tasks.py](file://backend/app/tasks.py#L23-L69)

### Cache Layer Integration with Redis
- Redis configured as Celery broker and result backend for background tasks
- Database session initializes a Redis client for potential caching (usage not shown in referenced files)

Operational notes:
- Use Redis for short-lived caches (e.g., rate limits, feature flags)
- Ensure cache invalidation on data changes
- Monitor Redis memory and latency

**Section sources**
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L9-L28)
- [app/db/session.py](file://app/db/session.py#L9-L15)

## Dependency Analysis
Key dependencies and coupling:
- API endpoints depend on services and CRUD
- DispatchEngine depends on FairnessEngine and CRUD
- PayEngine depends on CRUD and external context enums
- Background tasks depend on Celery app and SQLAlchemy engine

```mermaid
graph LR
API_D["dispatch.py"] --> DE["DispatchEngine"]
API_P["pay.py"] --> PE["PayEngine"]
DE --> FE["FairnessEngine"]
DE --> CRUD_A["CRUD Assignment"]
PE --> CRUD_A
FE --> CRUD_A
CRUD_A --> DB["SQLAlchemy Engine"]
Tasks["tasks.py"] --> DB
Celery["celery_app.py"] --> Tasks
Celery --> Redis["Redis"]
```

**Diagram sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [app/api/v1/endpoints/pay.py](file://app/api/v1/endpoints/pay.py#L1-L374)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L1-L486)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [app/crud/crud_assignment.py](file://app/crud/crud_assignment.py#L1-L56)
- [backend/app/tasks.py](file://backend/app/tasks.py#L1-L237)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L1-L28)
- [app/db/session.py](file://app/db/session.py#L1-L15)

**Section sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [app/api/v1/endpoints/pay.py](file://app/api/v1/endpoints/pay.py#L1-L374)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L1-L486)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [backend/app/tasks.py](file://backend/app/tasks.py#L1-L237)
- [backend/app/celery_app.py](file://backend/app/celery_app.py#L1-L28)
- [app/db/session.py](file://app/db/session.py#L1-L15)

## Performance Considerations
- DispatchEngine uses a greedy assignment approach with a precomputed cost matrix; consider scaling heuristics for larger fleets
- FairnessEngine aggregates recent assignments; ensure indices exist on relevant columns
- PayEngine computes bonuses in linear passes; keep rule sets minimal and cached where appropriate
- Background tasks are bounded by limits (e.g., batch sizes) and include soft/hard time limits
- Use Redis for hot-path caching and avoid heavy computations in request threads

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and mitigations:
- Validation failures: API endpoints validate existence and status of deliveries and assignments; ensure upstream data integrity
- Service exceptions: PayEngine and FairnessEngine wrap failures for fairness compensation; catch and log appropriately
- Background task errors: Tasks rollback on failure and log errors; monitor Celery worker logs and Redis connectivity
- Health checks: Root and health endpoints verify service readiness and database connectivity

**Section sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L50-L61)
- [app/api/v1/endpoints/pay.py](file://app/api/v1/endpoints/pay.py#L53-L73)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L268-L280)
- [backend/app/tasks.py](file://backend/app/tasks.py#L64-L67)
- [backend/app/main.py](file://backend/app/main.py#L64-L81)

## Conclusion
OmniFair AI’s architecture cleanly separates real-time orchestration (dispatch and pay) from background automation (traffic updates, auto-assignment, model checks, and workload maintenance). The system leverages service engines, robust data models, and Celery for asynchronous workloads, with Redis supporting task coordination. Clear audit trails and permissioned endpoints support compliance, while modular designs enable future enhancements such as explainable ML and expanded fairness metrics.