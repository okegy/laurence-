# Assignment Model

<cite>
**Referenced Files in This Document**
- [assignment.py](file://app/models/assignment.py)
- [schemas/assignment.py](file://app/schemas/assignment.py)
- [crud_assignment.py](file://app/crud/crud_assignment.py)
- [dispatch_engine.py](file://app/services/dispatch_engine.py)
- [assignments.py](file://app/api/v1/endpoints/assignments.py)
- [driver.py](file://app/models/driver.py)
- [delivery.py](file://app/models/delivery.py)
- [fairness_engine.py](file://app/services/fairness_engine.py)
- [difficulty_engine.py](file://app/services/difficulty_engine.py)
- [crud_driver.py](file://app/crud/crud_driver.py)
- [base.py](file://app/db/base.py)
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
This document provides comprehensive documentation for the Assignment model in the OmniFair AI system. The Assignment model manages the pairing of drivers to deliveries, capturing assignment lifecycle timestamps, difficulty and fairness metrics, pay calculations, and reasoning metadata. It integrates with the Dispatch Engine for automated assignment decisions, the Fairness Engine for workload balancing, and the Difficulty Engine for objective difficulty scoring. The document explains the assignment relationship fields, process flow from delivery creation through driver selection to completion, relationship mappings to Driver and Delivery models, assignment logic considering driver availability, workload scores, and fairness metrics, field constraints, validation rules, and cascade behaviors. It also includes examples of assignment creation, status tracking, and query patterns for assignment history and analytics.

## Project Structure
The Assignment model resides in the application's data layer alongside related models and services:
- Models define the database schema and relationships
- Schemas define Pydantic models for API serialization and validation
- CRUD modules encapsulate database operations
- Services implement business logic for dispatch, difficulty, and fairness
- API endpoints expose assignment operations

```mermaid
graph TB
subgraph "Models"
A["Assignment<br/>driver_id, delivery_id,<br/>timestamps, scores, pay, reasoning"]
D["Driver<br/>availability, vehicle type"]
E["Delivery<br/>status, priority, location"]
end
subgraph "Services"
DE["DispatchEngine<br/>cost matrix, pay calculation"]
FE["FairnessEngine<br/>workload, fatigue, recommendations"]
KE["DifficultyEngine<br/>difficulty score, level"]
end
subgraph "CRUD"
CA["CRUDAssignment<br/>queries, updates"]
CD["CRUDDriver<br/>availability filters"]
end
subgraph "API"
API["Assignments Endpoint<br/>create, accept, complete"]
end
A --> D
A --> E
DE --> A
FE --> DE
KE --> DE
CA --> A
CD --> DE
API --> CA
```

**Diagram sources**
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [driver.py](file://app/models/driver.py#L25-L44)
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L578)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [crud_driver.py](file://app/crud/crud_driver.py#L7-L43)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L11-L159)

**Section sources**
- [assignment.py](file://app/models/assignment.py#L1-L63)
- [schemas/assignment.py](file://app/schemas/assignment.py#L1-L57)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L1-L56)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L1-L159)
- [driver.py](file://app/models/driver.py#L1-L44)
- [delivery.py](file://app/models/delivery.py#L1-L64)
- [fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)
- [crud_driver.py](file://app/crud/crud_driver.py#L1-L43)
- [base.py](file://app/db/base.py#L1-L9)

## Core Components
- Assignment model: central entity linking Driver and Delivery, tracking timestamps, difficulty/fairness scores, pay components, and reasoning metadata
- Assignment schemas: Pydantic models for create/update operations and database serialization
- CRUDAssignment: database queries and updates for assignment records
- DispatchEngine: optimization engine that selects drivers, computes costs, calculates pay, and generates reasoning
- FairnessEngine: evaluates driver workload history and fatigue to influence assignment decisions
- DifficultyEngine: computes objective difficulty score and level for deliveries
- Assignments API: endpoints for creating, accepting, completing assignments, and retrieving assignment history

**Section sources**
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [schemas/assignment.py](file://app/schemas/assignment.py#L6-L57)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L578)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L11-L159)

## Architecture Overview
The Assignment model participates in a multi-service architecture:
- DispatchEngine orchestrates assignment creation by evaluating feasibility, difficulty, fairness, and urgency
- FairnessEngine and DifficultyEngine provide metrics used in cost computation
- CRUDAssignment persists assignments and exposes query helpers
- Assignments API validates requests, enforces business rules, and updates related entities

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Assignments Endpoint"
participant Dispatch as "DispatchEngine"
participant Diff as "DifficultyEngine"
participant Fair as "FairnessEngine"
participant CRUD as "CRUDAssignment"
participant Driver as "Driver"
participant Delivery as "Delivery"
Client->>API : POST /assignments
API->>Driver : Validate driver exists and available
API->>Delivery : Validate delivery exists and unassigned
API->>Dispatch : optimize_assignments()
Dispatch->>Diff : evaluate_delivery_difficulty()
Dispatch->>Fair : evaluate_driver_fairness()
Dispatch-->>API : DispatchResult
API->>CRUD : create(AssignmentCreate)
CRUD-->>API : Assignment
API->>Delivery : update_status(ASSIGNED)
API-->>Client : Assignment
```

**Diagram sources**
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L24-L53)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L354-L379)
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L130)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [driver.py](file://app/models/driver.py#L25-L44)
- [delivery.py](file://app/models/delivery.py#L24-L64)

## Detailed Component Analysis

### Assignment Model Fields and Constraints
- Identity and relationships
  - id: integer primary key
  - driver_id: integer foreign key to Driver.id, not null
  - delivery_id: integer foreign key to Delivery.id, not null
- Status and timestamps
  - status: enum AssignmentStatus with values assigned, accepted, in_progress, completed, cancelled
  - assigned_at: timestamp with server default
  - accepted_at, started_at, completed_at: nullable timestamps
- Difficulty and fairness
  - difficulty_score: float 0.0–1.0, not null
  - difficulty_level: enum DifficultyLevel (L1–L4), not null
  - fairness_score: float 0.0–1.0, not null
- Pay calculation
  - base_pay, difficulty_bonus, traffic_bonus, weather_bonus, fairness_compensation, final_pay: floats, not null except defaults
- Reasoning and metadata
  - explanation: text, nullable
  - reasoning_metadata: JSON, nullable
- Post-completion metrics
  - actual_duration (minutes), actual_distance (km), driver_rating (1–5): nullable
- Relationships
  - driver: relationship to Driver with back_populates
  - delivery: relationship to Delivery with back_populates

Field constraints and validation rules observed in the codebase:
- driver_id and delivery_id are required foreign keys
- status defaults to assigned
- difficulty_score, difficulty_level, fairness_score, and pay fields are required
- timestamps are managed via SQLAlchemy defaults and explicit updates
- reasoning_metadata stores structured data for auditability

**Section sources**
- [assignment.py](file://app/models/assignment.py#L25-L63)

### Assignment Status Lifecycle
The AssignmentStatus enum defines the lifecycle:
- ASSIGNED: initial state after creation
- ACCEPTED: driver accepts the assignment
- IN_PROGRESS: driver starts the delivery
- COMPLETED: driver completes the delivery
- CANCELLED: assignment canceled

The API enforces state transitions and restricts actions to authorized users.

**Section sources**
- [assignment.py](file://app/models/assignment.py#L12-L17)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L97-L159)

### Relationship Mappings to Driver and Delivery
- Assignment belongs to Driver via driver_id
- Assignment belongs to Delivery via delivery_id
- Driver has many Assignments
- Delivery has one Assignment (uselist=False)

These relationships enable navigation from driver to their assignments, and from delivery to its assignment.

**Section sources**
- [assignment.py](file://app/models/assignment.py#L61-L63)
- [driver.py](file://app/models/driver.py#L42-L43)
- [delivery.py](file://app/models/delivery.py#L63-L64)

### Assignment Process Flow
End-to-end flow from delivery creation to completion:
1. Delivery is created with status pending
2. DispatchEngine identifies available drivers and feasible assignments
3. DifficultyEngine computes difficulty score and level for the delivery
4. FairnessEngine evaluates driver workload and fatigue
5. DispatchEngine constructs AssignmentCandidate with cost breakdown and reasoning
6. Assignments API validates uniqueness and availability, creates Assignment record, and updates Delivery status to assigned
7. Driver accepts assignment (status becomes accepted)
8. Driver marks start (status in_progress)
9. Driver completes assignment with actual_duration, actual_distance, and optional driver_rating; status becomes completed

```mermaid
flowchart TD
Start(["Delivery Created"]) --> Pending["Delivery Status: PENDING"]
Pending --> Optimize["DispatchEngine.optimize_assignments()"]
Optimize --> Feasible{"Feasible Candidate?"}
Feasible --> |No| Unassigned["Unassigned Deliveries"]
Feasible --> |Yes| Create["Create Assignment Record"]
Create --> Assigned["Assignment Status: ASSIGNED"]
Assigned --> Accepted["Driver Accepts"]
Accepted --> InProgress["Driver Starts"]
InProgress --> Completed["Driver Completes"]
Completed --> Analytics["Analytics & Metrics"]
```

**Diagram sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L24-L53)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L34-L54)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L24-L53)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L34-L54)

### Assignment Logic: Availability, Workload, and Fairness
- Driver availability: DispatchEngine filters drivers by DriverStatus.AVAILABLE and verification status
- Workload scoring: FairnessEngine calculates fairness index, fatigue score, and recommends prioritization/rest
- Cost function: DispatchEngine weights distance, fairness, fatigue, difficulty, and urgency to compute total cost
- Pay calculation: Base pay derived from distance and difficulty level; bonuses and fairness compensation applied based on context and fairness index

```mermaid
classDiagram
class DispatchEngine {
+optimize_assignments()
+create_assignments()
-_evaluate_assignment_candidate()
-_calculate_cost_matrix()
-_calculate_final_pay()
}
class FairnessEngine {
+calculate_driver_fairness()
-_calculate_fairness_index()
-_calculate_fatigue_score()
}
class DifficultyEngine {
+calculate_difficulty()
-_calculate_package_difficulty()
-_calculate_distance_difficulty()
}
class Assignment {
+difficulty_score
+difficulty_level
+fairness_score
+final_pay
+explanation
+reasoning_metadata
}
DispatchEngine --> Assignment : "creates"
DispatchEngine --> FairnessEngine : "uses"
DispatchEngine --> DifficultyEngine : "uses"
```

**Diagram sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L578)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [assignment.py](file://app/models/assignment.py#L25-L63)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L217-L490)
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L130)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L98-L145)

### Field Constraints, Validation Rules, and Cascade Behaviors
- Foreign key constraints
  - driver_id references Driver.id
  - delivery_id references Delivery.id
- Not-null constraints
  - driver_id, delivery_id, difficulty_score, difficulty_level, fairness_score, base_pay, final_pay
- Default values
  - status defaults to assigned
  - assigned_at defaults to server timestamp
  - bonus fields default to zero
- Validation in API
  - Ensures delivery exists and is unassigned
  - Ensures driver exists and is available
  - Enforces state transitions for accept and complete operations
- Cascade behaviors
  - The database schema in the legacy backend migration defines foreign keys with ON DELETE clauses for drivers and routes. The current Assignment model file does not declare explicit cascade options in SQLAlchemy. Therefore, default cascade behavior applies unless overridden in the database schema or ORM configuration.

Note: The current Assignment model file does not specify cascade behaviors. The legacy backend migration shows foreign key constraints but does not define cascade rules. Consult the active database schema for precise cascade behavior.

**Section sources**
- [assignment.py](file://app/models/assignment.py#L28-L30)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L34-L51)
- [crud_driver.py](file://app/crud/crud_driver.py#L11-L15)
- [base.py](file://app/db/base.py#L1-L9)

### Examples: Creation, Status Tracking, and Query Patterns
- Creating an assignment
  - Use Assignments endpoint POST with driver_id and delivery_id
  - The endpoint validates existence and availability, prevents duplicate assignments, and updates delivery status to assigned
  - Reference: [assignments.py](file://app/api/v1/endpoints/assignments.py#L24-L53)
- Accepting an assignment
  - Driver endpoint PUT /{assignment_id}/accept updates status to accepted and sets accepted_at
  - Reference: [assignments.py](file://app/api/v1/endpoints/assignments.py#L97-L123)
- Completing an assignment
  - Driver endpoint PUT /{assignment_id}/complete updates status to completed, sets completed_at, and records actual_duration, actual_distance, and optional driver_rating
  - Reference: [assignments.py](file://app/api/v1/endpoints/assignments.py#L125-L159)
- Retrieving assignment history
  - Get assignments with pagination
  - Get driver-specific assignments and active assignments
  - References:
    - [assignments.py](file://app/api/v1/endpoints/assignments.py#L11-L22)
    - [assignments.py](file://app/api/v1/endpoints/assignments.py#L55-L95)
- Query patterns via CRUD
  - Get assignments by driver_id, by delivery_id, recent assignments, and active assignments
  - References:
    - [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L32)
    - [crud_assignment.py](file://app/crud/crud_assignment.py#L34-L54)

**Section sources**
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L11-L159)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)

## Dependency Analysis
The Assignment model interacts with multiple components:
- Models: Driver, Delivery
- Services: DispatchEngine, FairnessEngine, DifficultyEngine
- CRUD: CRUDAssignment, CRUDDriver
- API: Assignments endpoints

```mermaid
graph LR
Assignment["Assignment Model"] --> Driver["Driver Model"]
Assignment --> Delivery["Delivery Model"]
Assignment --> CRUDAssignment["CRUDAssignment"]
CRUDAssignment --> Driver
CRUDAssignment --> Delivery
DispatchEngine["DispatchEngine"] --> Assignment
DispatchEngine --> FairnessEngine["FairnessEngine"]
DispatchEngine --> DifficultyEngine["DifficultyEngine"]
AssignmentsAPI["Assignments Endpoint"] --> CRUDAssignment
AssignmentsAPI --> Driver
AssignmentsAPI --> Delivery
```

**Diagram sources**
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [driver.py](file://app/models/driver.py#L25-L44)
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L578)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L11-L159)

**Section sources**
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L578)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L11-L159)

## Performance Considerations
- Cost matrix computation: The DispatchEngine builds a cost matrix for drivers versus deliveries; performance scales with O(N×M) where N is available drivers and M is valid deliveries. Consider indexing driver availability and delivery constraints to reduce candidate sets.
- Fairness calculations: FairnessEngine aggregates recent assignments; ensure indices on assignment timestamps and driver_id for efficient filtering.
- Pay computations: DispatchEngine estimates and finalizes pay; keep calculations lightweight and avoid repeated recomputation.
- API throughput: Batch operations for dispatch and assignment updates can improve throughput; ensure database connection pooling and transaction batching.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Duplicate assignment for a delivery
  - Symptom: Attempting to create an assignment for a delivery that already has an assignment
  - Resolution: The API checks for existing assignments and raises an error; ensure dispatch logic deduplicates or filters out assigned deliveries
  - Reference: [assignments.py](file://app/api/v1/endpoints/assignments.py#L39-L41)
- Driver not found or unavailable
  - Symptom: 404 for driver not found; assignment fails due to availability filter
  - Resolution: Verify driver existence and status; use get_available_drivers to ensure availability
  - References:
    - [assignments.py](file://app/api/v1/endpoints/assignments.py#L44-L46)
    - [crud_driver.py](file://app/crud/crud_driver.py#L11-L15)
- Invalid state transitions
  - Symptom: Accept or complete fails due to invalid status
  - Resolution: Ensure proper state progression: ASSIGNED → ACCEPTED → IN_PROGRESS → COMPLETED
  - References:
    - [assignments.py](file://app/api/v1/endpoints/assignments.py#L114-L115)
    - [assignments.py](file://app/api/v1/endpoints/assignments.py#L145-L146)
- Missing cascade behavior
  - Symptom: Orphaned assignments or constraint violations when deleting drivers or deliveries
  - Resolution: Confirm database schema cascade rules; the current model file does not define explicit cascades
  - References:
    - [assignment.py](file://app/models/assignment.py#L28-L30)
    - [base.py](file://app/db/base.py#L1-L9)

**Section sources**
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L34-L51)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L97-L159)
- [crud_driver.py](file://app/crud/crud_driver.py#L11-L15)
- [assignment.py](file://app/models/assignment.py#L28-L30)
- [base.py](file://app/db/base.py#L1-L9)

## Conclusion
The Assignment model in OmniFair AI centralizes the driver-delivery pairing process, integrating difficulty and fairness considerations into automated decision-making. Its relationships with Driver and Delivery, combined with robust CRUD and API support, enable lifecycle management from creation to completion. The DispatchEngine, FairnessEngine, and DifficultyEngine collaborate to ensure efficient and equitable assignments. Adhering to the documented constraints, validation rules, and query patterns ensures reliable operation and maintainable analytics.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Appendix A: Assignment Status Transition Diagram
```mermaid
stateDiagram-v2
[*] --> Assigned
Assigned --> Accepted : "driver accepts"
Assigned --> Cancelled : "cancellation"
Accepted --> In_Progress : "driver starts"
Accepted --> Cancelled : "cancellation"
In_Progress --> Completed : "driver completes"
In_Progress --> Cancelled : "cancellation"
Completed --> [*]
Cancelled --> [*]
```

**Diagram sources**
- [assignment.py](file://app/models/assignment.py#L12-L17)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L97-L159)