# System Overview

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [SYSTEM_OVERVIEW.md](file://SYSTEM_OVERVIEW.md)
- [app/main.py](file://app/main.py)
- [backend/app/main.py](file://backend/app/main.py)
- [app/core/config.py](file://app/core/config.py)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py)
- [app/services/pay_engine.py](file://app/services/pay_engine.py)
- [backend/app/services/external_apis.py](file://backend/app/services/external_apis.py)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py)
- [app/api/v1/endpoints/fairness.py](file://app/api/v1/endpoints/fairness.py)
- [app/api/v1/endpoints/difficulty.py](file://app/api/v1/endpoints/difficulty.py)
- [app/api/v1/endpoints/pay.py](file://app/api/v1/endpoints/pay.py)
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
OmniFair AI is a fairness-aware delivery dispatch and pay optimization platform designed to balance operational efficiency with driver equity through transparent, explainable AI decision-making. It serves logistics and delivery companies seeking ethical automation solutions by assigning routes and calculating pay in ways that are fair, auditable, and comprehensible to all stakeholders.

The platform’s core value proposition centers on:
- Fairness-first optimization that considers historical workload and driver equity
- Transparent pay calculation with human-readable explanations
- ML-enhanced decision-making powered by XGBoost and SHAP for explainability
- Real-time integration with external APIs for traffic and weather to inform dynamic difficulty scoring
- Comprehensive audit logging and compliance-ready decision trails

Target users include dispatchers who need fair and efficient assignment tools, drivers who want transparent pay and workload distribution, and analytics users who require fairness metrics, pay summaries, and ML performance insights.

**Section sources**
- [README.md](file://README.md#L1-L305)
- [SYSTEM_OVERVIEW.md](file://SYSTEM_OVERVIEW.md#L1-L244)

## Project Structure
The system is organized into a modular FastAPI backend with clear separation of concerns:
- Core application entry points and configuration
- Services for dispatch, fairness, difficulty scoring, pay calculation, ML, and external API integrations
- API endpoints grouped by feature domains (dispatch, fairness, difficulty, pay)
- Database models and CRUD layers (referenced via services)

```mermaid
graph TB
subgraph "Backend"
A["FastAPI App<br/>app/main.py"]
B["API Routers<br/>dispatch.py, fairness.py, difficulty.py, pay.py"]
C["Services<br/>dispatch_engine.py, fairness_engine.py,<br/>difficulty_engine.py, pay_engine.py,<br/>external_apis.py, ml_service.py"]
D["Config<br/>app/core/config.py"]
end
subgraph "External Integrations"
E["HERE Maps API"]
F["OpenWeather API"]
end
A --> B
B --> C
C --> D
C --> E
C --> F
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L36)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [app/api/v1/endpoints/fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L254)
- [app/api/v1/endpoints/difficulty.py](file://app/api/v1/endpoints/difficulty.py#L1-L138)
- [app/api/v1/endpoints/pay.py](file://app/api/v1/endpoints/pay.py#L1-L374)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L1-L486)
- [backend/app/services/external_apis.py](file://backend/app/services/external_apis.py#L1-L234)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L1-L360)
- [app/core/config.py](file://app/core/config.py#L1-L55)

**Section sources**
- [app/main.py](file://app/main.py#L1-L36)
- [backend/app/main.py](file://backend/app/main.py#L1-L85)
- [app/core/config.py](file://app/core/config.py#L1-L55)
- [backend/app/core/config.py](file://backend/app/core/config.py#L1-L63)

## Core Components
This section outlines the primary engines and services that power OmniFair AI:

- Dispatch Engine: Multi-objective optimization that balances efficiency (distance/proximity) with fairness (workload distribution), incorporating difficulty, fatigue, and urgency.
- Fairness Engine: Tracks driver workload history and computes fairness metrics, fatigue, and recommendations to prevent overwork and ensure equitable treatment.
- Difficulty Scoring Engine: Computes objective delivery difficulty using package characteristics, distance, traffic, weather, accessibility, and timing.
- Pay Engine: Calculates fair compensation with configurable base pay, distance pay, difficulty multipliers, traffic/weather bonuses, time-based bonuses, fairness compensation, and optional insurance fees.
- External API Services: Integrates with HERE Maps for traffic and OpenWeather for weather to dynamically adjust difficulty and pay calculations.
- ML Service: XGBoost regressor with SHAP explanations for effort prediction and interpretability, enhancing but not overriding fairness constraints.

These components work together to provide transparent, auditable, and ethical dispatch and pay decisions.

**Section sources**
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L1-L486)
- [backend/app/services/external_apis.py](file://backend/app/services/external_apis.py#L1-L234)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L1-L360)

## Architecture Overview
The system follows a layered architecture with clear separation between API, services, and data access. It integrates external APIs for real-time traffic and weather, and leverages ML for explainable predictions.

```mermaid
graph TB
subgraph "API Layer"
R1["/dispatch/*"]
R2["/fairness/*"]
R3["/difficulty/*"]
R4["/pay/*"]
end
subgraph "Service Layer"
S1["DispatchEngine"]
S2["FairnessEngine"]
S3["DifficultyEngine"]
S4["PayEngine"]
S5["ExternalAPIService"]
S6["MLService"]
end
subgraph "Data & Config"
D1["Models & CRUD"]
C1["Settings"]
end
R1 --> S1
R2 --> S2
R3 --> S3
R4 --> S4
S1 --> S3
S1 --> S2
S1 --> S4
S2 --> D1
S3 --> D1
S4 --> D1
S1 --> S5
S3 --> S5
S6 --> D1
S6 --> C1
```

**Diagram sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [app/api/v1/endpoints/fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L254)
- [app/api/v1/endpoints/difficulty.py](file://app/api/v1/endpoints/difficulty.py#L1-L138)
- [app/api/v1/endpoints/pay.py](file://app/api/v1/endpoints/pay.py#L1-L374)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L1-L486)
- [backend/app/services/external_apis.py](file://backend/app/services/external_apis.py#L1-L234)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L1-L360)

## Detailed Component Analysis

### Dispatch Engine
The dispatch engine performs multi-objective optimization to assign deliveries fairly and efficiently. It constructs a cost matrix considering:
- Distance cost (proximity to pickup)
- Fairness cost (derived from driver fairness index and recommendations)
- Fatigue cost (based on consecutive difficult assignments)
- Difficulty cost (objective difficulty score)
- Urgency cost (priority and time window)

It then solves an assignment problem using a greedy approach and generates human-readable explanations for each assignment, including cost breakdowns and contextual factors.

```mermaid
flowchart TD
Start(["Dispatch Request"]) --> LoadData["Load Available Drivers & Deliveries"]
LoadData --> Context["Apply Dispatch Context<br/>Traffic, Weather, Overrides"]
Context --> Feasibility["Check Feasibility Constraints"]
Feasibility --> CostMatrix["Compute Cost Matrix & Candidates"]
CostMatrix --> Solve["Greedy Assignment (Minimize Cost)"]
Solve --> CreateAssignments{"Create Assignments?"}
CreateAssignments --> |Yes| Persist["Persist Assignments & Update Status"]
CreateAssignments --> |No| ReturnResult["Return Optimization Result"]
Persist --> ReturnResult
ReturnResult --> End(["Done"])
```

**Diagram sources**
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L230-L256)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L423-L452)

**Section sources**
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)

### Fairness Engine
The fairness engine evaluates driver workload over a configurable window and computes:
- Average difficulty over time
- Extreme route count (L3/L4)
- Fatigue score from consecutive difficult assignments
- Workload level relative to team averages
- Recommendation (prioritize, normal, rest)
- Fairness index as a weighted composite score

It also supports periodic updates of fairness metrics and team-wide summaries for management oversight.

```mermaid
flowchart TD
Start(["Fairness Evaluation"]) --> Factors["Compute Driver Factors<br/>Assignments, Distances, Durations, Earnings"]
Factors --> TeamAvg["Compute Team Averages"]
TeamAvg --> Index["Calculate Fairness Index<br/>Weighted Components"]
Index --> Workload["Determine Workload Level vs Team Avg"]
Workload --> Rec["Generate Recommendation<br/>Prioritize/Normal/Rest"]
Rec --> Explain["Create Human-Readable Explanation"]
Explain --> End(["Fairness Result"])
```

**Diagram sources**
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L93-L130)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L225-L277)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L319-L366)

**Section sources**
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [app/api/v1/endpoints/fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L254)

### Difficulty Scoring Engine
The difficulty engine computes an objective difficulty score combining:
- Package weight, size, and value
- Distance and estimated duration
- Building accessibility (floors, elevators)
- Traffic and weather conditions
- Time-of-day factors (rush hour, night, weekend)

It produces a difficulty level (L1–L4) and a human-readable explanation detailing contributing factors.

```mermaid
flowchart TD
Start(["Difficulty Factors"]) --> Package["Package Score<br/>Weight/Size/Value"]
Start --> Distance["Distance & Duration Score"]
Start --> Accessibility["Accessibility Score<br/>Floors/Elevators"]
Start --> Traffic["Traffic Score"]
Start --> Weather["Weather Score"]
Start --> Timing["Timing Score<br/>Rush/Night/Weekend"]
Package --> Weighted["Weighted Combination"]
Distance --> Weighted
Accessibility --> Weighted
Traffic --> Weighted
Weather --> Weighted
Timing --> Weighted
Weighted --> Level["Map to Difficulty Level<br/>L1–L4"]
Level --> Explain["Generate Explanation"]
Explain --> End(["Difficulty Result"])
```

**Diagram sources**
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L98-L145)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L147-L280)

**Section sources**
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)
- [app/api/v1/endpoints/difficulty.py](file://app/api/v1/endpoints/difficulty.py#L1-L138)

### Pay Engine
The pay engine calculates fair compensation using:
- Base pay and distance pay
- Difficulty multipliers (L1–L4)
- Traffic and weather bonuses
- Time-based bonuses (rush hour, night, weekend, holiday)
- Fairness compensation for drivers with low fairness indices
- Optional insurance fees based on package value

It returns a detailed pay breakdown and a human-readable explanation of all components.

```mermaid
flowchart TD
Start(["Assignment & Conditions"]) --> Base["Base Pay & Distance Pay"]
Base --> Bonuses["Difficulty, Traffic, Weather, Time Bonuses"]
Base --> Comp["Fairness Compensation"]
Base --> Ins["Optional Insurance Fee"]
Bonuses --> Gross["Gross Pay"]
Comp --> Gross
Ins --> Deductions["Deductions"]
Gross --> Final["Final Pay"]
Final --> Explain["Generate Pay Explanation"]
Explain --> End(["Pay Breakdown"])
```

**Diagram sources**
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L121-L183)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L227-L280)

**Section sources**
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L1-L486)
- [app/api/v1/endpoints/pay.py](file://app/api/v1/endpoints/pay.py#L1-L374)

### External API Integration
The system integrates with external services for real-time data:
- HERE Maps API: Retrieves traffic factors to adjust difficulty and pay calculations.
- OpenWeather API: Gathers weather conditions to compute weather penalties.

These services are invoked asynchronously and return capped factors to maintain stability.

```mermaid
sequenceDiagram
participant API as "Dispatch/Pay API"
participant Ext as "ExternalAPIService"
participant HERE as "HERE Maps API"
participant OW as "OpenWeather API"
API->>Ext : Request traffic and weather factors
par Concurrent Calls
Ext->>HERE : Get traffic factor
Ext->>OW : Get weather factor
end
HERE-->>Ext : Traffic factor
OW-->>Ext : Weather factor
Ext-->>API : Combined factors
```

**Diagram sources**
- [backend/app/services/external_apis.py](file://backend/app/services/external_apis.py#L22-L134)

**Section sources**
- [backend/app/services/external_apis.py](file://backend/app/services/external_apis.py#L1-L234)

### Machine Learning Service (Explainable AI)
The ML service trains an XGBoost regressor to predict delivery effort deviations and uses SHAP to explain predictions. It periodically evaluates whether retraining is needed and saves/load the model state.

```mermaid
flowchart TD
Start(["Training Trigger"]) --> Data["Prepare Training Data<br/>Completed Deliveries"]
Data --> Split["Split & Scale Features"]
Split --> Train["Train XGBoost Model"]
Train --> SHAP["Initialize SHAP Explainer"]
SHAP --> Save["Save Model & Metadata"]
Save --> End(["Ready for Predictions"])
```

**Diagram sources**
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L103-L166)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L267-L308)

**Section sources**
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L1-L360)

## Dependency Analysis
The following diagram highlights key dependencies among core components:

```mermaid
graph LR
Dispatch["DispatchEngine"] --> Diff["DifficultyEngine"]
Dispatch --> Fair["FairnessEngine"]
Dispatch --> Pay["PayEngine"]
Fair --> Models["Driver/Delivery Models"]
Diff --> Models
Pay --> Models
Dispatch --> Ext["ExternalAPIService"]
Diff --> Ext
ML["MLService"] --> Models
API_D["/dispatch/*"] --> Dispatch
API_F["/fairness/*"] --> Fair
API_Diff["/difficulty/*"] --> Diff
API_P["/pay/*"] --> Pay
```

**Diagram sources**
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L26-L28)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L19-L23)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L21-L23)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L22-L25)
- [backend/app/services/external_apis.py](file://backend/app/services/external_apis.py#L15-L21)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L27-L43)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L17)
- [app/api/v1/endpoints/fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L13)
- [app/api/v1/endpoints/difficulty.py](file://app/api/v1/endpoints/difficulty.py#L1-L14)
- [app/api/v1/endpoints/pay.py](file://app/api/v1/endpoints/pay.py#L1-L17)

**Section sources**
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L1-L486)
- [backend/app/services/external_apis.py](file://backend/app/services/external_apis.py#L1-L234)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L1-L360)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [app/api/v1/endpoints/fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L254)
- [app/api/v1/endpoints/difficulty.py](file://app/api/v1/endpoints/difficulty.py#L1-L138)
- [app/api/v1/endpoints/pay.py](file://app/api/v1/endpoints/pay.py#L1-L374)

## Performance Considerations
- Asynchronous external API calls reduce latency and improve throughput.
- ML model training is triggered based on time thresholds and data volume to balance freshness and cost.
- Greedy assignment minimizes computational overhead while maintaining near-optimal results.
- Caching and connection pooling are supported by the underlying FastAPI and SQLAlchemy setup.
- Background tasks and Celery workers enable scalable asynchronous processing.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- External API failures: The system gracefully falls back to default factors when API keys are missing or responses are invalid.
- Missing or invalid data: API endpoints validate inputs and return explicit errors for missing resources or invalid states.
- Model readiness: The ML service checks for sufficient training data and model availability before predictions.
- Fairness computation errors: The fairness engine continues processing other drivers if individual evaluations fail.

Operational checks:
- Health endpoints confirm database connectivity and service status.
- Logging captures warnings and errors for diagnostics.

**Section sources**
- [backend/app/main.py](file://backend/app/main.py#L64-L81)
- [backend/app/services/external_apis.py](file://backend/app/services/external_apis.py#L33-L71)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L84-L101)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L50-L61)
- [app/api/v1/endpoints/fairness.py](file://app/api/v1/endpoints/fairness.py#L94-L96)

## Conclusion
OmniFair AI delivers a production-ready, fairness-aware platform for delivery dispatch and pay optimization. By integrating real-time traffic and weather data, applying explainable ML, and enforcing fairness constraints, it enables ethical automation that is transparent, auditable, and aligned with stakeholder expectations. Its modular architecture supports scalability, maintainability, and future enhancements.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Practical Use Cases
- Dispatcher use cases:
  - Batch dispatch pending deliveries with priority filters and context overrides
  - Preview assignments for a single delivery under various traffic/weather conditions
  - Simulate scenarios to compare outcomes before committing assignments
  - Monitor team fairness and driver recommendations for balanced workload
- Driver use cases:
  - View personal fairness metrics and recommendations
  - Understand pay breakdowns and the reasoning behind assignments
  - Track earnings by difficulty level and daily performance
- Analytics use cases:
  - Retrieve fairness reports and team summaries
  - Export pay summaries and driver earnings over time
  - Inspect ML model performance and feature importance

**Section sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [app/api/v1/endpoints/fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L254)
- [app/api/v1/endpoints/pay.py](file://app/api/v1/endpoints/pay.py#L1-L374)