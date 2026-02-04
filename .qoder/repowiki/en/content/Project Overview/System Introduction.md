# System Introduction

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [SYSTEM_OVERVIEW.md](file://SYSTEM_OVERVIEW.md)
- [app/main.py](file://app/main.py)
- [backend/app/main.py](file://backend/app/main.py)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py)
- [app/services/pay_engine.py](file://app/services/pay_engine.py)
- [app/models/driver.py](file://app/models/driver.py)
- [app/models/assignment.py](file://app/models/assignment.py)
- [app/schemas/assignment.py](file://app/schemas/assignment.py)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py)
- [app/api/v1/endpoints/fairness.py](file://app/api/v1/endpoints/fairness.py)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py)
- [backend/app/services/fairness_engine.py](file://backend/app/services/fairness_engine.py)
- [frontend/src/app/page.tsx](file://frontend/src/app/page.tsx)
- [frontend/src/components/dashboard/dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx)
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
OmniFair AI is an explainable, fairness-aware delivery dispatch platform designed to balance operational efficiency with ethical treatment of drivers. Its core principle is that “efficiency without fairness is not intelligence.” The system achieves this by combining multi-objective optimization, fairness-aware algorithms, and explainable machine learning to deliver transparent, testable, and deployable solutions for modern logistics.

Target audience:
- Delivery companies seeking ethical AI solutions that maintain fairness, transparency, and operational excellence
- Operations teams requiring real-time dispatch decisions with auditability and bias detection
- Drivers benefiting from predictable, equitable workloads and clear pay explanations

Problem addressed:
Traditional dispatch systems often optimize purely for efficiency, leading to uneven workloads, driver dissatisfaction, and hidden biases. OmniFair AI introduces fairness-first algorithms, historical workload tracking, and human-readable explanations to ensure decisions are ethical, explainable, and auditable.

Unique value proposition:
- Fairness-first optimization that balances proximity and workload distribution
- Transparent pay calculation with difficulty and environmental bonuses
- Explainable AI via SHAP-based feature importance and human-readable reasoning
- Production-grade infrastructure with Docker deployment, background jobs, and comprehensive logging

Examples of driver satisfaction improvements:
- Drivers receive lighter or easier assignments when fairness scores drop below thresholds
- Clear explanations for why they were selected or prioritized
- Predictable pay that reflects difficulty, traffic, weather, and fairness compensation
- Historical fairness tracking enabling proactive workload rebalancing

**Section sources**
- [README.md](file://README.md#L1-L305)
- [SYSTEM_OVERVIEW.md](file://SYSTEM_OVERVIEW.md#L1-L244)

## Project Structure
The system follows a layered architecture with a FastAPI backend, PostgreSQL persistence, Redis caching, and a Next.js frontend. It integrates external APIs for traffic and weather, and includes a machine learning service for effort prediction and explainability.

```mermaid
graph TB
subgraph "Frontend"
FE_Next["Next.js App"]
FE_Login["Login Page"]
FE_Dashboard["Dashboard Metrics"]
end
subgraph "Backend"
BE_API["FastAPI App"]
BE_Dispatch["Dispatch Engine"]
BE_Fairness["Fairness Engine"]
BE_Difficulty["Difficulty Engine"]
BE_Pay["Pay Engine"]
BE_ML["ML Service (XGBoost + SHAP)"]
end
subgraph "Infrastructure"
DB[(PostgreSQL)]
Cache[(Redis)]
ExtTraffic["HERE Maps API"]
ExtWeather["OpenWeather API"]
end
FE_Next --> BE_API
FE_Login --> BE_API
FE_Dashboard --> BE_API
BE_API --> BE_Dispatch
BE_API --> BE_Fairness
BE_API --> BE_Difficulty
BE_API --> BE_Pay
BE_API --> BE_ML
BE_Dispatch --> DB
BE_Fairness --> DB
BE_Difficulty --> DB
BE_Pay --> DB
BE_ML --> DB
BE_Dispatch --> Cache
BE_Fairness --> Cache
BE_Dispatch --> ExtTraffic
BE_Dispatch --> ExtWeather
BE_ML --> ExtTraffic
BE_ML --> ExtWeather
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L36)
- [backend/app/main.py](file://backend/app/main.py#L1-L85)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L1-L486)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L1-L360)

**Section sources**
- [README.md](file://README.md#L10-L77)
- [SYSTEM_OVERVIEW.md](file://SYSTEM_OVERVIEW.md#L7-L39)

## Core Components
- Dispatch Engine: Multi-objective optimization that balances efficiency (distance/time) and fairness (historical workload), with constraints for vehicle compatibility, availability, and working hours. It generates human-readable reasoning and pay estimates for each assignment.
- Fairness Engine: Tracks driver workload history over a rolling window, computes fairness indices, fatigue penalties, and recommendations (prioritize/rest/normal). Provides team-wide summaries and drivers needing attention.
- Difficulty Engine: Computes objective delivery difficulty from package characteristics, distance, traffic, weather, accessibility, and timing. Produces difficulty levels (L1–L4) and explanations.
- Pay Engine: Calculates transparent pay with base pay, distance, difficulty, traffic/weather bonuses, time-based bonuses, fairness compensation, and optional insurance fees. Includes a detailed breakdown and explanation.
- ML Service: XGBoost regressor with SHAP explanations for effort prediction, with automatic retraining cadence and feature importance insights.
- API Endpoints: Provide assignment optimization, fairness metrics, difficulty scoring previews, and batch dispatch capabilities with context and constraints.

**Section sources**
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L67-L578)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L112-L486)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L27-L360)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [app/api/v1/endpoints/fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L254)

## Architecture Overview
The platform integrates a robust backend with FastAPI, SQLAlchemy ORM, and Celery for background tasks, alongside a Next.js frontend for dashboards and driver-facing views. Real-time external data (traffic and weather) informs dispatch decisions, while ML models enhance predictions with explainability.

```mermaid
graph TB
Client["Web Client (Next.js)"] --> API["FastAPI Backend"]
API --> Dispatch["Dispatch Engine"]
API --> Fairness["Fairness Engine"]
API --> Difficulty["Difficulty Engine"]
API --> Pay["Pay Engine"]
API --> ML["ML Service"]
Dispatch --> DB["PostgreSQL"]
Fairness --> DB
Difficulty --> DB
Pay --> DB
ML --> DB
Dispatch --> Redis["Redis"]
Fairness --> Redis
Dispatch --> Traffic["HERE Maps API"]
Dispatch --> Weather["OpenWeather API"]
ML --> Traffic
ML --> Weather
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L36)
- [backend/app/main.py](file://backend/app/main.py#L20-L85)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L93-L130)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L98-L145)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L121-L183)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L45-L83)

## Detailed Component Analysis

### Dispatch Engine Analysis
The dispatch engine performs multi-objective optimization to assign deliveries fairly and efficiently. It constructs a cost matrix incorporating distance, fairness penalties, fatigue, difficulty, and urgency, then greedily selects assignments that minimize total cost while respecting constraints.

```mermaid
flowchart TD
Start(["Start Optimization"]) --> LoadData["Load Available Drivers<br/>and Pending Deliveries"]
LoadData --> Context["Apply Dispatch Context<br/>(Traffic, Weather, Overrides)"]
Context --> Feasibility["Check Feasibility<br/>(Availability, Vehicle Compatibility)"]
Feasibility --> |Valid| ComputeCosts["Compute Cost Matrix<br/>(Distance + Fairness + Fatigue + Difficulty + Urgency)"]
Feasibility --> |Invalid| Skip["Skip Infeasible Pair"]
ComputeCosts --> Greedy["Greedy Assignment<br/>(Sort by Cost)"]
Greedy --> CreateAssignments["Create Assignment Records<br/>(Pay, Explanation, Metadata)"]
CreateAssignments --> Summary["Generate Optimization Summary<br/>(Rates, Costs, Distribution)"]
Summary --> End(["End"])
```

**Diagram sources**
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L230-L452)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L463-L524)

Key implementation highlights:
- Cost function weights for distance (30%), fairness (25%), fatigue (20%), difficulty (15%), and urgency (10%)
- Fairness cost inversion so lower fairness increases cost, with recommendation multipliers
- Final pay calculation includes traffic and weather bonuses plus fairness compensation
- Human-readable reasoning for each assignment, including difficulty, distance, and vehicle compatibility

**Section sources**
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L88-L107)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L372-L421)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L463-L489)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L491-L524)

### Fairness Engine Analysis
The fairness engine tracks driver workload over a configurable window, computes fairness indices, fatigue penalties, and recommendations. It also provides team summaries and identifies drivers needing attention.

```mermaid
flowchart TD
StartF(["Start Fairness Evaluation"]) --> Fetch["Fetch Recent Assignments<br/>for Driver"]
Fetch --> Factors["Compute Fairness Factors<br/>(Assignments, Distances, Durations, Earnings,<br/>Difficulty Distribution, Fatigue, Rest Periods)"]
Factors --> TeamAvg["Compute Team Averages<br/>for Comparison"]
TeamAvg --> Index["Calculate Fairness Index<br/>(Weighted Components)"]
Index --> Workload["Determine Workload Level<br/>(Relative to Team Avg)"]
Workload --> Rec["Generate Recommendation<br/>(Prioritize/Normal/Rest)"]
Rec --> Explain["Create Human-Readable Explanation"]
Explain --> EndF(["End"])
```

**Diagram sources**
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L93-L130)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L225-L277)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L319-L366)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L468-L481)

Key implementation highlights:
- Fairness index computed from assignment count fairness (30%), difficulty fairness (25%), extreme route fairness (20%), fatigue penalty (15%), and rest period bonus (10%)
- Fatigue score accumulates exponentially with consecutive difficult assignments
- Recommendations drive dispatch behavior: prioritize light workloads, rest overloaded drivers, or assign normally

**Section sources**
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L72-L88)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L368-L395)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L468-L480)

