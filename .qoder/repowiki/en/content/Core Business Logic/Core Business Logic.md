# Core Business Logic

<cite>
**Referenced Files in This Document**
- [dispatch_engine.py](file://app/services/dispatch_engine.py)
- [fairness_engine.py](file://app/services/fairness_engine.py)
- [difficulty_engine.py](file://app/services/difficulty_engine.py)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py)
- [fairness.py](file://app/api/v1/endpoints/fairness.py)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py)
- [fairness_metric.py](file://app/models/fairness_metric.py)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py)
- [assignment.py](file://app/models/assignment.py)
- [crud_assignment.py](file://app/crud/crud_assignment.py)
- [crud_driver.py](file://app/crud/crud_driver.py)
- [test_difficulty_engine.py](file://tests/test_difficulty_engine.py)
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
This document explains the core business logic powering OmniFair AI’s fairness-aware dispatch system. It focuses on three primary engines:
- Dispatch Optimization Engine: Assigns deliveries efficiently and fairly using a greedy, Hungarian-inspired assignment process with a composite cost function.
- Fairness Memory Engine: Tracks driver workload over a rolling 7-day window to compute fairness indices and fatigue penalties.
- Difficulty Scoring Engine: Computes objective difficulty scores considering traffic, weather, package attributes, and time-of-day factors.

The system balances multi-objective constraints across efficiency, fairness, and operational feasibility, and exposes APIs for real-time dispatch decisions, batch operations, and fairness monitoring.

## Project Structure
The core engines reside under app/services and are exposed via FastAPI endpoints under app/api/v1/endpoints. Persistence is handled by SQLAlchemy models and CRUD layers.

```mermaid
graph TB
subgraph "API Layer"
DAPI["dispatch.py"]
FAPI["fairness.py"]
KAPI["difficulty.py"]
end
subgraph "Services"
DE["DispatchEngine<br/>dispatch_engine.py"]
FE["FairnessEngine<br/>fairness_engine.py"]
KE["DifficultyEngine<br/>difficulty_engine.py"]
end
subgraph "Persistence"
AM["Assignment model<br/>assignment.py"]
FM["FairnessMetric model<br/>fairness_metric.py"]
CFM["CRUDFairnessMetric<br/>crud_fairness_metric.py"]
CA["CRUDAssignment<br/>crud_assignment.py"]
CD["CRUDDriver<br/>crud_driver.py"]
end
DAPI --> DE
FAPI --> FE
KAPI --> KE
DE --> KE
DE --> FE
DE --> CA
DE --> CD
FE --> CFM
FE --> CA
FE --> CD
DE --> AM
FE --> FM
```

**Diagram sources**
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L254)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L1-L138)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)
- [assignment.py](file://app/models/assignment.py#L1-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L1-L51)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L1-L28)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L1-L56)
- [crud_driver.py](file://app/crud/crud_driver.py#L1-L43)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L254)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L1-L138)

## Core Components
- Dispatch Optimization Engine
  - Implements a greedy, Hungarian-inspired assignment solver on a cost matrix built from driver-delivery pairs.
  - Cost function combines distance, fairness, fatigue, difficulty, and urgency with configurable weights.
  - Generates human-readable reasoning and pay estimates, and persists assignments with difficulty and fairness scores.
- Fairness Memory Engine
  - Computes driver fairness index over a 7-day window using assignment counts, difficulty distribution, extreme route counts, fatigue, and rest periods.
  - Provides recommendations (“prioritize”, “normal”, “rest”) and team-level summaries.
- Difficulty Scoring Engine
  - Scores deliveries on a 0.0–1.0 scale using weighted factors: package, distance/duration, accessibility, traffic, weather, and timing.
  - Produces difficulty levels (L1–L4) and detailed explanations.

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L578)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)

## Architecture Overview
The dispatch pipeline integrates the three engines: DifficultyEngine informs assignment costs; FairnessEngine influences cost penalties; DispatchEngine solves the assignment; finally, Assignment records are persisted.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "dispatch.py"
participant DE as "DispatchEngine"
participant KE as "DifficultyEngine"
participant FE as "FairnessEngine"
participant DB as "DB"
Client->>API : POST /dispatch/assign
API->>DE : optimize_assignments(delivery_ids, context, constraints)
DE->>DE : _get_available_drivers()
DE->>DE : _get_deliveries()
DE->>KE : evaluate_delivery_difficulty(...)
KE-->>DE : DifficultyResult
DE->>FE : evaluate_driver_fairness(driver_id)
FE-->>DE : FairnessResult
DE->>DE : _calculate_cost_matrix()
DE->>DE : _solve_assignment_problem()
DE-->>API : DispatchResult
API->>DE : create_assignments()
DE->>DB : persist Assignment records
API-->>Client : DispatchResult + created_assignment_ids
```

**Diagram sources**
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L138)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L215)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L354-L379)
- [fairness_engine.py](file://app/services/fairness_engine.py#L552-L561)

## Detailed Component Analysis

### Dispatch Optimization Engine
- Multi-objective cost function:
  - distance: travel proximity and normalized cost
  - fairness: inverted fairness index with recommendation multipliers
  - fatigue: derived from driver fatigue score
  - difficulty: normalized difficulty score
  - urgency: priority and deadline proximity
- Assignment solver:
  - Builds a driver-by-delivery cost matrix.
  - Greedily selects lowest-cost pairings respecting uniqueness constraints.
- Pay computation:
  - Base pay includes base fee and distance rate, adjusted by difficulty multiplier.
  - Bonuses for traffic/weather conditions and fairness compensation for low-fairness drivers.
- Reasoning generation:
  - Summarizes driver selection rationale, difficulty level, distance cost contribution, and vehicle compatibility.

Implementation highlights:
- Cost weights and pay rates are centralized for tuning.
- Constraints include max distance, working hours, rest time, and vehicle compatibility.
- DispatchResult aggregates assignments, unassigned deliveries, and summary statistics.

Concrete examples from the codebase:
- Cost function composition and weighting: [dispatch_engine.py](file://app/services/dispatch_engine.py#L292-L298)
- Greedy assignment solver: [dispatch_engine.py](file://app/services/dispatch_engine.py#L423-L452)
- Final pay calculation with bonuses: [dispatch_engine.py](file://app/services/dispatch_engine.py#L463-L489)
- Assignment reasoning generation: [dispatch_engine.py](file://app/services/dispatch_engine.py#L491-L524)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L23-L138)

### Fairness Memory Engine
- 7-day rolling workload analysis:
  - Counts total assignments, total distance/duration, earnings.
  - Tracks difficulty distribution (L1–L4) and extreme route count (L3+L4).
  - Computes fatigue score via exponential accumulation of consecutive difficult assignments.
  - Counts rest periods and tracks overtime.
- Fairness index calculation:
  - Weighted components: assignment count fairness, difficulty fairness, extreme route fairness, fatigue penalty, and rest bonus.
- Recommendations:
  - “prioritize” for low fairness or underworked drivers.
  - “rest” for overworked or high-fatigue drivers.
  - “normal” otherwise.
- Team-level insights:
  - Aggregates driver fairness for visibility and intervention triggers.

Implementation highlights:
- FairnessMetric persistence model stores computed metrics and metadata.
- CRUD helpers support latest and period-specific retrievals.
- Team fairness summary and drivers-needing-attention endpoint.

Concrete examples from the codebase:
- Fatigue score calculation with exponential decay: [fairness_engine.py](file://app/services/fairness_engine.py#L368-L395)
- Fairness index weighted components: [fairness_engine.py](file://app/services/fairness_engine.py#L319-L366)
- Recommendation logic: [fairness_engine.py](file://app/services/fairness_engine.py#L468-L480)
- Periodic metric updates: [fairness_engine.py](file://app/services/fairness_engine.py#L132-L181)

**Section sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L578)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L27)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L100-L132)

### Difficulty Scoring Engine
- Factors and weights:
  - Package: weight/size/value
  - Distance/Duration: normalized by baseline
  - Accessibility: floors and elevator availability
  - Traffic/Weather: severity mapping
  - Timing: rush hour, night, weekend modifiers
- Normalized score and difficulty levels:
  - Levels L1–L4 mapped by thresholds.
- Explanations:
  - Human-readable breakdown of contributing factors.

Implementation highlights:
- Modular factor scorers combined with weighted aggregation.
- Consistent normalization and bounded outputs.
- Endpoint for evaluating existing deliveries with contextual conditions.

Concrete examples from the codebase:
- Package difficulty scoring: [difficulty_engine.py](file://app/services/difficulty_engine.py#L147-L192)
- Traffic and weather mappings: [difficulty_engine.py](file://app/services/difficulty_engine.py#L247-L266)
- Score-to-level mapping: [difficulty_engine.py](file://app/services/difficulty_engine.py#L281-L286)
- Evaluation convenience function: [difficulty_engine.py](file://app/services/difficulty_engine.py#L354-L379)

**Section sources**
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L19-L62)
- [test_difficulty_engine.py](file://tests/test_difficulty_engine.py#L15-L293)

### Class Model: Assignment and FairnessMetric
```mermaid
classDiagram
class Assignment {
+int id
+int driver_id
+int delivery_id
+float difficulty_score
+enum difficulty_level
+float fairness_score
+float base_pay
+float final_pay
+text explanation
+json reasoning_metadata
}
class FairnessMetric {
+int id
+int driver_id
+datetime period_start
+datetime period_end
+int total_assignments
+float total_distance
+int total_duration
+float total_earnings
+int l1_count
+int l2_count
+int l3_count
+int l4_count
+float average_difficulty
+int extreme_route_count
+float fatigue_score
+float fairness_index
+int consecutive_difficult_days
+int rest_periods
+float overtime_hours
+json calculation_metadata
}
Assignment --> FairnessMetric : "computed metrics inform fairness decisions"
```

**Diagram sources**
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)

**Section sources**
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)

### API Workflows

#### Dispatch Assignment Workflow
```mermaid
sequenceDiagram
participant Admin as "Admin/Dispatcher"
participant API as "dispatch.py"
participant DE as "DispatchEngine"
participant KE as "DifficultyEngine"
participant FE as "FairnessEngine"
participant DB as "DB"
Admin->>API : POST /dispatch/assign (create_assignments=true)
API->>DE : create_optimized_assignments()
DE->>DE : optimize_assignments()
DE->>KE : evaluate_delivery_difficulty()
KE-->>DE : DifficultyResult
DE->>FE : evaluate_driver_fairness()
FE-->>DE : FairnessResult
DE->>DE : _calculate_cost_matrix() + _solve_assignment_problem()
DE->>DB : crud.assignment.create()
DB-->>DE : Assignment
DE-->>API : DispatchResult
API-->>Admin : DispatchResult + created_assignment_ids
```

**Diagram sources**
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L77)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L174-L215)

#### Fairness Evaluation Workflow
```mermaid
sequenceDiagram
participant Dispatcher as "Dispatcher"
participant API as "fairness.py"
participant FE as "FairnessEngine"
participant DB as "DB"
Dispatcher->>API : GET /fairness/{driver_id}
API->>FE : evaluate_driver_fairness()
FE->>DB : fetch recent assignments
FE-->>API : FairnessResult
API-->>Dispatcher : FairnessResult
Dispatcher->>API : POST /fairness/team/summary
API->>FE : get_team_fairness_summary()
FE-->>API : Team summary
API-->>Dispatcher : Team summary
```

**Diagram sources**
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L18-L112)
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L223)

#### Difficulty Evaluation Workflow
```mermaid
sequenceDiagram
participant Dispatcher as "Dispatcher"
participant API as "difficulty.py"
participant KE as "DifficultyEngine"
Dispatcher->>API : POST /difficulty/evaluate-delivery/{delivery_id}
API->>KE : evaluate_delivery_difficulty()
KE-->>API : DifficultyResult
API-->>Dispatcher : DifficultyResult
```

**Diagram sources**
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L34-L62)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L354-L379)

## Dependency Analysis
- DispatchEngine depends on:
  - DifficultyEngine for delivery difficulty scores.
  - FairnessEngine for driver fairness and fatigue metrics.
  - CRUD layers for drivers, deliveries, and assignments.
- FairnessEngine depends on:
  - FairnessMetric persistence and CRUD helpers.
  - Assignment and Driver models for recent activity and counts.
- DifficultyEngine is self-contained and stateless.

```mermaid
graph LR
DE["DispatchEngine"] --> KE["DifficultyEngine"]
DE --> FE["FairnessEngine"]
DE --> CA["CRUDAssignment"]
DE --> CD["CRUDDriver"]
FE --> CFM["CRUDFairnessMetric"]
FE --> CA
FE --> CD
KE --> AM["Assignment model"]
FE --> FM["FairnessMetric model"]
```

**Diagram sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L22-L28)
- [fairness_engine.py](file://app/services/fairness_engine.py#L19-L24)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [crud_driver.py](file://app/crud/crud_driver.py#L7-L43)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L27)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L22-L28)
- [fairness_engine.py](file://app/services/fairness_engine.py#L19-L24)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [crud_driver.py](file://app/crud/crud_driver.py#L7-L43)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L27)

## Performance Considerations
- Complexity:
  - Cost matrix construction: O(D×R) where D is drivers and R is eligible requests.
  - Greedy assignment: sorting by cost followed by linear scan yields approximately O(DR log DR) depending on sort implementation.
- Scaling:
  - Consider reducing the candidate set using spatial/temporal filters or pre-screening feasibility.
  - Batch processing endpoints can cap max deliveries to bound runtime.
- I/O:
  - Fairness metrics are persisted; periodic updates reduce live computation overhead.
- Pay and reasoning:
  - Pay calculations are constant-time; reasoning concatenation is linear in the number of reasons.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common scenarios and resolutions:
- No drivers available:
  - Symptom: Empty assignments with error message in optimization summary.
  - Action: Verify driver availability and verification status.
  - Reference: [dispatch_engine.py](file://app/services/dispatch_engine.py#L129-L136), [crud_driver.py](file://app/crud/crud_driver.py#L11-L15)
- No valid deliveries:
  - Symptom: Empty assignments with error message in optimization summary.
  - Action: Ensure deliveries exist and are in PENDING status.
  - Reference: [dispatch_engine.py](file://app/services/dispatch_engine.py#L138-L145)
- Excessive fatigue penalties:
  - Symptom: Drivers with high fatigue scores are deprioritized.
  - Action: Review recommendation and consider “rest” scheduling.
  - Reference: [fairness_engine.py](file://app/services/fairness_engine.py#L468-L480), [fairness_engine.py](file://app/services/fairness_engine.py#L368-L395)
- Unexpectedly high difficulty scores:
  - Symptom: High L4 assignments despite light packages.
  - Action: Inspect traffic/weather/time-of-day inputs; adjust context accordingly.
  - Reference: [difficulty_engine.py](file://app/services/difficulty_engine.py#L247-L279)
- Pay discrepancies:
  - Symptom: Differences between estimated and final pay.
  - Action: Confirm traffic/weather bonuses and fairness compensation thresholds.
  - Reference: [dispatch_engine.py](file://app/services/dispatch_engine.py#L463-L489)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L129-L145)
- [fairness_engine.py](file://app/services/fairness_engine.py#L468-L480)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L463-L489)

## Conclusion
OmniFair AI’s dispatch system harmonizes efficiency and fairness through a modular, explainable pipeline. The DispatchEngine’s greedy assignment with a tunable cost function ensures timely, fair outcomes. The FairnessEngine’s 7-day memory and fatigue modeling prevents burnout and imbalances. The DifficultyEngine’s multi-factor scoring provides objective, interpretable difficulty assessments. Together, these engines enable robust, scalable, and transparent dispatch decisions.