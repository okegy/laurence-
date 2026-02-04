# Dispatch Engine

<cite>
**Referenced Files in This Document**
- [dispatch_engine.py](file://app/services/dispatch_engine.py)
- [difficulty_engine.py](file://app/services/difficulty_engine.py)
- [fairness_engine.py](file://app/services/fairness_engine.py)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py)
- [assignment.py](file://app/models/assignment.py)
- [driver.py](file://app/models/driver.py)
- [delivery.py](file://app/models/delivery.py)
- [crud_assignment.py](file://app/crud/crud_assignment.py)
- [crud_driver.py](file://app/crud/crud_driver.py)
- [crud_delivery.py](file://app/crud/crud_delivery.py)
- [assignment.py](file://app/schemas/assignment.py)
- [README.md](file://README.md)
- [SYSTEM_OVERVIEW.md](file://SYSTEM_OVERVIEW.md)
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
This document explains the dispatch engine that powers the Hungarian-algorithm-inspired assignment optimization system. It balances efficiency and fairness in driver-delivery assignments, integrates difficulty scoring and fairness engines, persists assignments, and supports real-time updates. The system provides human-readable reasoning for each assignment, handles constraints (distance, availability, vehicle compatibility), and offers simulation and batch dispatch capabilities.

## Project Structure
The dispatch engine is implemented as a service module with supporting models, CRUD helpers, and API endpoints. The key modules are:
- Dispatch engine service: computes costs, evaluates feasibility, and generates assignments
- Difficulty engine: computes objective delivery difficulty
- Fairness engine: computes driver fairness and fatigue metrics
- API endpoints: expose dispatch, batch dispatch, previews, and settings
- Persistence: SQLAlchemy models and CRUD for assignments, drivers, and deliveries
- Schemas: Pydantic models for typed request/response payloads

```mermaid
graph TB
subgraph "API Layer"
E1["dispatch.py<br/>Endpoints"]
end
subgraph "Services"
S1["dispatch_engine.py<br/>DispatchEngine"]
S2["difficulty_engine.py<br/>DifficultyEngine"]
S3["fairness_engine.py<br/>FairnessEngine"]
end
subgraph "Persistence"
M1["models/assignment.py"]
M2["models/driver.py"]
M3["models/delivery.py"]
C1["crud/crud_assignment.py"]
C2["crud/crud_driver.py"]
C3["crud/crud_delivery.py"]
end
E1 --> S1
S1 --> S2
S1 --> S3
S1 --> C2
S1 --> C3
S1 --> C1
C1 --> M1
C2 --> M2
C3 --> M3
```

**Diagram sources**
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L578)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [driver.py](file://app/models/driver.py#L25-L44)
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [crud_driver.py](file://app/crud/crud_driver.py#L7-L43)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L7-L27)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L13)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [README.md](file://README.md#L167-L189)
- [SYSTEM_OVERVIEW.md](file://SYSTEM_OVERVIEW.md#L40-L83)

## Core Components
- DispatchEngine: orchestrates assignment optimization, cost matrix computation, greedy assignment solving, and assignment creation/persistence
- DifficultyEngine: computes normalized difficulty score and difficulty level from package, distance, accessibility, traffic, weather, and timing
- FairnessEngine: computes driver fairness index, fatigue score, and recommendations based on recent assignments and team averages
- API endpoints: expose assignment optimization, batch dispatch, preview, and settings retrieval
- Persistence: models and CRUD for drivers, deliveries, and assignments

Key responsibilities:
- Multi-objective cost function: distance, fairness, fatigue, difficulty, urgency
- Constraint handling: availability, distance, vehicle compatibility
- Assignment persistence and status updates
- Human-readable reasoning and explanations
- Simulation and batch dispatch modes

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L172)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L146)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L131)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L138)

## Architecture Overview
The dispatch engine follows a service-layer architecture:
- API endpoints accept requests and delegate to convenience functions
- DispatchEngine coordinates difficulty and fairness evaluations, constructs a cost matrix, and greedily assigns
- Assignment records are persisted with explanations and reasoning metadata
- Real-time updates are supported via API and background tasks

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "dispatch.py"
participant Engine as "DispatchEngine"
participant Diff as "DifficultyEngine"
participant Fair as "FairnessEngine"
participant DB as "DB (CRUD)"
participant Model as "Models"
Client->>API : POST /api/v1/dispatch/assign
API->>Engine : dispatch_deliveries()/create_optimized_assignments()
Engine->>DB : get_available_drivers(), get_pending_deliveries()
Engine->>Diff : evaluate_delivery_difficulty()
Engine->>Fair : evaluate_driver_fairness()
Engine->>Engine : _calculate_cost_matrix(), _solve_assignment_problem()
Engine->>DB : create Assignment (persist)
DB-->>Engine : Assignment
Engine-->>API : DispatchResult
API-->>Client : DispatchResult
```

**Diagram sources**
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L78)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L353-L379)
- [fairness_engine.py](file://app/services/fairness_engine.py#L551-L561)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)

## Detailed Component Analysis

### DispatchEngine: Multi-Objective Assignment Optimization
DispatchEngine implements a greedy, Hungarian-like solver:
- Feasibility checks: driver availability, distance limits, vehicle compatibility
- Cost components:
  - Distance cost: proximity to pickup normalized by maximum reasonable distance
  - Fairness cost: inverted fairness index with recommendation multipliers
  - Fatigue cost: derived from driver fatigue score
  - Difficulty cost: scaled difficulty score
  - Urgency cost: priority and time-window urgency capped at 1.0
- Weighted total cost: combines components according to predefined weights
- Assignment creation: persists assignments with difficulty/fairness scores, pay calculations, and reasoning metadata

```mermaid
classDiagram
class DispatchEngine {
+optimize_assignments(delivery_ids, context, constraints) DispatchResult
+create_assignments(result, context) List[Assignment]
-_calculate_cost_matrix(drivers, deliveries, context) (List[List[float]], Dict)
-_evaluate_assignment_candidate(driver, delivery, context) AssignmentCandidate?
-_is_assignment_feasible(driver, delivery) bool
-_calculate_distance_cost(driver, delivery) float
-_calculate_fairness_cost(fairness_result) float
-_calculate_fatigue_cost(fairness_result) float
-_calculate_difficulty_cost(difficulty_result) float
-_calculate_urgency_cost(delivery, context) float
-_solve_assignment_problem(matrix, candidates, drivers, deliveries) List[AssignmentCandidate]
-_estimate_pay(delivery, difficulty_level) float
-_calculate_final_pay(candidate, context) float
-_generate_assignment_reasoning(...) string
-_generate_optimization_summary(...) Dict
}
class AssignmentCandidate {
+int driver_id
+int delivery_id
+float total_cost
+Dict cost_breakdown
+float difficulty_score
+Enum difficulty_level
+float fairness_score
+float estimated_pay
+string reasoning
}
class DispatchResult {
+List[AssignmentCandidate] assignments
+List[int] unassigned_deliveries
+Dict optimization_summary
+float total_cost
+float average_fairness
}
DispatchEngine --> AssignmentCandidate : "produces"
DispatchEngine --> DispatchResult : "returns"
```

**Diagram sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L230-L256)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L258-L324)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L326-L353)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L355-L421)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L423-L452)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L454-L489)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L491-L524)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L526-L564)

### Cost Function Formulation
The total cost for a driver-delivery pair is computed as:
- distance_cost × weight_distance
- fairness_cost × weight_fairness
- fatigue_cost × weight_fatigue
- difficulty_cost × weight_difficulty
- urgency_cost × weight_urgency

Weights and pay rates are configurable. Costs are normalized to [0.0, 1.0] where applicable.

```mermaid
flowchart TD
Start(["Evaluate Candidate"]) --> Feasible{"Feasible?"}
Feasible --> |No| Skip["Return None"]
Feasible --> |Yes| Diff["Compute Difficulty Score"]
Feasible --> |Yes| Fair["Compute Fairness Index & Factors"]
Diff --> Dist["Distance Cost"]
Fair --> FairCost["Fairness Cost"]
Fair --> Fatigue["Fatigue Cost"]
Fair --> DiffCost["Difficulty Cost"]
Fair --> Urgency["Urgency Cost"]
Dist --> Total["Weighted Sum"]
FairCost --> Total
Fatigue --> Total
DiffCost --> Total
Urgency --> Total
Total --> Reasoning["Generate Reasoning"]
Reasoning --> End(["AssignmentCandidate"])
```

**Diagram sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L258-L324)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L355-L421)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L88-L107)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L284-L298)

### Hungarian Algorithm Implementation Notes
The current implementation uses a greedy solver:
- Builds a cost matrix from feasible driver-delivery pairs
- Collects all candidates and sorts by total cost ascending
- Greedily assigns the lowest-cost feasible pair until none remain

This greedy approach approximates the optimal solution for bipartite assignment and is efficient for large-scale deployments. For very large matrices, consider augmenting with matrix reduction steps (row/column minima, zero coverage) to further reduce search space.

```mermaid
flowchart TD
A["Build Cost Matrix"] --> B["Collect Candidates"]
B --> C["Sort by Cost Ascending"]
C --> D{"Any Unassigned Pair?"}
D --> |Yes| E["Pick Lowest Cost"]
E --> F{"Driver & Delivery Free?"}
F --> |Yes| G["Assign & Mark Busy"]
F --> |No| H["Skip"]
G --> D
H --> D
D --> |No| I["Return Assignments"]
```

**Diagram sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L423-L452)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L423-L452)

### Integration with Difficulty Scoring and Fairness Engines
- DifficultyEngine: converts raw delivery attributes into a normalized difficulty score and difficulty level, plus factor breakdown and explanation
- FairnessEngine: computes driver fairness index, fatigue score, and recommendation (“prioritize”, “normal”, “rest”), and compares against team averages

These integrations feed into the cost function and reasoning generator.

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L272-L282)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L98-L145)
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L130)
- [fairness_engine.py](file://app/services/fairness_engine.py#L368-L395)

### Assignment Persistence and Real-Time Updates
- After optimization, assignments are persisted with:
  - Driver and delivery IDs
  - Difficulty score and level
  - Fairness score
  - Base and final pay
  - Explanation and reasoning metadata
- Delivery statuses are updated to “assigned”
- CRUD helpers manage recent assignments, active assignments, and completion updates

```mermaid
sequenceDiagram
participant Engine as "DispatchEngine"
participant DB as "CRUDAssignment"
participant Model as "Assignment"
Engine->>DB : create(AssignmentCreate)
DB-->>Engine : Assignment
Engine->>DB : update_status(delivery_id, "assigned")
Engine-->>Engine : Update optimization_summary with created_assignment_ids
```

**Diagram sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L174-L215)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [assignment.py](file://app/schemas/assignment.py#L21-L29)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L174-L215)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L34-L54)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [assignment.py](file://app/schemas/assignment.py#L21-L37)

### API Workflows
- Single dispatch: POST /api/v1/dispatch/assign with delivery IDs, optional context/constraints, and create_assignments flag
- Batch dispatch: POST /api/v1/dispatch/batch with filters and limits
- Preview: GET /api/v1/dispatch/preview/{delivery_id} to see available assignments
- Settings: GET /api/v1/dispatch/optimization-settings to inspect weights and defaults
- Simulation: POST /api/v1/dispatch/simulate to test scenarios without persisting

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "dispatch.py"
participant Engine as "DispatchEngine"
Client->>API : POST /api/v1/dispatch/batch
API->>API : Filter pending deliveries
API->>Engine : dispatch_deliveries()/create_optimized_assignments()
Engine-->>API : DispatchResult
API-->>Client : DispatchResult with created_assignment_ids
```

**Diagram sources**
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L80-L138)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L568-L596)

**Section sources**
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L138)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L276-L317)

### Concrete Examples: Assignment Reasoning and Constraint Handling
- Example reasoning highlights driver recommendation, difficulty level, distance proximity, and vehicle compatibility
- Constraints enforced:
  - Driver availability and verification
  - Maximum distance threshold
  - Vehicle compatibility mapping
  - Optional priority override for urgency

These examples demonstrate how the system balances fairness and efficiency while remaining transparent.

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L491-L524)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L326-L353)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L394-L421)

## Dependency Analysis
The dispatch engine depends on:
- DifficultyEngine for objective difficulty scoring
- FairnessEngine for driver fairness and fatigue metrics
- CRUD helpers for retrieving drivers, deliveries, and persisting assignments
- SQLAlchemy models for typed persistence

```mermaid
graph LR
DE["DispatchEngine"] --> DF["DifficultyEngine"]
DE --> FE["FairnessEngine"]
DE --> CD["CRUDDriver"]
DE --> CL["CRUDDelivery"]
DE --> CA["CRUDAssignment"]
CA --> AM["Assignment Model"]
CD --> DM["Driver Model"]
CL --> DL["Delivery Model"]
```

**Diagram sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L26-L27)
- [crud_driver.py](file://app/crud/crud_driver.py#L7-L43)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L7-L27)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [driver.py](file://app/models/driver.py#L25-L44)
- [delivery.py](file://app/models/delivery.py#L24-L64)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L22-L28)
- [crud_driver.py](file://app/crud/crud_driver.py#L11-L15)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L8-L11)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L22)

## Performance Considerations
- Greedy solver scalability: O(N^2 log N) sorting dominates; practical for moderate to large datasets
- Cost matrix sparsity: feasibility checks prune invalid pairs early
- Caching and batching: use batch endpoints to process many deliveries efficiently
- Real-time updates: leverage API endpoints and background tasks for continuous optimization
- Tuning weights: adjust cost weights and constraints per operational needs

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- No available drivers: engine returns unassigned deliveries and error summary
- No valid deliveries: returns empty assignments with appropriate summary
- Feasibility failures: verify driver availability, distance limits, and vehicle compatibility
- Pay discrepancies: review base pay rates and bonus multipliers for traffic/weather/fairness
- Debugging reasoning: inspect assignment explanation and reasoning metadata fields

Operational tips:
- Use simulation endpoint to test scenarios without persisting
- Inspect optimization settings for weights and constraints
- Review fairness metrics and recommendations for drivers needing attention

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L129-L145)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L568-L596)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L276-L317)
- [fairness_engine.py](file://app/services/fairness_engine.py#L182-L223)

## Conclusion
The dispatch engine implements a fairness-aware, multi-objective assignment system that balances efficiency and equity. By integrating difficulty scoring and fairness engines, persisting assignments with rich explanations, and exposing flexible APIs for single dispatch, batch processing, and simulation, the system delivers transparency, scalability, and real-time responsiveness suitable for production deployment.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Definitions
- POST /api/v1/dispatch/assign: Optimize and optionally create assignments
- POST /api/v1/dispatch/batch: Batch dispatch pending deliveries
- GET /api/v1/dispatch/preview/{delivery_id}: Preview assignments for a delivery
- GET /api/v1/dispatch/available-drivers: List drivers with fairness info
- GET /api/v1/dispatch/pending-deliveries: List pending deliveries
- GET /api/v1/dispatch/optimization-settings: View weights, constraints, and pay rates
- POST /api/v1/dispatch/simulate: Run simulation without persistence

**Section sources**
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L350)

### Data Models Overview
- Assignment: stores driver-delivery pairing, difficulty/fairness scores, pay components, and explanations
- Driver: driver profile, status, vehicle type, and location
- Delivery: delivery details, priority, and status

**Section sources**
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [driver.py](file://app/models/driver.py#L25-L44)
- [delivery.py](file://app/models/delivery.py#L24-L64)