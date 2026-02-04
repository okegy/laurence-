# Fairness Metric Model

<cite>
**Referenced Files in This Document**
- [fairness_metric.py](file://app/models/fairness_metric.py)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py)
- [schemas/fairness_metric.py](file://app/schemas/fairness_metric.py)
- [fairness_engine.py](file://app/services/fairness_engine.py)
- [driver.py](file://app/models/driver.py)
- [assignment.py](file://app/models/assignment.py)
- [crud_assignment.py](file://app/crud/crud_assignment.py)
- [delivery.py](file://app/models/delivery.py)
- [fairness.py](file://app/api/v1/endpoints/fairness.py)
- [dispatch_engine.py](file://app/services/dispatch_engine.py)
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
This document describes the FairnessMetric model and supporting infrastructure that tracks historical workload and fatigue data for fairness analysis in the OmniFair AI system. It explains how daily workload scores, weekly rolling averages, monthly performance metrics, and fatigue indicators are collected from driver assignments and delivery completions, and how these metrics relate to the Driver and Assignment models for historical tracking. It also documents fairness calculation algorithms, how metrics contribute to assignment decisions, and provides examples of metric updates, historical queries, and analytics reporting patterns.

## Project Structure
The fairness tracking system spans models, CRUD operations, Pydantic schemas, a fairness engine service, and API endpoints. The central model is FairnessMetric, which stores aggregated metrics over a defined time window and links to Driver via a foreign key. The fairness engine calculates metrics from Assignment records and persists them through CRUD operations.

```mermaid
graph TB
FM["FairnessMetric<br/>app/models/fairness_metric.py"]
DRV["Driver<br/>app/models/driver.py"]
ASM["Assignment<br/>app/models/assignment.py"]
CRUDFM["CRUDFairnessMetric<br/>app/crud/crud_fairness_metric.py"]
Schemas["FairnessMetric Schemas<br/>app/schemas/fairness_metric.py"]
Engine["FairnessEngine<br/>app/services/fairness_engine.py"]
API["Fairness API<br/>app/api/v1/endpoints/fairness.py"]
DRV --> ASM
DRV --> FM
ASM --> Engine
Engine --> CRUDFM
CRUDFM --> FM
Schemas --> Engine
API --> Engine
```

**Diagram sources**
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [driver.py](file://app/models/driver.py#L25-L44)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L28)
- [schemas/fairness_metric.py](file://app/schemas/fairness_metric.py#L5-L43)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L181)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L18-L254)

**Section sources**
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [driver.py](file://app/models/driver.py#L25-L44)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L28)
- [schemas/fairness_metric.py](file://app/schemas/fairness_metric.py#L5-L43)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L181)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L18-L254)

## Core Components
- FairnessMetric model: Stores time-windowed fairness metrics linked to a driver, including workload totals, difficulty distribution, fatigue, and fairness index.
- FairnessEngine service: Computes fairness factors from recent Assignments, aggregates team averages, and produces a fairness index and recommendations.
- CRUDFairnessMetric: Provides retrieval and persistence operations for FairnessMetric instances.
- Pydantic schemas: Define serialization and validation for fairness metric requests and responses.
- API endpoints: Expose evaluation, recommendations, summaries, and periodic metric updates.

Key fairness tracking fields:
- Period boundaries: period_start, period_end
- Workload metrics: total_assignments, total_distance, total_duration, total_earnings
- Difficulty distribution: l1_count, l2_count, l3_count, l4_count
- Derived metrics: average_difficulty, extreme_route_count, fatigue_score, fairness_index
- Additional context: consecutive_difficult_days, rest_periods, overtime_hours
- Metadata: calculation_metadata, timestamps calculated_at, updated_at

**Section sources**
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [schemas/fairness_metric.py](file://app/schemas/fairness_metric.py#L5-L43)
- [fairness_engine.py](file://app/services/fairness_engine.py#L26-L62)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L28)

## Architecture Overview
The fairness system integrates with the dispatch pipeline to influence assignment decisions. DispatchEngine evaluates candidates using fairness scores and penalties, while FairnessEngine maintains up-to-date metrics persisted in FairnessMetric.

```mermaid
sequenceDiagram
participant API as "Fairness API<br/>app/api/v1/endpoints/fairness.py"
participant Engine as "FairnessEngine<br/>app/services/fairness_engine.py"
participant CRUD as "CRUDFairnessMetric<br/>app/crud/crud_fairness_metric.py"
participant DB as "Database"
API->>Engine : "update_fairness_metrics(driver_id, days_back)"
Engine->>Engine : "_calculate_fairness_factors(driver_id, days_back)"
Engine->>DB : "query Assignments (recent)"
DB-->>Engine : "Assignment[]"
Engine->>Engine : "_calculate_team_averages(days_back)"
Engine->>DB : "query Assignments (team)"
DB-->>Engine : "Assignment[]"
Engine->>Engine : "_calculate_fairness_index(factors, team_averages)"
Engine->>CRUD : "get_by_driver_and_period(driver_id, period)"
CRUD->>DB : "select FairnessMetric"
DB-->>CRUD : "FairnessMetric | None"
alt exists
CRUD->>DB : "update FairnessMetric"
else new
CRUD->>DB : "insert FairnessMetric"
end
CRUD-->>Engine : "FairnessMetric"
Engine-->>API : "FairnessMetric"
```

**Diagram sources**
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L115-L132)
- [fairness_engine.py](file://app/services/fairness_engine.py#L132-L181)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L14-L26)
- [assignment.py](file://app/models/assignment.py#L25-L63)

## Detailed Component Analysis

### FairnessMetric Model
The FairnessMetric model defines the schema for storing time-windowed fairness metrics. It includes:
- Period markers: period_start, period_end
- Workload aggregations: total_assignments, total_distance, total_duration, total_earnings
- Difficulty distribution counts: l1_count, l2_count, l3_count, l4_count
- Derived metrics: average_difficulty, extreme_route_count, fatigue_score, fairness_index
- Additional context: consecutive_difficult_days, rest_periods, overtime_hours
- Metadata: calculation_metadata (JSON), timestamps calculated_at, updated_at
- Relationship: driver (back-populated from Driver)

```mermaid
classDiagram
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
+dict calculation_metadata
+datetime calculated_at
+datetime updated_at
}
class Driver {
+int id
+int user_id
+string name
+string phone
+enum vehicle_type
+string license_plate
+float current_latitude
+float current_longitude
+enum status
+bool is_verified
+float rating
+int total_deliveries
+datetime created_at
+datetime updated_at
}
FairnessMetric --> Driver : "belongs to"
```

**Diagram sources**
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [driver.py](file://app/models/driver.py#L25-L44)

**Section sources**
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [driver.py](file://app/models/driver.py#L25-L44)

### Fairness Calculation Algorithms
The FairnessEngine computes driver fairness using recent Assignments and compares against team averages. The process includes:
- Factor computation: aggregates recent Assignments to compute totals, difficulty distribution, and derived metrics.
- Team averages: computes average metrics across active drivers for normalization.
- Fairness index: weighted combination of assignment count fairness, difficulty fairness, extreme route fairness, fatigue penalty, and rest period bonus.
- Recommendations: prioritize, normal, or rest based on fatigue, workload level, and fairness index.
- Workload level: ratio of driver assignments to team average categorized into severity buckets.

```mermaid
flowchart TD
Start(["Start"]) --> LoadAssignments["Load recent Assignments for driver"]
LoadAssignments --> ComputeTotals["Compute totals:<br/>assignments, distance, duration, earnings"]
ComputeTotals --> DiffDist["Count difficulty levels:<br/>L1, L2, L3, L4"]
DiffDist --> AvgDiff["average_difficulty"]
AvgDiff --> Extreme["extreme_route_count = L3 + L4"]
Extreme --> Fatigue["fatigue_score from consecutive difficult assignments"]
Fatigue --> ConsecDays["consecutive_difficult_days"]
ConsecDays --> Rest["rest_periods (days without assignments)"]
Rest --> Overtime["overtime_hours (based on total_duration)"]
Overtime --> TeamAvg["Team averages across active drivers"]
TeamAvg --> Weights["Weighted fairness components:<br/>assignments(30%), difficulty(25%), extreme(20%), fatigue(15%), rest(10%)"]
Weights --> Index["fairness_index (0.0–1.0)"]
Index --> Rec["recommendation: prioritize/normal/rest"]
Rec --> End(["End"])
```

**Diagram sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L225-L366)
- [fairness_engine.py](file://app/services/fairness_engine.py#L368-L447)
- [fairness_engine.py](file://app/services/fairness_engine.py#L449-L480)

**Section sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L225-L366)
- [fairness_engine.py](file://app/services/fairness_engine.py#L368-L447)
- [fairness_engine.py](file://app/services/fairness_engine.py#L449-L480)

### Data Collection from Assignments and Deliveries
Fairness factors are computed from Assignment records within a rolling window. The engine:
- Queries recent Assignments for a driver using a cutoff date.
- Aggregates actual or estimated metrics (distance, duration) depending on completion status.
- Builds difficulty distributions and computes derived metrics.
- Uses team averages to normalize driver metrics for fairness index calculation.

```mermaid
sequenceDiagram
participant Engine as "FairnessEngine"
participant DB as "Database"
participant Assignment as "Assignment"
participant Delivery as "Delivery"
Engine->>DB : "get_recent_assignments(driver_id, days_back)"
DB-->>Engine : "Assignment[]"
loop for each Assignment
Engine->>Assignment : "read difficulty_score, difficulty_level"
Engine->>Assignment : "actual_duration/actual_distance or estimated"
Engine->>Delivery : "read estimated_* for missing actuals"
end
Engine->>Engine : "compute totals, distributions, fatigue, rest, overtime"
```

**Diagram sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L229-L277)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L15-L22)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [delivery.py](file://app/models/delivery.py#L24-L63)

**Section sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L229-L277)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L15-L22)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [delivery.py](file://app/models/delivery.py#L24-L63)

### Relationship with Driver and Assignment Models
- FairnessMetric belongs to a Driver via driver_id and is back-populated by Driver.
- FairnessEngine reads Assignment records to compute metrics; Assignments link to Deliveries for estimated metrics when actuals are unavailable.
- CRUDFairnessMetric supports retrieval by driver and by period to avoid duplicates.

```mermaid
graph LR
Driver["Driver"] -- "1" o-- "many" --> Assignment["Assignment"]
Driver -- "1" o-- "many" --> FairnessMetric["FairnessMetric"]
Assignment -- "1" o-- "1" --> Delivery["Delivery"]
```

**Diagram sources**
- [driver.py](file://app/models/driver.py#L43-L44)
- [assignment.py](file://app/models/assignment.py#L29-L30)
- [delivery.py](file://app/models/delivery.py#L63-L64)
- [fairness_metric.py](file://app/models/fairness_metric.py#L14-L14)

**Section sources**
- [driver.py](file://app/models/driver.py#L41-L44)
- [assignment.py](file://app/models/assignment.py#L29-L30)
- [delivery.py](file://app/models/delivery.py#L63-L64)
- [fairness_metric.py](file://app/models/fairness_metric.py#L14-L14)

### Fairness Metrics Contribution to Assignment Decisions
DispatchEngine incorporates fairness into assignment costs:
- fairness_cost = 1.0 - fairness_index, adjusted by recommendation (prioritize reduces cost, rest increases cost).
- fatigue_cost = driver fatigue score.
- The engine solves an assignment problem minimizing a weighted cost that includes fairness and fatigue penalties alongside distance, difficulty, and urgency.

```mermaid
sequenceDiagram
participant Dispatch as "DispatchEngine"
participant Fairness as "FairnessEngine"
participant DB as "Database"
Dispatch->>Fairness : "evaluate_driver_fairness(driver_id)"
Fairness->>DB : "query Assignments (recent)"
DB-->>Fairness : "Assignment[]"
Fairness-->>Dispatch : "FairnessResult {fairness_index, recommendation, factors}"
Dispatch->>Dispatch : "compute fairness_cost and fatigue_cost"
Dispatch->>Dispatch : "solve assignment with weighted cost"
```

**Diagram sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L281-L324)
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L130)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L281-L324)
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L130)

### Field Types, Aggregation Functions, and Statistical Calculations
- Period fields: DateTime(timezone=True) for period_start and period_end.
- Workload totals: integers/floats for counts and distances/durations; aggregated sums over Assignments.
- Difficulty distribution: integer counters per level; derived extreme_route_count = L3 + L4.
- Derived metrics:
  - average_difficulty: mean of difficulty scores over the period.
  - fatigue_score: exponential accumulation of consecutive difficult assignments normalized to 0.0–1.0.
  - fairness_index: weighted average of multiple components.
  - rest_periods: count of days without assignments in the period.
  - overtime_hours: difference between total_duration and expected norm, converted to hours.
- Metadata: calculation_metadata stores team averages and timestamps as JSON.

**Section sources**
- [fairness_metric.py](file://app/models/fairness_metric.py#L17-L48)
- [fairness_engine.py](file://app/services/fairness_engine.py#L257-L276)
- [fairness_engine.py](file://app/services/fairness_engine.py#L368-L395)
- [fairness_engine.py](file://app/services/fairness_engine.py#L428-L447)

### Examples of Fairness Metric Updates and Historical Queries
- Update metrics for a single driver:
  - Endpoint: POST /api/v1/fairness/{driver_id}/update
  - Engine method: update_fairness_metrics(driver_id, days_back)
  - Behavior: computes factors, team averages, and persists/upserts FairnessMetric for the period
- Update metrics for all drivers:
  - Endpoint: POST /api/v1/fairness/update-metrics
  - Engine method: update_all_driver_metrics(db, days_back)
  - Behavior: iterates drivers and updates metrics
- Retrieve latest metric for a driver:
  - CRUD method: get_latest_by_driver(db, driver_id)
  - Returns most recent FairnessMetric ordered by calculated_at
- Team fairness summary:
  - Endpoint: GET /api/v1/fairness/team/summary
  - Engine method: get_team_fairness_summary(days_back)
  - Returns average fairness, min/max, distribution, and drivers needing attention

**Section sources**
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L115-L158)
- [fairness_engine.py](file://app/services/fairness_engine.py#L564-L578)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L9-L12)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L100-L112)

### Analytics Reporting Patterns
- Driver-level insights: fairness_index, workload_level, recommendation, explanation, and vs-team-average ratios.
- Team-level summary: average fairness, min/max, distribution buckets, and drivers needing attention.
- Thresholds and factor weights are exposed via GET /api/v1/fairness/thresholds/info for interpretability.

**Section sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L523-L548)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L161-L210)
- [fairness_engine.py](file://app/services/fairness_engine.py#L182-L223)

## Dependency Analysis
FairnessMetric depends on Driver and is populated by FairnessEngine using Assignment data. The API layer orchestrates calls to the engine and CRUD operations.

```mermaid
graph TB
API["Fairness API<br/>app/api/v1/endpoints/fairness.py"]
Engine["FairnessEngine<br/>app/services/fairness_engine.py"]
CRUDFM["CRUDFairnessMetric<br/>app/crud/crud_fairness_metric.py"]
FM["FairnessMetric<br/>app/models/fairness_metric.py"]
DRV["Driver<br/>app/models/driver.py"]
ASM["Assignment<br/>app/models/assignment.py"]
DCRUDA["CRUDAssignment<br/>app/crud/crud_assignment.py"]
API --> Engine
Engine --> CRUDFM
CRUDFM --> FM
Engine --> DCRUDA
DCRUDA --> ASM
DRV --> FM
DRV --> ASM
```

**Diagram sources**
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L18-L254)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L181)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L28)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [driver.py](file://app/models/driver.py#L25-L44)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)

**Section sources**
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L18-L254)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L181)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L28)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [driver.py](file://app/models/driver.py#L25-L44)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)

## Performance Considerations
- Time window sizing: days_back controls computational load; larger windows increase query volume and aggregation work.
- Team averages caching: consider caching team averages to reduce repeated scans of Assignment records.
- Batch updates: use update_all_driver_metrics to amortize overhead across drivers.
- Indexes: ensure proper indexing on Assignment.driver_id, Assignment.assigned_at, and FairnessMetric.driver_id, period_start, period_end for efficient queries.
- JSON metadata: keep calculation_metadata concise; avoid storing redundant data.

## Troubleshooting Guide
- Missing driver or assignment data:
  - Verify driver exists before evaluating fairness.
  - Ensure Assignments have sufficient recent activity; empty windows yield neutral defaults.
- Permission errors:
  - Drivers can only access their own fairness metrics; API enforces role checks.
- Inconsistent metrics:
  - Confirm update-metrics endpoint runs regularly to refresh FairnessMetric entries.
  - Check for duplicate periods; the engine detects existing periods and updates them.

**Section sources**
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L29-L44)
- [fairness_engine.py](file://app/services/fairness_engine.py#L177-L180)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L14-L26)

## Conclusion
The FairnessMetric model and FairnessEngine provide a robust framework for tracking driver workload and fatigue over time, enabling fair assignment decisions through weighted fairness indices and real-time recommendations. By integrating with Assignment and Delivery records, the system supports both operational insights and dispatch optimization, ensuring equitable treatment across the fleet.

## Appendices

### Appendix A: Fairness Fields Reference
- Period: period_start, period_end
- Workload: total_assignments, total_distance, total_duration, total_earnings
- Difficulty: l1_count, l2_count, l3_count, l4_count
- Derived: average_difficulty, extreme_route_count, fatigue_score, fairness_index
- Context: consecutive_difficult_days, rest_periods, overtime_hours
- Metadata: calculation_metadata, calculated_at, updated_at

**Section sources**
- [fairness_metric.py](file://app/models/fairness_metric.py#L16-L48)

### Appendix B: Example API Endpoints
- GET /api/v1/fairness/{driver_id}?days_back=N
- GET /api/v1/fairness/{driver_id}/recommendation
- GET /api/v1/fairness/?days_back=N&skip=&limit=
- GET /api/v1/fairness/team/summary?days_back=N
- POST /api/v1/fairness/update-metrics?days_back=N
- POST /api/v1/fairness/{driver_id}/update?days_back=N
- GET /api/v1/fairness/thresholds/info

**Section sources**
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L18-L254)