### Difficulty Engine Analysis
The difficulty engine computes objective delivery difficulty from multiple factors and produces difficulty levels (L1–L4) along with explanations.

```mermaid
flowchart TD
StartD(["Start Difficulty Calculation"]) --> Factors["Collect Factors<br/>(Package Weight/Size/Value,<br/>Distance/Duration,<br/>Accessibility,<br/>Traffic/Weather,<br/>Timing)"]
Factors --> Package["Compute Package Difficulty"]
Factors --> Distance["Compute Distance Difficulty"]
Factors --> Accessibility["Compute Accessibility Difficulty"]
Factors --> Traffic["Compute Traffic Difficulty"]
Factors --> Weather["Compute Weather Difficulty"]
Factors --> Timing["Compute Timing Difficulty"]
Package --> Weighted["Weighted Combination"]
Distance --> Weighted
Accessibility --> Weighted
Traffic --> Weighted
Weather --> Weighted
Timing --> Weighted
Weighted --> Level["Map to Difficulty Level<br/>(L1–L4)"]
Level --> ExplainD["Generate Human-Readable Explanation"]
ExplainD --> EndD(["End"])
```

**Diagram sources**
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L98-L145)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L147-L279)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L281-L350)

Key implementation highlights:
- Weighted components: package (20%), distance (25%), accessibility (15%), traffic (20%), weather (15%), timing (5%)
- Difficulty thresholds map scores to L1–L4 levels
- Explanations highlight heavy packages, long distances, stairs/elevators, traffic, weather, and timing impacts

