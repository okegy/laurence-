# Service Layer Architecture

<cite>
**Referenced Files in This Document**
- [dispatch_engine.py](file://app/services/dispatch_engine.py)
- [fairness_engine.py](file://app/services/fairness_engine.py)
- [difficulty_engine.py](file://app/services/difficulty_engine.py)
- [pay_engine.py](file://app/services/pay_engine.py)
- [audit_service.py](file://backend/app/services/audit_service.py)
- [ml_service.py](file://backend/app/services/ml_service.py)
- [external_apis.py](file://backend/app/services/external_apis.py)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py)
- [deps.py](file://app/api/deps.py)
- [main.py](file://backend/app/main.py)
- [api.py](file://backend/app/api/v1/api.py)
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
This document describes the service layer architecture for the OmniFair AI platform. The system implements a fairness-aware dispatch and pay optimization service with independent modules for:
- Dispatch optimization engine
- Fairness engine
- Difficulty scoring engine
- Pay calculation engine
- Machine learning service for explainable AI
- Audit service for compliance tracking
- External API service for third-party integrations

The services are designed around clear interface contracts, dependency injection via FastAPI, robust error handling, and transparent inter-service communication patterns. This document explains responsibilities, method signatures, validation, return handling, lifecycle management, and integration flows.

## Project Structure
The service layer is organized by functional domain and integrated through FastAPI dependency injection. The backend application initializes database resources and exposes API endpoints that delegate to service modules.

```mermaid
graph TB
subgraph "FastAPI Application"
MAIN["backend/app/main.py"]
API["backend/app/api/v1/api.py"]
ENDPOINTS["app/api/v1/endpoints/dispatch.py"]
end
subgraph "Service Layer"
DISPATCH["app/services/dispatch_engine.py"]
FAIRNESS["app/services/fairness_engine.py"]
DIFFICULTY["app/services/difficulty_engine.py"]
PAY["app/services/pay_engine.py"]
AUDIT["backend/app/services/audit_service.py"]
ML["backend/app/services/ml_service.py"]
EXTERNAL["backend/app/services/external_apis.py"]
end
MAIN --> API
API --> ENDPOINTS
ENDPOINTS --> DISPATCH
DISPATCH --> FAIRNESS
DISPATCH --> DIFFICULTY
DISPATCH --> PAY
AUDIT -. "compliance logging" .- ENDPOINTS
ML -. "effort prediction" .- ENDPOINTS
EXTERNAL -. "traffic/weather" .- ENDPOINTS
```

**Diagram sources**
- [main.py](file://backend/app/main.py#L20-L48)
- [api.py](file://backend/app/api/v1/api.py#L7-L16)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L172)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L131)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L145)
- [pay_engine.py](file://app/services/pay_engine.py#L112-L183)
- [audit_service.py](file://backend/app/services/audit_service.py#L16-L101)
- [ml_service.py](file://backend/app/services/ml_service.py#L27-L83)
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L190)

**Section sources**
- [main.py](file://backend/app/main.py#L20-L48)
- [api.py](file://backend/app/api/v1/api.py#L7-L16)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L1-L350)

## Core Components
This section outlines each service’s responsibilities, interfaces, and integration points.

- Dispatch Engine
  - Responsibility: Optimal assignment of deliveries to drivers using a multi-objective cost function that balances efficiency, fairness, fatigue, difficulty, and urgency.
  - Key methods: optimize_assignments, create_assignments, _calculate_cost_matrix, _solve_assignment_problem.
  - Interfaces: DispatchContext, DispatchConstraints, DispatchResult, AssignmentCandidate.
  - Dependencies: FairnessEngine, DifficultyEngine, CRUD assignment/driver/delivery.
  - Validation: Ensures drivers are available, deliveries are pending, and feasibility checks pass.
  - Return handling: Returns DispatchResult with assignments, unassigned deliveries, and optimization summary.

- Fairness Engine
  - Responsibility: Compute driver fairness metrics, recommend assignment priorities/rest, and maintain fairness summaries.
  - Key methods: calculate_driver_fairness, update_fairness_metrics, get_team_fairness_summary, _calculate_fairness_index.
  - Interfaces: FairnessResult, FairnessFactors.
  - Dependencies: CRUD assignment/driver/fairness_metric.
  - Validation: Handles missing data gracefully and provides fallbacks.
  - Return handling: Returns FairnessResult with recommendation and explanation.

- Difficulty Engine
  - Responsibility: Quantify delivery difficulty from package, distance, accessibility, traffic, weather, and timing.
  - Key methods: calculate_difficulty, _calculate_package_difficulty, _calculate_traffic_difficulty, _calculate_weather_difficulty.
  - Interfaces: DifficultyResult, DifficultyFactors.
  - Dependencies: None external.
  - Validation: Normalizes inputs and ensures bounded outputs.
  - Return handling: Returns DifficultyResult with difficulty score and level.

- Pay Engine
  - Responsibility: Calculate transparent pay with configurable rates, bonuses, and deductions.
  - Key methods: calculate_pay, update_assignment_pay, _calculate_fairness_compensation.
  - Interfaces: PayConfiguration, PayBreakdown.
  - Dependencies: FairnessEngine for fairness compensation.
  - Validation: Validates assignment existence and applies caps and defaults.
  - Return handling: Returns PayBreakdown with detailed breakdown and explanation.

- Audit Service
  - Responsibility: Comprehensive audit logging for compliance and transparency.
  - Key methods: log_delivery_created, log_delivery_assigned, log_status_change, log_ml_prediction, log_fairness_adjustment, get_audit_trail.
  - Interfaces: Uses AuditLog and related enums/models.
  - Dependencies: SQLAlchemy ORM and models.
  - Validation: Filters and orders logs; handles missing data.
  - Return handling: Persists logs and returns lists for queries.

- ML Service
  - Responsibility: Train and serve explainable effort predictions using XGBoost + SHAP.
  - Key methods: predict_delivery_effort, train_model, should_retrain_model, _generate_shap_explanation.
  - Interfaces: Trains on completed deliveries and returns predictions with SHAP explanations.
  - Dependencies: XGBoost, SHAP, joblib, scikit-learn.
  - Validation: Graceful degradation when model unavailable; logs errors.
  - Return handling: Returns (prediction, confidence, explanation).

- External API Service
  - Responsibility: Integrate traffic and weather data from third-party APIs.
  - Key methods: get_traffic_factor, get_weather_factor, get_route_info.
  - Interfaces: Asynchronous HTTP client with timeouts and concurrency.
  - Dependencies: httpx, settings keys.
  - Validation: Defaults when API keys are missing; sanitizes and caps factors.
  - Return handling: Returns numeric factors and human-readable descriptions.

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L172)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L131)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L145)
- [pay_engine.py](file://app/services/pay_engine.py#L112-L183)
- [audit_service.py](file://backend/app/services/audit_service.py#L16-L101)
- [ml_service.py](file://backend/app/services/ml_service.py#L27-L83)
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L190)

## Architecture Overview
The service layer follows a layered architecture with explicit separation of concerns. API endpoints depend on services, which in turn depend on CRUD and models. Services communicate via typed interfaces and shared enums.

```mermaid
graph TB
CLIENT["Client"]
API["FastAPI Endpoints<br/>dispatch.py"]
DISPATCH["DispatchEngine"]
FAIRNESS["FairnessEngine"]
DIFFICULTY["DifficultyEngine"]
PAY["PayEngine"]
AUDIT["AuditService"]
ML["MLService"]
EXTERNAL["ExternalAPIService"]
CLIENT --> API
API --> DISPATCH
DISPATCH --> FAIRNESS
DISPATCH --> DIFFICULTY
DISPATCH --> PAY
DISPATCH --> AUDIT
DISPATCH --> ML
DISPATCH --> EXTERNAL
```

**Diagram sources**
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L77)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L172)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L131)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L145)
- [pay_engine.py](file://app/services/pay_engine.py#L112-L183)
- [audit_service.py](file://backend/app/services/audit_service.py#L16-L101)
- [ml_service.py](file://backend/app/services/ml_service.py#L27-L83)
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L190)

## Detailed Component Analysis

### Dispatch Engine
The dispatch engine orchestrates assignment optimization using a composite cost function and a greedy assignment solver. It integrates difficulty and fairness signals and supports optional creation of assignment records.

```mermaid
classDiagram
class DispatchEngine {
+optimize_assignments(delivery_ids, context, constraints) DispatchResult
+create_assignments(dispatch_result, context) Assignment[]
-_calculate_cost_matrix(drivers, deliveries, context) Tuple
-_solve_assignment_problem(matrix, candidates, drivers, deliveries) AssignmentCandidate[]
-_evaluate_assignment_candidate(driver, delivery, context) AssignmentCandidate
-_calculate_final_pay(candidate, context) float
}
class FairnessEngine {
+calculate_driver_fairness(driver_id, days_back) FairnessResult
}
class DifficultyEngine {
+calculate_difficulty(factors) DifficultyResult
}
DispatchEngine --> FairnessEngine : "uses"
DispatchEngine --> DifficultyEngine : "uses"
```

**Diagram sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L172)
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L131)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L98-L145)

Key method signatures and validation:
- optimize_assignments validates constraints and returns DispatchResult with empty arrays if no drivers or deliveries are available.
- create_assignments updates delivery statuses and persists assignments.
- Internal helpers compute costs, pay, and explanations.

Return value handling:
- DispatchResult encapsulates assignments, unassigned deliveries, and summary metrics.

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L174-L215)

### Fairness Engine
Computes driver fairness metrics and generates recommendations to balance workload and prevent burnout.

```mermaid
flowchart TD
Start(["Evaluate Driver Fairness"]) --> LoadAssignments["Load Recent Assignments"]
LoadAssignments --> ComputeMetrics["Compute Metrics:<br/>Avg Difficulty, Extremes, Fatigue"]
ComputeMetrics --> TeamAverages["Compute Team Averages"]
TeamAverages --> FairnessIndex["Calculate Fairness Index"]
FairnessIndex --> Recommendation["Generate Recommendation"]
Recommendation --> Explanation["Create Explanation"]
Explanation --> End(["Return FairnessResult"])
```

**Diagram sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L131)

Validation and error handling:
- Gracefully handles missing data and returns neutral defaults.
- Provides vs-team-average comparisons for transparency.

**Section sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L131)

### Difficulty Engine
Quantifies delivery difficulty from multiple factors and produces a normalized score and level.

```mermaid
flowchart TD
Start(["Calculate Difficulty"]) --> Factors["Assemble Factors:<br/>Package, Distance, Accessibility, Traffic, Weather, Timing"]
Factors --> Scores["Compute Factor Scores"]
Scores --> Weighted["Weighted Combination"]
Weighted --> Thresholds["Map to Difficulty Level"]
Thresholds --> Breakdown["Build Factor Breakdown"]
Breakdown --> Explanation["Generate Explanation"]
Explanation --> End(["Return DifficultyResult"])
```

**Diagram sources**
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L98-L145)

Validation and error handling:
- Normalizes inputs and caps extreme values.
- Produces human-readable explanations.

**Section sources**
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L98-L145)

### Pay Engine
Calculates transparent pay with configurable bonuses and deductions, integrating fairness compensation.

```mermaid
sequenceDiagram
participant API as "API Endpoint"
participant Pay as "PayEngine"
participant Fair as "FairnessEngine"
participant DB as "Database"
API->>Pay : calculate_pay(assignment, traffic, weather, time)
Pay->>DB : load assignment
Pay->>Pay : compute base + distance
Pay->>Pay : compute difficulty bonus
Pay->>Pay : compute traffic/weather/time bonuses
Pay->>Fair : evaluate_driver_fairness(driver_id)
Fair-->>Pay : fairness_result
Pay->>Pay : apply fairness compensation
Pay->>DB : persist final_pay and reasoning_metadata
Pay-->>API : PayBreakdown
```

**Diagram sources**
- [pay_engine.py](file://app/services/pay_engine.py#L117-L183)
- [pay_engine.py](file://app/services/pay_engine.py#L185-L217)
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L131)

Validation and error handling:
- Validates assignment existence and applies caps.
- Gracefully handles fairness calculation failures.

**Section sources**
- [pay_engine.py](file://app/services/pay_engine.py#L117-L183)
- [pay_engine.py](file://app/services/pay_engine.py#L185-L217)

### Audit Service
Provides comprehensive audit logging for compliance and transparency.

```mermaid
classDiagram
class AuditService {
+log_delivery_created(delivery, user_id, route_info) void
+log_delivery_assigned(delivery, assignment_result, user_id) void
+log_status_change(delivery, old_status, new_status, user_id) void
+log_ml_prediction(delivery, prediction, confidence, shap_values) void
+log_fairness_adjustment(driver_id, adjustment_amount, reason, user_id) void
+get_audit_trail(entity_type, entity_id, action, limit) AuditLog[]
}
```

**Diagram sources**
- [audit_service.py](file://backend/app/services/audit_service.py#L16-L101)

Validation and error handling:
- Filters and orders logs; returns empty lists when no matches.

**Section sources**
- [audit_service.py](file://backend/app/services/audit_service.py#L16-L101)

### ML Service
Trains and serves explainable effort predictions using XGBoost and SHAP.

```mermaid
sequenceDiagram
participant API as "API Endpoint"
participant ML as "MLService"
participant DB as "Database"
API->>ML : predict_delivery_effort(delivery, driver, traffic, weather)
alt Model exists
ML->>DB : prepare_features()
ML->>ML : scale + predict
ML->>ML : generate SHAP explanation
ML-->>API : (prediction, confidence, explanation)
else Model missing
ML-->>API : default prediction + explanation
end
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L45-L83)
- [ml_service.py](file://backend/app/services/ml_service.py#L103-L166)

Validation and error handling:
- Graceful degradation with warnings; logs training and prediction errors.

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L45-L83)
- [ml_service.py](file://backend/app/services/ml_service.py#L103-L166)

### External API Service
Fetches traffic and weather data asynchronously and returns factors for downstream use.

```mermaid
sequenceDiagram
participant API as "API Endpoint"
participant Ext as "ExternalAPIService"
participant HERE as "HERE Maps"
participant OW as "OpenWeather"
API->>Ext : get_route_info(pickup_lat, pickup_lng, delivery_lat, delivery_lng)
par Concurrency
Ext->>HERE : fetch traffic
Ext->>OW : fetch weather
end
HERE-->>Ext : traffic_factor
OW-->>Ext : weather_factor
Ext-->>API : route_info (distance, duration, factors)
```

**Diagram sources**
- [external_apis.py](file://backend/app/services/external_apis.py#L136-L190)

Validation and error handling:
- Defaults when API keys are missing; sanitizes and caps factors.

**Section sources**
- [external_apis.py](file://backend/app/services/external_apis.py#L136-L190)

## Dependency Analysis
The service layer exhibits low coupling and high cohesion. Services depend on shared models, enums, and CRUD utilities. Dependency injection is achieved via FastAPI Depends, ensuring clean separation between API and service layers.

```mermaid
graph TB
DEPS["app/api/deps.py"]
DISPATCH["app/services/dispatch_engine.py"]
FAIRNESS["app/services/fairness_engine.py"]
DIFFICULTY["app/services/difficulty_engine.py"]
PAY["app/services/pay_engine.py"]
AUDIT["backend/app/services/audit_service.py"]
ML["backend/app/services/ml_service.py"]
EXTERNAL["backend/app/services/external_apis.py"]
DEPS --> DISPATCH
DISPATCH --> FAIRNESS
DISPATCH --> DIFFICULTY
DISPATCH --> PAY
DISPATCH --> AUDIT
DISPATCH --> ML
DISPATCH --> EXTERNAL
```

**Diagram sources**
- [deps.py](file://app/api/deps.py#L15-L46)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L172)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L131)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L145)
- [pay_engine.py](file://app/services/pay_engine.py#L112-L183)
- [audit_service.py](file://backend/app/services/audit_service.py#L16-L101)
- [ml_service.py](file://backend/app/services/ml_service.py#L27-L83)
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L190)

**Section sources**
- [deps.py](file://app/api/deps.py#L15-L46)

## Performance Considerations
- Dispatch Engine: The assignment solver uses a greedy approach on a precomputed cost matrix. For large-scale deployments, consider optimizing the cost computation and switching to a more sophisticated solver.
- Fairness Engine: Caching recent assignments and team averages can reduce repeated database queries.
- Difficulty Engine: Precompute factor scores where possible and avoid redundant calculations.
- Pay Engine: Batch operations for multiple assignments to minimize database round-trips.
- ML Service: Persist models and reuse explainers; schedule periodic retraining based on data volume and staleness thresholds.
- External API Service: Use connection pooling and circuit breakers; cache frequently requested route info.

## Troubleshooting Guide
Common issues and resolutions:
- No available drivers: The dispatch engine returns an empty assignments list with an appropriate optimization summary. Verify driver availability and status.
- Missing API keys: External API service falls back to default factors; configure keys to enable accurate routing and weather data.
- Model not trained: ML service returns default predictions and logs warnings; trigger training with sufficient historical data.
- Pay calculation errors: Validate assignment existence and ensure required fields are present; check fairness calculation outcomes.
- Audit logging failures: Confirm database connectivity and permissions; review logs for detailed error messages.

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L129-L145)
- [external_apis.py](file://backend/app/services/external_apis.py#L33-L71)
- [ml_service.py](file://backend/app/services/ml_service.py#L57-L82)
- [pay_engine.py](file://app/services/pay_engine.py#L195-L197)
- [audit_service.py](file://backend/app/services/audit_service.py#L63-L64)

## Conclusion
The OmniFair AI service layer implements a fairness-first, explainable dispatch and pay optimization system. Through modular services, dependency injection, and robust error handling, it enables scalable, transparent operations. The documented interfaces, validation patterns, and inter-service communication provide a solid foundation for extension and maintenance.