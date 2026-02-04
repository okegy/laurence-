# Fairness Engine

<cite>
**Referenced Files in This Document**
- [fairness_engine.py](file://app/services/fairness_engine.py)
- [fairness_metric.py](file://app/models/fairness_metric.py)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py)
- [fairness.py](file://app/api/v1/endpoints/fairness.py)
- [fairness_metric.py](file://app/schemas/fairness_metric.py)
- [dispatch_engine.py](file://app/services/dispatch_engine.py)
- [driver.py](file://app/models/driver.py)
- [assignment.py](file://app/models/assignment.py)
- [audit_log.py](file://app/models/audit_log.py)
- [crud_audit_log.py](file://app/crud/crud_audit_log.py)
- [audit_service.py](file://backend/app/services/audit_service.py)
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
This document explains the fairness engine responsible for workload distribution and fatigue management. It covers the 7-day rolling average calculation for driver workload tracking, fatigue score computation, team comparison metrics, and the fairness scoring algorithm that balances assignments to prevent driver burnout. It also documents the historical workload analysis, team equity calculations, recommendation system for optimal assignments, integration with the dispatch engine, metric persistence, performance monitoring, fairness violations, remediation strategies, and compliance reporting.

## Project Structure
The fairness engine is implemented as a service module with supporting models, CRUD, and API endpoints. It integrates with the dispatch engine to influence real-time assignment decisions and persists metrics for historical analysis and compliance.

```mermaid
graph TB
subgraph "Fairness Layer"
FE["FairnessEngine<br/>app/services/fairness_engine.py"]
FM["FairnessMetric Model<br/>app/models/fairness_metric.py"]
CFE["CRUDFairnessMetric<br/>app/crud/crud_fairness_metric.py"]
SFE["Fairness Schemas<br/>app/schemas/fairness_metric.py"]
APIF["Fairness API<br/>app/api/v1/endpoints/fairness.py"]
end
subgraph "Dispatch Layer"
DE["DispatchEngine<br/>app/services/dispatch_engine.py"]
end
subgraph "Domain Models"
DRV["Driver Model<br/>app/models/driver.py"]
ASM["Assignment Model<br/>app/models/assignment.py"]
end
subgraph "Compliance & Monitoring"
AL["AuditLog Model<br/>app/models/audit_log.py"]
CAL["CRUDAuditLog<br/>app/crud/crud_audit_log.py"]
AS["AuditService (backend)<br/>backend/app/services/audit_service.py"]
end
FE --> FM
FE --> CFE
FE --> SFE
APIF --> FE
DE --> FE
FE --> DRV
FE --> ASM
DE --> DRV
DE --> ASM
FE --> AL
CAL --> AL
AS --> AL
```

**Diagram sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L131)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L27)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L18-L132)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L172)
- [driver.py](file://app/models/driver.py#L25-L44)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [audit_log.py](file://app/models/audit_log.py#L22-L52)
- [crud_audit_log.py](file://app/crud/crud_audit_log.py#L8-L29)
- [audit_service.py](file://backend/app/services/audit_service.py#L186-L203)

**Section sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L131)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L18-L132)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L172)

## Core Components
- FairnessEngine: Computes driver fairness metrics, fatigue scores, and team comparisons; generates recommendations and explanations.
- FairnessMetric: Persistent model storing 7-day rolling metrics and fairness index.
- CRUDFairnessMetric: ORM helpers to fetch latest and period-specific metrics.
- Fairness API: Endpoints to evaluate drivers, get recommendations, compute team summaries, and update metrics.
- DispatchEngine: Integrates fairness into assignment optimization via fairness and fatigue penalties.
- AuditLog and AuditService: Compliance logging for fairness decisions and bias detection.

**Section sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L26-L131)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L27)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L18-L132)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L172)
- [audit_log.py](file://app/models/audit_log.py#L22-L52)
- [audit_service.py](file://backend/app/services/audit_service.py#L186-L203)

## Architecture Overview
The fairness engine calculates driver-specific metrics over a 7-day window, compares them to team averages, and derives a fairness index. The dispatch engine consumes these metrics to penalize unfair or fatiguing assignments during optimization. Metrics are persisted for auditing and compliance.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Fairness API<br/>fairness.py"
participant Engine as "FairnessEngine<br/>fairness_engine.py"
participant DB as "DB Session"
participant Disp as "DispatchEngine<br/>dispatch_engine.py"
Client->>API : GET /fairness/{driver_id}
API->>Engine : evaluate_driver_fairness(driver_id, days_back)
Engine->>DB : load recent assignments
Engine->>Engine : compute factors, fatigue, vs team average
Engine-->>API : FairnessResult
API-->>Client : FairnessResult
Client->>Disp : Optimize assignments
Disp->>Engine : evaluate_driver_fairness(driver_id)
Engine-->>Disp : fairness index, recommendation
Disp->>Disp : cost = distance + fairness_penalty + fatigue_penalty + ...
Disp-->>Client : Optimized assignments
```

**Diagram sources**
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L18-L44)
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L131)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L258-L324)

## Detailed Component Analysis

### Fairness Factors and Metrics
- Rolling window: 7 days of assignments.
- Workload metrics: total assignments, distance, duration, earnings.
- Difficulty distribution: counts for L1–L4 deliveries; average difficulty.
- Fatigue score: exponential accumulation of consecutive difficult assignments.
- Team comparison: ratios vs team averages for assignments, difficulty, extreme routes, earnings.
- Derived metrics: consecutive difficult days, rest periods, overtime hours.

```mermaid
flowchart TD
Start(["Start"]) --> Load["Load recent assignments (days_back)"]
Load --> Basic["Compute totals:<br/>assignments, distance, duration, earnings"]
Basic --> Diff["Count L1–L4 deliveries<br/>Compute average difficulty"]
Diff --> Extremes["Compute extreme route count (L3+L4)"]
Extremes --> Fatigue["_calculate_fatigue_score()"]
Fatigue --> Consec["Consecutive difficult days"]
Consec --> Rest["Rest periods (days without assignments)"]
Rest --> Overtime["Overtime hours (total_duration vs expected)"]
Overtime --> End(["FairnessFactors ready"])
```

**Diagram sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L225-L277)

**Section sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L225-L277)

### Fatigue Score Computation
- Identifies consecutive difficult days (L3/L4).
- Accumulates fatigue exponentially with increasing streak length.
- Normalizes to 0.0–1.0 range.

```mermaid
flowchart TD
A["Sort assignments by date"] --> B{"Is difficulty L3/L4?"}
B -- Yes --> C["Increment streak<br/>Accumulate fatigue<br/>fatigue += 0.1 * 1.2^streak"]
B -- No --> D["Reset streak"]
C --> E{"More assignments?"}
D --> E
E -- Yes --> B
E -- No --> F["Normalize fatigue / 10.0"]
F --> G["Return fatigue_score"]
```

**Diagram sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L368-L395)

**Section sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L368-L395)

### Team Comparison and Fairness Index
- Team averages computed across active drivers for assignments, distance, duration, earnings, difficulty, and extreme routes.
- Fairness index is a weighted combination of:
  - Assignment count fairness (30%)
  - Difficulty fairness (25%)
  - Extreme route fairness (20%)
  - Fatigue penalty (15%)
  - Rest period bonus (10%)

```mermaid
flowchart TD
TStart(["Team averages"]) --> Ratios["Compute ratios vs team averages"]
Ratios --> Components["Compute component scores:<br/>assignments, difficulty, extremes,<br/>fatigue, rest"]
Components --> Weighted["Apply weights and sum"]
Weighted --> Index["Round to 3 decimals"]
Index --> TEnd(["Fairness Index"])
```

**Diagram sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L279-L366)

**Section sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L279-L366)

### Recommendation System
- Recommendations:
  - prioritize: driver underworked or low fairness.
  - normal: balanced workload.
  - rest: high fatigue or overworked.
- Workload levels compared to team average thresholds.

```mermaid
flowchart TD
RStart(["Inputs: fairness_index, workload_level, fatigue_score"]) --> FatigueCheck{"fatigue_score > 0.7<br/>or overworked?"}
FatigueCheck -- Yes --> RRest["Recommend: rest"]
FatigueCheck -- No --> UnderworkCheck{"fairness_index < 0.5<br/>or underworked?"}
UnderworkCheck -- Yes --> RPrioritize["Recommend: prioritize"]
UnderworkCheck -- No --> RNormal["Recommend: normal"]
```

**Diagram sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L468-L480)

**Section sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L468-L480)

### Historical Workload Analysis and Team Equity
- Periodic metric updates persist 7-day windows with metadata including team averages.
- Team summary aggregates fairness indices and flags drivers needing attention.

```mermaid
sequenceDiagram
participant Cron as "Scheduler"
participant API as "Fairness API<br/>fairness.py"
participant Engine as "FairnessEngine"
participant DB as "DB"
Cron->>API : POST /fairness/update-metrics
API->>Engine : update_all_driver_metrics(days_back=7)
loop For each driver
Engine->>DB : load recent assignments
Engine->>Engine : compute factors and fairness_index
Engine->>DB : upsert FairnessMetric (period_start/end)
end
API-->>Cron : summary stats
```

**Diagram sources**
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L115-L132)
- [fairness_engine.py](file://app/services/fairness_engine.py#L564-L578)

**Section sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L132-L181)
- [fairness_engine.py](file://app/services/fairness_engine.py#L182-L223)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L115-L132)

### Integration with Dispatch Engine
- During assignment evaluation, the dispatch engine:
  - Evaluates driver fairness.
  - Applies fairness penalty (1 − fairness_index).
  - Applies fatigue penalty (fatigue_score).
  - Adjusts recommendation multipliers (prioritize → lower cost; rest → higher cost).
  - Generates explanations and pays fairness compensation when appropriate.

```mermaid
sequenceDiagram
participant DE as "DispatchEngine"
participant FE as "FairnessEngine"
participant DB as "DB"
DE->>FE : evaluate_driver_fairness(driver_id)
FE->>DB : load recent assignments
FE-->>DE : fairness_result (index, recommendation, factors)
DE->>DE : fairness_cost = 1 - fairness_index (+/- recommendation multiplier)
DE->>DE : fatigue_cost = fatigue_score
DE->>DE : total_cost = Σ(weights × components)
DE-->>DE : assign lowest-cost feasible pairs
```

**Diagram sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L258-L324)
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L131)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L172)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L258-L324)

### Metric Persistence and Schema
- FairnessMetric stores:
  - Period boundaries (period_start, period_end)
  - Workload totals and difficulty counts
  - Derived metrics (average_difficulty, extreme_route_count, fatigue_score, fairness_index)
  - Additional metrics (consecutive_difficult_days, rest_periods, overtime_hours)
  - calculation_metadata (team averages, calculation date)
- CRUD helpers support latest and period-specific queries.

```mermaid
erDiagram
DRIVER ||--o{ FAIRNESS_METRIC : "has many"
FAIRNESS_METRIC {
int id PK
int driver_id FK
timestamptz period_start
timestamptz period_end
int total_assignments
float total_distance
int total_duration
float total_earnings
int l1_count
int l2_count
int l3_count
int l4_count
float average_difficulty
int extreme_route_count
float fatigue_score
float fairness_index
int consecutive_difficult_days
int rest_periods
float overtime_hours
json calculation_metadata
timestamptz calculated_at
timestamptz updated_at
}
```

**Diagram sources**
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L27)
- [fairness_metric.py](file://app/schemas/fairness_metric.py#L5-L43)

**Section sources**
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L27)
- [fairness_metric.py](file://app/schemas/fairness_metric.py#L5-L43)

### Compliance Reporting and Fairness Violations
- AuditLog captures fairness-related actions and outcomes with bias_score and fairness_impact.
- Bias alerts can be queried by severity or threshold.
- Manual overrides and fairness adjustments are logged with detailed explanations and fairness metrics.

```mermaid
sequenceDiagram
participant DE as "DispatchEngine"
participant AS as "AuditService"
participant DB as "DB"
DE->>AS : log_fairness_adjustment(amount, reason)
AS->>DB : insert AuditLog (action=BIAS_DETECTED/MANUAL_OVERRIDE,<br/>fairness_metrics, explanation)
DE-->>DE : continue dispatch
participant API as "Fairness API"
API->>AS : get_audit_trail(action=FAIRNESS_EVALUATED)
AS-->>API : list of logs
```

**Diagram sources**
- [audit_log.py](file://app/models/audit_log.py#L22-L52)
- [crud_audit_log.py](file://app/crud/crud_audit_log.py#L8-L29)
- [audit_service.py](file://backend/app/services/audit_service.py#L186-L203)

**Section sources**
- [audit_log.py](file://app/models/audit_log.py#L22-L52)
- [crud_audit_log.py](file://app/crud/crud_audit_log.py#L8-L29)
- [audit_service.py](file://backend/app/services/audit_service.py#L186-L203)

## Dependency Analysis
- FairnessEngine depends on:
  - Assignment and Driver models for recent data.
  - FairnessMetric model/schema for persistence.
  - CRUD helpers for retrieval/upsert.
- DispatchEngine depends on FairnessEngine for driver fairness and recommendation.
- AuditLog supports compliance and bias monitoring.

```mermaid
graph LR
FE["FairnessEngine"] --> FM["FairnessMetric"]
FE --> DRV["Driver"]
FE --> ASM["Assignment"]
FE --> CFE["CRUDFairnessMetric"]
DE["DispatchEngine"] --> FE
DE --> DRV
DE --> ASM
FE --> AL["AuditLog"]
CAL["CRUDAuditLog"] --> AL
AS["AuditService"] --> AL
```

**Diagram sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L90-L92)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L27-L28)
- [audit_log.py](file://app/models/audit_log.py#L22-L52)

**Section sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L90-L92)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L27-L28)
- [audit_log.py](file://app/models/audit_log.py#L22-L52)

## Performance Considerations
- Rolling window aggregation: O(n) per driver over recent assignments.
- Team averages: O(m·n) across drivers and their assignments.
- Dispatch cost matrix: O(d·r) evaluations; greedy assignment reduces complexity.
- Persistence: Upsert per driver per period; batch updates recommended for periodic jobs.
- Caching: Consider caching recent fairness results per driver to reduce DB load.

## Troubleshooting Guide
- No active drivers found: Team summary returns a message indicating no drivers; verify driver availability and statuses.
- Missing assignments in window: If a driver has no recent assignments, factors default to zero; ensure assignment records are accurate.
- High fatigue score unexpectedly: Review consecutive difficult assignments and ensure difficulty levels are correctly recorded.
- Unfair recommendations: Validate fairness thresholds and recommendation logic; confirm team averages are populated.
- Dispatch not prioritizing low-fairness drivers: Confirm fairness cost multiplier and recommendation handling in the dispatch engine.
- Compliance alerts: Use bias alert queries and review fairness impact fields in audit logs.

**Section sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L195-L196)
- [fairness_engine.py](file://app/services/fairness_engine.py#L468-L480)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L372-L383)
- [crud_audit_log.py](file://app/crud/crud_audit_log.py#L21-L24)

## Conclusion
The fairness engine provides a robust, explainable framework for workload distribution and fatigue management. By combining 7-day rolling metrics, team comparisons, and a weighted fairness index, it enables balanced assignment decisions. Its integration with the dispatch engine ensures real-time fairness considerations, while persistence and audit logging support historical analysis, compliance, and bias detection.

## Appendices

### Implementation Examples (by file path)
- Fatigue threshold detection:
  - [fairness_engine.py](file://app/services/fairness_engine.py#L468-L480)
- Workload rebalancing logic:
  - [fairness_engine.py](file://app/services/fairness_engine.py#L449-L467)
- Fairness score normalization:
  - [fairness_engine.py](file://app/services/fairness_engine.py#L319-L366)
- Integration with dispatch engine:
  - [dispatch_engine.py](file://app/services/dispatch_engine.py#L282-L324)
- Metric persistence:
  - [fairness_engine.py](file://app/services/fairness_engine.py#L132-L181)
  - [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- Performance monitoring and team summary:
  - [fairness_engine.py](file://app/services/fairness_engine.py#L182-L223)
  - [fairness.py](file://app/api/v1/endpoints/fairness.py#L100-L112)