**Section sources**
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L80-L96)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L281-L286)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L288-L350)

### Pay Engine Analysis
The pay engine calculates transparent pay with configurable rates and bonuses, ensuring fairness compensation when drivers’ historical fairness is low.

```mermaid
flowchart TD
StartP(["Start Pay Calculation"]) --> Base["Compute Base Pay<br/>(Fixed + Per-Kilometer)"]
Base --> DiffBonus["Compute Difficulty Bonus"]
Base --> TrafficBonus["Compute Traffic Bonus"]
Base --> WeatherBonus["Compute Weather Bonus"]
Base --> TimeBonus["Compute Time-Based Bonuses"]
Base --> FairComp["Compute Fairness Compensation<br/>(If Fairness Index Below Threshold)"]
Base --> Insurance["Compute Insurance Fee<br/>(If Package Value Above Threshold)"]
DiffBonus --> Gross["Compute Gross Pay"]
TrafficBonus --> Gross
WeatherBonus --> Gross
TimeBonus --> Gross
FairComp --> Gross
Insurance --> Net["Compute Net Pay<br/>(Gross - Insurance)"]
Gross --> Breakdown["Generate Pay Breakdown<br/>and Explanation"]
Breakdown --> EndP(["End"])
```

**Diagram sources**
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L121-L183)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L227-L281)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L328-L364)

Key implementation highlights:
- Configurable pay rates and multipliers for difficulty levels
- Traffic, weather, rush hour, night, weekend, and holiday bonuses
- Fairness compensation for drivers with historically low fairness indices
- Detailed explanation of each component for transparency

**Section sources**
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L28-L81)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L268-L280)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L328-L364)

### ML Service Analysis
The ML service provides effort prediction and explainability using XGBoost and SHAP. It automatically determines when to retrain models and persists them for production use.

```mermaid
sequenceDiagram
participant API as "API"
participant ML as "ML Service"
participant Model as "XGBoost Model"
participant SHAP as "SHAP Explainer"
API->>ML : Request Prediction (Delivery, Driver, Traffic, Weather)
ML->>ML : Prepare Features
ML->>Model : Predict Effort Deviation
Model-->>ML : Prediction + Confidence
ML->>SHAP : Generate Feature Contributions
SHAP-->>ML : SHAP Explanation
ML-->>API : Prediction, Confidence, Explanation
```

**Diagram sources**
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L45-L83)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L267-L304)

Key implementation highlights:
- Automatic retraining based on time elapsed and new samples
- SHAP-based explanations for model interpretability
- Feature engineering from deliveries and drivers, including temporal and categorical variables

**Section sources**
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L84-L101)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L168-L210)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L267-L304)

