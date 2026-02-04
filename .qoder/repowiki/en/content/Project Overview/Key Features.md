# Key Features

<cite>
**Referenced Files in This Document**
- [dispatch_engine.py](file://app/services/dispatch_engine.py)
- [fairness_engine.py](file://app/services/fairness_engine.py)
- [pay_engine.py](file://app/services/pay_engine.py)
- [difficulty_engine.py](file://app/services/difficulty_engine.py)
- [ml_service.py](file://backend/app/services/ml_service.py)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py)
- [fairness.py](file://app/api/v1/endpoints/fairness.py)
- [pay.py](file://app/api/v1/endpoints/pay.py)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py)
- [assignment.py](file://app/models/assignment.py)
- [fairness_metric.py](file://app/models/fairness_metric.py)
- [audit_log.py](file://app/models/audit_log.py)
- [crud_audit_log.py](file://app/crud/crud_audit_log.py)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py)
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
This document presents the key features of the OmniFair AI platform with a focus on fairness-aware dispatch, explainability, real-time difficulty scoring, historical workload tracking, transparent pay calculation, and comprehensive audit trails. Each feature is explained in terms of its underlying algorithms, business value, and implementation approach, along with concrete examples of how they solve real-world delivery operation challenges while upholding fairness and transparency.

## Project Structure
The platform is organized around modular services and APIs:
- Services encapsulate core algorithms for dispatch, fairness, pay, and difficulty scoring.
- API endpoints expose these services to clients and orchestrate workflows.
- Models define persistent data structures for assignments, fairness metrics, and audit logs.
- CRUD modules provide persistence and retrieval utilities.

```mermaid
graph TB
subgraph "API Layer"
DAPI["Dispatch API"]
FAPI["Fairness API"]
PAPI["Pay API"]
DiffAPI["Difficulty API"]
end
subgraph "Services"
DE["DispatchEngine"]
FE["FairnessEngine"]
PE["PayEngine"]
DiffE["DifficultyEngine"]
ML["MLService (XGBoost + SHAP)"]
end
subgraph "Persistence"
AM["Assignment Model"]
FM["FairnessMetric Model"]
AL["AuditLog Model"]
CRUDF["CRUDFairnessMetric"]
CRUDA["CRUDAuditLog"]
end
DAPI --> DE
FAPI --> FE
PAPI --> PE
DiffAPI --> DiffE
DE --> DiffE
DE --> FE
PE --> DiffE
PE --> FE
DE --> AM
FE --> FM
PE --> AM
DE --> AM
PE --> AM
FE --> CRUDF
CRUDA --> AL
```

**Diagram sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L578)
- [pay_engine.py](file://app/services/pay_engine.py#L112-L486)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [ml_service.py](file://backend/app/services/ml_service.py#L27-L360)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [audit_log.py](file://app/models/audit_log.py#L22-L52)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L28)
- [crud_audit_log.py](file://app/crud/crud_audit_log.py#L8-L29)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [pay_engine.py](file://app/services/pay_engine.py#L1-L486)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)
- [ml_service.py](file://backend/app/services/ml_service.py#L1-L360)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L254)
- [pay.py](file://app/api/v1/endpoints/pay.py#L1-L374)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L1-L138)
- [assignment.py](file://app/models/assignment.py#L1-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L1-L51)
- [audit_log.py](file://app/models/audit_log.py#L1-L52)
- [crud_audit_log.py](file://app/crud/crud_audit_log.py#L1-L29)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L1-L28)

## Core Components
- Fairness-aware dispatch system: Multi-objective optimization balances efficiency and fairness, incorporating workload history, fatigue, difficulty, and urgency.
- Explainable AI with SHAP-based machine learning: XGBoost + SHAP provides transparent effort predictions and explanations.
- Real-time difficulty scoring: Deterministic scoring considers package, distance, accessibility, traffic, weather, and timing.
- Historical workload tracking: Persistent fairness metrics capture workload, difficulty distribution, fatigue, and rest patterns.
- Transparent pay calculation: Configurable pay rules with explicit breakdowns and fairness compensation.
- Comprehensive audit trail: Structured logs with bias and fairness impact tracking.

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L578)
- [pay_engine.py](file://app/services/pay_engine.py#L112-L486)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [ml_service.py](file://backend/app/services/ml_service.py#L27-L360)
- [audit_log.py](file://app/models/audit_log.py#L22-L52)

## Architecture Overview
The platform’s runtime architecture integrates services with APIs and persistence. Dispatch decisions leverage difficulty and fairness engines, while pay updates rely on pay engine and persist outcomes in assignment records. Audit logs capture actions and fairness impacts.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Dispatch API"
participant DE as "DispatchEngine"
participant DiffE as "DifficultyEngine"
participant FE as "FairnessEngine"
participant PE as "PayEngine"
participant DB as "Database"
Client->>API : POST /v1/dispatch/assign
API->>DE : optimize_assignments()
DE->>DiffE : evaluate_delivery_difficulty()
DE->>FE : evaluate_driver_fairness()
DE->>DE : cost_matrix + assignment
DE-->>API : DispatchResult
API->>PE : calculate_pay() (optional)
PE->>DB : update assignment pay
API-->>Client : DispatchResult + PayBreakdown
```

**Diagram sources**
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L138)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L354-L379)
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L130)
- [pay_engine.py](file://app/services/pay_engine.py#L121-L183)
- [assignment.py](file://app/models/assignment.py#L25-L63)

## Detailed Component Analysis

### Fairness-Aware Dispatch System
- Algorithm: Multi-objective optimization with a custom cost function combining distance, fairness penalty, fatigue penalty, difficulty, and urgency. The assignment solver uses a greedy approach over a cost matrix derived from candidate evaluations.
- Business value: Ensures equitable distribution of workloads, reduces burnout, and improves long-term team satisfaction and retention.
- Implementation approach: 
  - Candidate evaluation computes difficulty, fairness, fatigue, distance, and urgency costs.
  - Weights balance competing goals (distance 30%, fairness 25%, fatigue 20%, difficulty 15%, urgency 10%).
  - Final pay integrates traffic/weather bonuses and fairness compensation.
- Real-world example: During a surge in urgent deliveries, the system prioritizes drivers with historically low fairness scores and assigns lighter loads to those flagged for fatigue, preventing overwork while maintaining service levels.

```mermaid
flowchart TD
Start(["Optimize Assignments"]) --> GetAvail["Get Available Drivers"]
GetAvail --> GetDeliveries["Get Deliveries"]
GetDeliveries --> FeasCheck{"Feasible?<br/>Vehicle/Distance/Status"}
FeasCheck --> |No| Skip["Skip Candidate"]
FeasCheck --> |Yes| Eval["Evaluate Candidate<br/>Difficulty + Fairness + Fatigue + Urgency"]
Eval --> Cost["Compute Weighted Cost"]
Cost --> Matrix["Build Cost Matrix"]
Matrix --> Greedy["Greedy Assignment (lowest cost)"]
Greedy --> CreateAssign["Create Assignment Records"]
CreateAssign --> UpdateStatus["Update Delivery Status"]
UpdateStatus --> End(["Done"])
```

**Diagram sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L230-L324)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L423-L452)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L138)

### Explainable AI with SHAP-Based Machine Learning
- Technology: XGBoost regression augmented by SHAP for local explanations. The model predicts delivery effort deviations and provides feature contributions.
- Business value: Adds transparency to effort predictions, supports fairness monitoring, and enables bias detection.
- Implementation approach:
  - Feature engineering includes delivery and driver attributes; model persists and reloads with SHAP explainer initialization.
  - Retraining triggered by time thresholds or minimum samples; SHAP explanations summarize top contributing factors.
- Real-world example: When assigning a heavy package in stormy weather, SHAP highlights “weather” and “package weight” as primary contributors, enabling supervisors to justify decisions and detect systemic biases.

```mermaid
sequenceDiagram
participant Client as "Client"
participant ML as "MLService"
participant XGB as "XGBoost Model"
participant SHAP as "SHAP Explainer"
Client->>ML : predict_delivery_effort()
ML->>ML : prepare_features()
ML->>XGB : predict(features_scaled)
XGB-->>ML : prediction
ML->>SHAP : explain(features)
SHAP-->>ML : top contributions
ML-->>Client : (prediction, confidence, explanation)
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L45-L83)
- [ml_service.py](file://backend/app/services/ml_service.py#L267-L308)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L27-L360)

### Real-Time Difficulty Scoring
- Algorithm: Deterministic scoring aggregates package weight/size/value, distance/duration, accessibility (floors/elevators), traffic, weather, and timing into a normalized score with difficulty levels L1–L4.
- Business value: Provides consistent, objective difficulty assessments for dispatch and pay decisions.
- Implementation approach: Weighted linear combination with thresholds mapped to difficulty levels; detailed explanations enumerate contributing factors.
- Real-world example: A high-rise delivery with stairs and heavy package in heavy rain yields a higher difficulty score, prompting appropriate compensation and assignment prioritization.

```mermaid
flowchart TD
Start(["Evaluate Difficulty"]) --> Factors["Collect Factors:<br/>Package, Distance, Accessibility,<br/>Traffic, Weather, Timing"]
Factors --> Scores["Compute Factor Scores"]
Scores --> Weighted["Weighted Combination"]
Weighted --> Bound["Clip to [0,1]"]
Bound --> Level["Map to L1–L4"]
Level --> Explain["Generate Explanation"]
Explain --> End(["DifficultyResult"])
```

**Diagram sources**
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L98-L145)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L147-L280)

**Section sources**
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L19-L62)

### Historical Workload Tracking
- Algorithm: Periodic computation of fairness metrics including assignment counts, distances, durations, earnings, difficulty distributions, extreme route counts, fatigue score, and rest periods. Team comparisons enable recommendations (prioritize, normal, rest).
- Business value: Prevents overwork, identifies at-risk drivers, and ensures balanced workloads.
- Implementation approach: Persistence via FairnessMetric model; CRUD utilities support latest and period-specific retrievals; periodic updates scheduled externally.
- Real-world example: A driver with elevated fatigue and consecutive difficult days receives a “rest” recommendation, reducing risk of burnout and improving fairness.

```mermaid
flowchart TD
Start(["Update Fairness Metrics"]) --> Fetch["Fetch Recent Assignments"]
Fetch --> Compute["Compute Factors:<br/>Assignments, Distances, Durations,<br/>Earnings, Difficulty Distribution,<br/>Fatigue, Rest Periods"]
Compute --> Index["Calculate Fairness Index<br/>(Weighted Components)"]
Index --> Rec["Derive Recommendation"]
Rec --> Persist["Persist FairnessMetric"]
Persist --> End(["Done"])
```

**Diagram sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L132-L181)
- [fairness_engine.py](file://app/services/fairness_engine.py#L225-L277)
- [fairness_engine.py](file://app/services/fairness_engine.py#L319-L366)

**Section sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L578)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L18-L132)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L28)

### Transparent Pay Calculation
- Algorithm: Configurable pay rules compute base pay, distance pay, difficulty bonuses, traffic/weather/time bonuses, fairness compensation, and insurance fees; produces a detailed breakdown and explanation.
- Business value: Ensures predictable, fair compensation aligned with conditions and historical fairness.
- Implementation approach: PayEngine encapsulates all rules; endpoints expose calculation, updates, summaries, and configuration; assignment records store pay components and reasoning metadata.
- Real-world example: A night delivery in severe weather with a difficult route yields higher bonuses; drivers can review the explanation and supporting breakdown.

```mermaid
flowchart TD
Start(["Calculate Pay"]) --> Base["Base Pay + Distance Pay"]
Base --> Bonuses["Difficulty + Traffic + Weather + Time Bonuses"]
Bonuses --> Fairness["Fairness Compensation"]
Fairness --> Insurance["Insurance Fee"]
Insurance --> Total["Gross Pay - Deductions"]
Total --> Breakdown["PayBreakdown + Explanation"]
Breakdown --> Persist["Persist Assignment Pay"]
Persist --> End(["Done"])
```

**Diagram sources**
- [pay_engine.py](file://app/services/pay_engine.py#L121-L183)
- [pay_engine.py](file://app/services/pay_engine.py#L219-L326)
- [pay.py](file://app/api/v1/endpoints/pay.py#L40-L110)

**Section sources**
- [pay_engine.py](file://app/services/pay_engine.py#L112-L486)
- [pay.py](file://app/api/v1/endpoints/pay.py#L1-L374)
- [assignment.py](file://app/models/assignment.py#L25-L63)

### Comprehensive Audit Trail System
- Algorithm: Structured logging of actions (assignment created/modified/cancelled, pay calculated, fairness evaluated, bias detected, manual override, system decision) with severity, context, inputs/outputs, reasoning, bias/fairness impact, and timestamps.
- Business value: Enables compliance, accountability, bias monitoring, and operational insights.
- Implementation approach: AuditLog model with CRUD helpers; bias alerts and recent logs queries; logs include system/model versions and client metadata.
- Real-world example: A bias alert triggers investigation; auditors review inputs, outputs, and reasoning metadata to assess fairness impact and take corrective action.

```mermaid
classDiagram
class AuditLog {
+int id
+AuditAction action
+AuditSeverity severity
+int user_id
+int driver_id
+int delivery_id
+int assignment_id
+string description
+JSON inputs
+JSON outputs
+string reasoning
+float bias_score
+string fairness_impact
+string system_version
+string model_version
+string ip_address
+string user_agent
+datetime created_at
}
class CRUDAuditLog {
+get_by_action(action) List
+get_by_severity(severity) List
+get_recent_logs(hours) List
+get_bias_alerts(threshold) List
+get_by_driver(driver_id) List
}
CRUDAuditLog --> AuditLog : "manages"
```

**Diagram sources**
- [audit_log.py](file://app/models/audit_log.py#L22-L52)
- [crud_audit_log.py](file://app/crud/crud_audit_log.py#L8-L29)

**Section sources**
- [audit_log.py](file://app/models/audit_log.py#L1-L52)
- [crud_audit_log.py](file://app/crud/crud_audit_log.py#L1-L29)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [pay.py](file://app/api/v1/endpoints/pay.py#L1-L374)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L254)

## Dependency Analysis
The following diagram maps key dependencies among services and models involved in dispatch, fairness, pay, difficulty, and auditing.

```mermaid
graph LR
DE["DispatchEngine"] --> DiffE["DifficultyEngine"]
DE --> FE["FairnessEngine"]
DE --> AM["Assignment Model"]
PE["PayEngine"] --> DiffE
PE --> FE
PE --> AM
FE --> FM["FairnessMetric Model"]
FE --> CRUDF["CRUDFairnessMetric"]
DAPI["Dispatch API"] --> DE
FAPI["Fairness API"] --> FE
PAPI["Pay API"] --> PE
DiffAPI["Difficulty API"] --> DiffE
CRUDA["CRUDAuditLog"] --> AL["AuditLog Model"]
```

**Diagram sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L26-L28)
- [fairness_engine.py](file://app/services/fairness_engine.py#L19-L23)
- [pay_engine.py](file://app/services/pay_engine.py#L22-L25)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [audit_log.py](file://app/models/audit_log.py#L22-L52)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L9-L18)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L7-L13)
- [pay.py](file://app/api/v1/endpoints/pay.py#L9-L18)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L7-L14)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [pay_engine.py](file://app/services/pay_engine.py#L1-L486)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)
- [assignment.py](file://app/models/assignment.py#L1-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L1-L51)
- [audit_log.py](file://app/models/audit_log.py#L1-L52)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L254)
- [pay.py](file://app/api/v1/endpoints/pay.py#L1-L374)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L1-L138)

## Performance Considerations
- Dispatch cost matrix construction scales with drivers × deliveries; consider batching and caching feasibility checks to reduce recomputation.
- Greedy assignment is efficient but may not guarantee global optimality; Hungarian algorithm variants could improve optimality with acceptable overhead.
- Fairness computations involve recent assignment windows; periodic updates and indexed queries help maintain responsiveness.
- Pay calculations are lightweight; batch updates minimize database round-trips.
- SHAP explanations require model inference; cache explanations where feasible and retrain models during off-peak hours.

## Troubleshooting Guide
- Dispatch returns empty assignments: Verify driver availability, distance constraints, and feasibility checks; confirm context and constraints.
- Fairness index anomalies: Review recent assignments, difficulty distributions, and fatigue calculations; ensure metrics are updated regularly.
- Pay discrepancies: Confirm traffic/weather/time inputs and fairness compensation thresholds; validate assignment record updates.
- Audit trail gaps: Check log creation points and bias alert thresholds; ensure audit entries are generated for key actions.

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L129-L145)
- [fairness_engine.py](file://app/services/fairness_engine.py#L132-L181)
- [pay_engine.py](file://app/services/pay_engine.py#L185-L217)
- [audit_log.py](file://app/models/audit_log.py#L22-L52)
- [crud_audit_log.py](file://app/crud/crud_audit_log.py#L8-L29)

## Conclusion
OmniFair AI’s key features combine fairness-aware dispatch, explainable AI, real-time difficulty scoring, historical workload tracking, transparent pay calculation, and comprehensive audit trails. Together, they deliver a robust, transparent, and equitable platform for modern delivery operations, balancing competing goals while ensuring accountability and driver wellbeing.