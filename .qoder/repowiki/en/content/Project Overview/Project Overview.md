# Project Overview

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [SYSTEM_OVERVIEW.md](file://SYSTEM_OVERVIEW.md)
- [app/main.py](file://app/main.py)
- [backend/app/main.py](file://backend/app/main.py)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py)
- [app/models/driver.py](file://app/models/driver.py)
- [app/models/delivery.py](file://app/models/delivery.py)
- [app/schemas/driver.py](file://app/schemas/driver.py)
- [app/schemas/delivery.py](file://app/schemas/delivery.py)
- [frontend/src/app/layout.tsx](file://frontend/src/app/layout.tsx)
- [frontend/package.json](file://frontend/package.json)
- [requirements.txt](file://requirements.txt)
- [docker-compose.yml](file://docker-compose.yml)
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
OmniFair AI is an explainable AI platform that delivers fairness-aware, multi-objective dispatch for last-mile logistics. Its core principle is “efficiency without fairness is not intelligence.” The system balances real-time difficulty with historical workload to assign routes and compute pay, ensuring transparency, testability, and production readiness. It integrates external data (traffic, weather), supports real-time updates, and provides human-readable explanations for every decision.

Practical value:
- Ethical dispatch reduces driver attrition, improves satisfaction, and ensures compliance.
- Transparent pay calculation and audit trails help companies demonstrate fairness.
- Explainable AI with SHAP-based insights enables stakeholder trust and bias detection.

## Project Structure
The repository is organized into a backend (FastAPI), a frontend (Next.js), shared services, and infrastructure assets. The backend encapsulates the dispatch, fairness, and difficulty engines, exposes REST endpoints, and manages persistence and caching. The frontend provides dashboards, maps, and analytics.

```mermaid
graph TB
subgraph "Frontend (Next.js)"
FE_L["layout.tsx"]
FE_PKG["package.json"]
end
subgraph "Backend (FastAPI)"
BE_MAIN["app/main.py"]
BE_API["dispatch endpoints"]
BE_SERVICES["dispatch_engine.py<br/>fairness_engine.py<br/>difficulty_engine.py"]
BE_MODELS["models driver.py<br/>delivery.py"]
BE_SCHEMAS["schemas driver.py<br/>delivery.py"]
end
subgraph "Infrastructure"
DC["docker-compose.yml"]
REQ["requirements.txt"]
end
FE_L --> BE_MAIN
FE_PKG --> BE_MAIN
BE_API --> BE_SERVICES
BE_SERVICES --> BE_MODELS
BE_MODELS --> BE_SCHEMAS
DC --> BE_MAIN
DC --> FE_L
REQ --> BE_MAIN
```

**Diagram sources**
- [frontend/src/app/layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [frontend/package.json](file://frontend/package.json#L1-L50)
- [app/main.py](file://app/main.py#L1-L36)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)
- [app/models/driver.py](file://app/models/driver.py#L1-L44)
- [app/models/delivery.py](file://app/models/delivery.py#L1-L64)
- [app/schemas/driver.py](file://app/schemas/driver.py#L1-L40)
- [app/schemas/delivery.py](file://app/schemas/delivery.py#L1-L58)
- [docker-compose.yml](file://docker-compose.yml#L1-L116)
- [requirements.txt](file://requirements.txt#L1-L15)

**Section sources**
- [README.md](file://README.md#L1-L305)
- [SYSTEM_OVERVIEW.md](file://SYSTEM_OVERVIEW.md#L1-L244)
- [app/main.py](file://app/main.py#L1-L36)
- [backend/app/main.py](file://backend/app/main.py#L1-L85)
- [docker-compose.yml](file://docker-compose.yml#L1-L116)

## Core Components
- Fairness-Aware Dispatch Engine: Multi-objective optimization that minimizes distance/time while penalizing unfair workloads and fatigue, and incorporates urgency and difficulty.
- Fairness Memory Engine: Historical workload tracking (7-day windows) to compute fairness index, fatigue, and recommendations.
- Difficulty Scoring Engine: Objective difficulty calculation from package, distance, accessibility, traffic, weather, and timing.
- Explainable AI: Human-readable explanations, fairness scores, and audit trails for every assignment.
- Pay Calculator: Base pay plus difficulty, traffic, weather, and fairness compensation.
- API Surface: Endpoints for assignment, batch dispatch, previews, driver availability, and optimization settings.

**Section sources**
- [README.md](file://README.md#L167-L234)
- [SYSTEM_OVERVIEW.md](file://SYSTEM_OVERVIEW.md#L40-L133)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L67-L578)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L23-L350)

## Architecture Overview
OmniFair AI follows a layered architecture:
- Presentation: Next.js frontend with maps and dashboards.
- API: FastAPI backend exposing REST endpoints.
- Services: Dispatch, fairness, difficulty, and pay engines.
- Persistence: PostgreSQL with SQLAlchemy ORM.
- Caching/Async: Redis and Celery for caching and background jobs.
- External Integrations: Traffic and weather APIs for dynamic context.

```mermaid
graph TB
UI["Frontend (Next.js)"]
API["FastAPI Backend"]
DIS["Dispatch Engine"]
FAR["Fairness Engine"]
DIF["Difficulty Engine"]
DB["PostgreSQL"]
CACHE["Redis"]
CEL["Celery Workers"]
EXT_T["Traffic API"]
EXT_W["Weather API"]
UI --> API
API --> DIS
API --> FAR
API --> DIF
DIS --> DB
FAR --> DB
DIF --> DB
DIS --> CACHE
FAR --> CACHE
DIF --> CACHE
DIS --> CEL
FAR --> CEL
DIF --> CEL
DIF --> EXT_T
DIF --> EXT_W
```

**Diagram sources**
- [frontend/src/app/layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [backend/app/main.py](file://backend/app/main.py#L20-L85)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L67-L578)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [docker-compose.yml](file://docker-compose.yml#L35-L113)

## Detailed Component Analysis

### Dispatch Engine
The dispatch engine performs multi-objective optimization balancing efficiency and fairness. It computes a cost matrix considering distance, fairness penalties, fatigue, difficulty, and urgency, then greedily assigns the lowest-cost feasible pairs. It also estimates pay and generates human-readable explanations.

```mermaid
flowchart TD
Start(["Optimize Assignments"]) --> GetAvail["Get Available Drivers"]
GetAvail --> GetDels["Filter Pending Deliveries"]
GetDels --> FeasCheck{"Feasible?<br/>vehicle, distance,<br/>availability"}
FeasCheck --> |No| Skip["Skip Candidate"]
FeasCheck --> |Yes| Eval["Evaluate Candidate:<br/>difficulty + fairness + costs"]
Eval --> Cost["Compute Weighted Cost"]
Cost --> Store["Store Candidate"]
Store --> More{"More Candidates?"}
More --> |Yes| FeasCheck
More --> |No| Sort["Sort by Cost"]
Sort --> Greedy["Greedy Assignment"]
Greedy --> Pay["Estimate Final Pay"]
Pay --> Explain["Generate Reasoning"]
Explain --> Persist["Persist Assignment & Update Status"]
Persist --> Summary["Build Optimization Summary"]
Summary --> End(["Return Results"])
```

**Diagram sources**
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L258-L324)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L423-L452)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L463-L489)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L491-L524)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L526-L564)

**Section sources**
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L138)

### Fairness Engine
The fairness engine tracks driver workload over a configurable window (default 7 days), computing:
- Average difficulty
- Extreme route count (L3/L4)
- Fatigue score from consecutive difficult assignments
- Fairness index as a weighted combination of these factors
- Recommendations (prioritize/rest/normal) and explanations

```mermaid
flowchart TD
StartF(["Calculate Driver Fairness"]) --> Factors["Compute Factors:<br/>assignments, distances, durations,<br/>earnings, difficulty dist., fatigue"]
Factors --> TeamAvg["Compute Team Averages"]
TeamAvg --> Index["Compute Fairness Index<br/>(weighted components)"]
Index --> Workload["Determine Workload Level"]
Workload --> Rec["Generate Recommendation"]
Rec --> ExplainF["Create Explanation"]
ExplainF --> PersistF["Persist Fairness Metric"]
PersistF --> EndF(["Return FairnessResult"])
```

**Diagram sources**
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L93-L130)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L225-L277)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L319-L366)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L468-L480)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L482-L521)

**Section sources**
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L67-L578)

### Difficulty Scoring Engine
The difficulty engine computes a normalized difficulty score from package characteristics, distance/duration, accessibility, traffic, weather, and timing. It maps the score to difficulty levels (L1–L4) and provides a human-readable explanation.

```mermaid
flowchart TD
StartD(["Calculate Difficulty"]) --> PF["Package Score"]
StartD --> DF["Distance Score"]
StartD --> AF["Accessibility Score"]
StartD --> TF["Traffic Score"]
StartD --> WF["Weather Score"]
StartD --> TimF["Timing Score"]
PF --> Combine["Weighted Sum"]
DF --> Combine
AF --> Combine
TF --> Combine
WF --> Combine
TimF --> Combine
Combine --> Bound["Clip to [0,1]"]
Bound --> Level["Map to L1–L4"]
Level --> ExplainD["Generate Explanation"]
ExplainD --> EndD(["Return DifficultyResult"])
```

**Diagram sources**
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L98-L145)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L147-L280)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L288-L350)

**Section sources**
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)

### API Workflow: Dispatch Assignment
End-to-end assignment flow from request to persisted result.

```mermaid
sequenceDiagram
participant Client as "Dispatcher"
participant API as "dispatch.py"
participant Disp as "DispatchEngine"
participant Fair as "FairnessEngine"
participant Diff as "DifficultyEngine"
participant DB as "PostgreSQL"
Client->>API : POST /api/v1/dispatch/assign
API->>Disp : dispatch_deliveries(...)
Disp->>Diff : evaluate_delivery_difficulty(...)
Disp->>Fair : evaluate_driver_fairness(...)
Disp->>Disp : compute costs (distance, fairness, fatigue, difficulty, urgency)
Disp->>Disp : greedy assignment
Disp-->>API : DispatchResult
API-->>Client : DispatchResult
Client->>API : POST /api/v1/dispatch/assign (create_assignments=true)
API->>Disp : create_optimized_assignments(...)
Disp->>DB : persist Assignment + update Delivery status
API-->>Client : DispatchResult + created_assignment_ids
```

**Diagram sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L77)
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L67-L75)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L258-L324)
- [app/services/fairness_engine.py](file://app/services/fairness_engine.py#L93-L130)
- [app/services/difficulty_engine.py](file://app/services/difficulty_engine.py#L354-L379)

**Section sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L1-L596)

## Dependency Analysis
- Backend runtime and libraries are declared in requirements.txt.
- Frontend dependencies include Next.js, TypeScript, TailwindCSS, Zustand, Mapbox GL, and Recharts.
- Docker Compose orchestrates PostgreSQL, Redis, FastAPI backend, Celery workers, and the Next.js frontend.

```mermaid
graph LR
RQ["requirements.txt"] --> BE["FastAPI Backend"]
FP["frontend/package.json"] --> FE["Next.js Frontend"]
DC["docker-compose.yml"] --> BE
DC --> FE
DC --> PG["PostgreSQL"]
DC --> RD["Redis"]
DC --> CL["Celery"]
```

**Diagram sources**
- [requirements.txt](file://requirements.txt#L1-L15)
- [frontend/package.json](file://frontend/package.json#L1-L50)
- [docker-compose.yml](file://docker-compose.yml#L1-L116)

**Section sources**
- [requirements.txt](file://requirements.txt#L1-L15)
- [frontend/package.json](file://frontend/package.json#L1-L50)
- [docker-compose.yml](file://docker-compose.yml#L1-L116)

## Performance Considerations
- Greedy assignment heuristic keeps dispatch computation efficient for moderate scales; consider Hungarian algorithm extensions for larger fleets.
- Redis caching can accelerate repeated queries for driver availability and fairness metrics.
- Database connection pooling and indexing on frequently queried fields (driver status, delivery status) improve throughput.
- External API calls (traffic/weather) should be cached and retried with backoff to avoid latency spikes.
- Asynchronous processing via Celery offloads heavy computations (batch fairness updates, ML inference) from request threads.

## Troubleshooting Guide
- Health checks: Use the root and health endpoints to verify service status and database connectivity.
- Logs: Startup/shutdown events and health checks log structured messages; inspect container logs for errors.
- Authentication: Ensure JWT secret and environment variables are configured; verify CORS settings for cross-origin requests.
- External APIs: Confirm API keys for traffic and weather are set; otherwise, fallbacks apply in demo mode.
- Database migrations: Alembic upgrades are executed automatically during compose startup; verify migration status if schema issues arise.

**Section sources**
- [backend/app/main.py](file://backend/app/main.py#L55-L81)
- [app/main.py](file://app/main.py#L30-L36)
- [docker-compose.yml](file://docker-compose.yml#L54-L62)

## Conclusion
OmniFair AI demonstrates a production-grade, fairness-aware dispatch platform that aligns operational efficiency with ethical treatment of drivers. By combining multi-objective optimization, explainable AI, and transparent pay calculations, it offers a deployable solution for real-world logistics. The modular backend, robust frontend, and containerized infrastructure enable rapid iteration and scalable deployment.

## Appendices

### Technology Stack
- Backend: FastAPI, PostgreSQL, Redis, Celery, SQLAlchemy/Alembic, Pydantic, JWT/RBAC
- Frontend: Next.js, TypeScript, TailwindCSS/ShadCN UI, Zustand, Mapbox GL, Recharts
- Infrastructure: Docker/Docker Compose, external APIs (traffic/weather)

**Section sources**
- [README.md](file://README.md#L55-L77)
- [SYSTEM_OVERVIEW.md](file://SYSTEM_OVERVIEW.md#L7-L39)
- [frontend/package.json](file://frontend/package.json#L12-L44)
- [requirements.txt](file://requirements.txt#L1-L15)

### Key Features
- Fairness-aware route assignment with historical workload and fatigue considerations
- Transparent pay calculation with difficulty and environmental bonuses
- Explainable AI with human-readable reasoning and audit trails
- Real-time updates, background processing, and comprehensive observability

**Section sources**
- [README.md](file://README.md#L30-L54)
- [SYSTEM_OVERVIEW.md](file://SYSTEM_OVERVIEW.md#L90-L133)

### Practical Examples
- Scenario A: High traffic and heavy rain increase difficulty and compensate pay; fairness engine prioritizes rested drivers.
- Scenario B: Urgent deliveries receive urgency boosts while still respecting fairness thresholds.
- Scenario C: Batch dispatch filters by priority and limits volume for predictable throughput.

**Section sources**
- [app/api/v1/endpoints/dispatch.py](file://app/api/v1/endpoints/dispatch.py#L80-L138)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L394-L421)
- [app/services/dispatch_engine.py](file://app/services/dispatch_engine.py#L463-L489)