### API Workflow: Dispatch Assignment
The dispatch endpoint orchestrates assignment optimization, optionally creating assignment records and returning explanations and summaries.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Dispatch Endpoint"
participant Dispatch as "Dispatch Engine"
participant Fairness as "Fairness Engine"
participant Difficulty as "Difficulty Engine"
participant DB as "Database"
Client->>API : POST /api/v1/dispatch/assign
API->>Dispatch : Optimize Assignments
Dispatch->>Difficulty : Evaluate Delivery Difficulty
Dispatch->>Fairness : Evaluate Driver Fairness
Dispatch->>DB : Query Drivers/Deliveries
Dispatch-->>API : DispatchResult
API->>DB : Create Assignment Records (Optional)
API-->>Client : DispatchResult + Explanations
```

**Diagram sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L77)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L93-L130)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L98-L145)

**Section sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L77)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)

### Frontend Integration
The frontend provides role-based navigation, login, and dashboard metrics. The dashboard displays key operational indicators including active deliveries, available drivers, revenue, and fairness scores.

```mermaid
graph TB
Home["Home Page"] --> Login["Login Form"]
Home --> Features["Features Overview"]
Dashboard["Dashboard"] --> Metrics["Dashboard Metrics Cards"]
Metrics --> Active["Active Deliveries"]
Metrics --> Drivers["Available Drivers"]
Metrics --> Revenue["Today's Revenue"]
Metrics --> Fairness["Fairness Score"]
```

**Diagram sources**
- [frontend/src/app/page.tsx](file://frontend/src/app/page.tsx#L9-L68)
- [frontend/src/components/dashboard/dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx#L10-L89)

**Section sources**
- [frontend/src/app/page.tsx](file://frontend/src/app/page.tsx#L9-L68)
- [frontend/src/components/dashboard/dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx#L29-L61)

## Dependency Analysis
The system exhibits strong cohesion within each engine and clear separation of concerns. Dependencies flow from API endpoints to services, with services interacting with models, schemas, and external APIs. Fairness and difficulty engines feed into the dispatch engine, which in turn influences pay calculations.

```mermaid
graph TB
API_Dispatch["/dispatch endpoints"] --> Dispatch["Dispatch Engine"]
API_Fairness["/fairness endpoints"] --> Fairness["Fairness Engine"]
Dispatch --> Difficulty["Difficulty Engine"]
Dispatch --> Fairness
Dispatch --> Pay["Pay Engine"]
Dispatch --> Models["Models/Assignments"]
Fairness --> Models
Difficulty --> Models
Pay --> Models
Dispatch --> External["Traffic/Weather APIs"]
Fairness --> External
```

**Diagram sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [app/api/v1/endpoints/fairness.py](file://app/api/v1/endpoints/fairness.py#L1-L254)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L25-L28)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L19-L23)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L21-L22)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L21-L25)

**Section sources**
- [app/models/assignment.py](file://app/models/assignment.py#L1-L63)
- [app/models/driver.py](file://app/models/driver.py#L25-L44)
- [app/schemas/assignment.py](file://app/schemas/assignment.py#L1-L57)

## Performance Considerations
- Multi-objective optimization uses a greedy assignment approach to reduce computational overhead while maintaining fairness-awareness.
- Redis caching supports real-time data and session management, reducing database load for frequently accessed metrics.
- Background tasks (Celery) handle asynchronous processing for ML model training and periodic fairness metric updates.
- External API integrations (traffic and weather) are leveraged judiciously, with context-aware requests to minimize latency.
- Database connection pooling and migrations ensure scalability and reliability.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- No drivers available: The dispatch engine returns unassigned deliveries when no feasible candidates exist; verify driver availability and constraints.
- Fairness calculation errors: The fairness engine gracefully handles exceptions and continues processing; check driver assignment history and team averages.
- ML model not available: The ML service falls back to default predictions; ensure model training completes successfully and is persisted.
- Pay calculation discrepancies: Verify difficulty levels, traffic/weather conditions, and fairness compensation thresholds align with expectations.

**Section sources**
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L129-L145)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L574-L577)
- [backend/app/services/ml_service.py](file://backend/app/services/ml_service.py#L57-L59)
- [app/services/pay_engine.py](file://app/services/pay_engine.py#L276-L278)

## Conclusion
OmniFair AI delivers a production-ready, fairness-aware dispatch platform that balances efficiency with ethical treatment of drivers. Through multi-objective optimization, fairness-aware algorithms, and explainable machine learning, it ensures transparency, testability, and deployability. The platform’s APIs, dashboards, and audit-ready features make it suitable for real-world logistics operations, improving driver satisfaction while maintaining operational excellence.

[No sources needed since this section summarizes without analyzing specific files]