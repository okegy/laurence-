# Difficulty Engine

<cite>
**Referenced Files in This Document**
- [difficulty_engine.py](file://app/services/difficulty_engine.py)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py)
- [delivery.py](file://app/models/delivery.py)
- [schemas/delivery.py](file://app/schemas/delivery.py)
- [crud_delivery.py](file://app/crud/crud_delivery.py)
- [assignment.py](file://app/models/assignment.py)
- [schemas/assignment.py](file://app/schemas/assignment.py)
- [dispatch_engine.py](file://app/services/dispatch_engine.py)
- [external_apis.py](file://backend/app/services/external_apis.py)
- [config.py](file://app/core/config.py)
- [.env.example](file://.env.example)
- [.env](file://.env)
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
10. [Appendices](#appendices)

## Introduction
This document describes the difficulty engine responsible for computing multi-factor difficulty scores for delivery assignments. It explains how the engine integrates with external APIs for traffic and weather conditions, how difficulty is calculated from package attributes, distance, accessibility, and time-of-day constraints, and how results are persisted and exposed via APIs. It also covers real-time evaluation endpoints, batch processing capabilities, error handling, fallback mechanisms, rate limiting considerations, caching strategies, and performance optimizations for concurrent difficulty computations.

## Project Structure
The difficulty engine spans several modules:
- Services: difficulty scoring logic and external API integration
- API: endpoints to evaluate difficulty and expose enumerations
- Models and Schemas: persistence and request/response structures
- Dispatch: integration with assignment creation and pay calculation
- Tests: unit tests validating scoring behavior

```mermaid
graph TB
subgraph "Services"
DE["DifficultyEngine<br/>(scoring)"]
EA["ExternalAPIService<br/>(traffic/weather)"]
end
subgraph "API"
EP["/difficulty endpoints"]
end
subgraph "Domain Models"
DM_D["Delivery"]
DM_A["Assignment"]
end
subgraph "Dispatch"
DIS["DispatchEngine"]
end
EP --> DE
EP --> EA
DIS --> DE
DE --> DM_D
DIS --> DM_A
```

**Diagram sources**
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L234)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L1-L138)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [assignment.py](file://app/models/assignment.py#L25-L63)

**Section sources**
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L1-L138)
- [external_apis.py](file://backend/app/services/external_apis.py#L1-L234)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [assignment.py](file://app/models/assignment.py#L25-L63)

## Core Components
- DifficultyEngine: Computes a normalized difficulty score (0.0–1.0) and assigns a difficulty level (L1–L4) based on package weight/dimensions/value, distance/duration, accessibility (floors/elevators), traffic, weather, and time-of-day factors.
- ExternalAPIService: Integrates with HERE Maps for traffic and OpenWeather for weather to produce traffic and weather factors used by the difficulty engine.
- API endpoints: Expose evaluation of difficulty for raw factors and for existing deliveries, plus enumerations for traffic levels and weather conditions.
- DispatchEngine: Uses difficulty scores during assignment optimization and pay calculation.
- Persistence: Delivery and Assignment models store difficulty metrics and related pay/bonus fields.

Key data models:
- DifficultyFactors: Input factors for scoring
- DifficultyResult: Output with score, level, factor breakdown, and explanation
- TrafficLevel and WeatherCondition: Enumerations for external conditions
- Delivery: Contains package, distance, duration, and accessibility fields
- Assignment: Stores difficulty_score, difficulty_level, and pay-related fields

**Section sources**
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L40-L146)
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L234)
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L19-L138)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [assignment.py](file://app/models/assignment.py#L25-L63)

## Architecture Overview
The difficulty engine is invoked either directly via API endpoints or indirectly by the dispatch engine. External API calls are optional and fall back gracefully when API keys are missing or calls fail.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI /difficulty"
participant Engine as "DifficultyEngine"
participant Ext as "ExternalAPIService"
participant DB as "Database"
Client->>API : POST /evaluate or POST /evaluate-delivery/{id}
API->>Ext : Optional traffic/weather fetch (async)
Ext-->>API : traffic_factor, weather_factor
API->>Engine : calculate_difficulty(factors)
Engine-->>API : DifficultyResult
API-->>Client : {difficulty_score, level, breakdown, explanation}
Note over API,DB : Assignment persistence handled elsewhere
```

**Diagram sources**
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L19-L62)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L98-L146)
- [external_apis.py](file://backend/app/services/external_apis.py#L22-L190)

## Detailed Component Analysis

### DifficultyEngine
Responsibilities:
- Accepts DifficultyFactors and computes a weighted score across six categories
- Normalizes scores to [0.0, 1.0] and maps to difficulty levels
- Produces a human-readable explanation summarizing contributing factors

Scoring methodology:
- Package: weight, size, and value with emphasis on weight
- Distance: distance and estimated duration with efficiency checks
- Accessibility: floors and elevator availability
- Traffic: TrafficLevel mapping to normalized difficulty
- Weather: WeatherCondition mapping to normalized difficulty
- Timing: rush hour, night delivery, weekend adjustments

```mermaid
flowchart TD
Start(["Evaluate Factors"]) --> P["Package Score"]
Start --> D["Distance Score"]
Start --> Acc["Accessibility Score"]
Start --> T["Traffic Score"]
Start --> W["Weather Score"]
Start --> Ti["Timing Score"]
P --> Mix["Weighted Sum"]
D --> Mix
Acc --> Mix
T --> Mix
W --> Mix
Ti --> Mix
Mix --> Norm["Clip to [0,1]"]
Norm --> Level["Map to L1–L4"]
Level --> Out["DifficultyResult"]
```

**Diagram sources**
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L98-L146)

**Section sources**
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)

### External API Integration (Traffic and Weather)
ExternalAPIService provides:
- get_traffic_factor: Calls HERE Maps routing API to compute a traffic factor relative to base duration
- get_weather_factor: Calls OpenWeather current weather API to derive a weather factor based on precipitation, wind, temperature, and visibility
- get_route_info: Concurrently fetches traffic and weather and returns distance, durations, and human-readable conditions

Fallback behavior:
- If API keys are missing, returns default factor 1.0
- On exceptions or invalid responses, logs warnings/errors and returns defaults

```mermaid
sequenceDiagram
participant Caller as "Caller"
participant Ext as "ExternalAPIService"
participant HERE as "HERE Maps API"
participant OW as "OpenWeather API"
Caller->>Ext : get_route_info(pickup_lat, pickup_lng, delivery_lat, delivery_lng)
par Concurrent calls
Ext->>HERE : GET routes (async)
Ext->>OW : GET weather (async)
end
HERE-->>Ext : traffic summary
OW-->>Ext : weather data
Ext-->>Caller : {distance, base_duration, estimated_duration, traffic_factor, weather_factor, conditions}
```

**Diagram sources**
- [external_apis.py](file://backend/app/services/external_apis.py#L136-L190)

**Section sources**
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L234)
- [config.py](file://app/core/config.py#L1-L55)
- [.env.example](file://.env.example#L1-L11)

### API Endpoints for Difficulty Evaluation
Endpoints:
- POST /difficulty/evaluate: Evaluates difficulty from provided DifficultyFactors
- POST /difficulty/evaluate-delivery/{id}: Evaluates difficulty for an existing delivery with optional external conditions
- GET /difficulty/levels: Returns difficulty level definitions and factor weights
- GET /difficulty/traffic-levels and /difficulty/weather-conditions: Returns enumerations

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI Router"
participant CRUD as "CRUD Delivery"
participant Engine as "evaluate_delivery_difficulty"
participant DB as "Database"
Client->>API : POST /difficulty/evaluate-delivery/{id}?traffic_level&weather_condition...
API->>CRUD : get(db, id)
CRUD-->>API : Delivery
API->>Engine : evaluate_delivery_difficulty(delivery, kwargs)
Engine-->>API : DifficultyResult
API-->>Client : DifficultyResult
```

**Diagram sources**
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L34-L62)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L7-L27)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L354-L379)

**Section sources**
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L1-L138)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L1-L27)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L354-L379)

### Dispatch Integration and Pay Calculation
The dispatch engine:
- Calls evaluate_delivery_difficulty with current context (traffic/weather/rush hour/night/weekend)
- Incorporates difficulty into a cost matrix for assignment optimization
- Calculates base pay and final pay including traffic and weather bonuses

```mermaid
classDiagram
class DispatchEngine {
+optimize_assignments(...)
+create_assignments(...)
-_evaluate_assignment_candidate(...)
-_calculate_final_pay(...)
}
class DifficultyEngine {
+calculate_difficulty(factors)
}
class AssignmentCandidate {
+difficulty_score : float
+difficulty_level : DifficultyLevel
}
DispatchEngine --> DifficultyEngine : "evaluates"
DispatchEngine --> AssignmentCandidate : "produces"
```

**Diagram sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L258-L324)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L98-L146)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [schemas/assignment.py](file://app/schemas/assignment.py#L21-L54)

### Persistence and Real-Time Updates
- Delivery model stores package details, estimated distance/duration, and accessibility fields used by the difficulty engine.
- Assignment model persists difficulty_score, difficulty_level, and pay-related fields.
- Real-time evaluation endpoints return DifficultyResult immediately; persistence occurs when assignments are created.

```mermaid
erDiagram
DELIVERY {
int id PK
float estimated_distance
int estimated_duration
float package_weight
json package_dimensions
boolean has_elevator_pickup
boolean has_elevator_delivery
}
ASSIGNMENT {
int id PK
int driver_id FK
int delivery_id FK
float difficulty_score
enum difficulty_level
float final_pay
}
DELIVERY ||--o| ASSIGNMENT : "assigned_to"
```

**Diagram sources**
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [assignment.py](file://app/models/assignment.py#L25-L63)

**Section sources**
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [schemas/assignment.py](file://app/schemas/assignment.py#L21-L54)

### Batch Processing Capabilities
- The dispatch engine accepts lists of delivery IDs and optimizes assignments in bulk.
- External API calls are executed concurrently to minimize latency.

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L113-L172)
- [external_apis.py](file://backend/app/services/external_apis.py#L147-L152)

## Dependency Analysis
- ExternalAPIService depends on configuration settings for API keys and uses httpx.AsyncClient for asynchronous calls.
- DifficultyEngine depends on domain enums and models for input and output.
- API endpoints depend on DifficultyEngine and optionally on ExternalAPIService.
- DispatchEngine depends on DifficultyEngine and fairness/pay services.

```mermaid
graph LR
CFG["Settings (.env.example/.env)"] --> EA["ExternalAPIService"]
EA --> DE["DifficultyEngine"]
API["/difficulty endpoints"] --> DE
API --> EA
DIS["DispatchEngine"] --> DE
DIS --> PAY["Pay/Bonus Calculations"]
```

**Diagram sources**
- [config.py](file://app/core/config.py#L1-L55)
- [.env.example](file://.env.example#L1-L11)
- [.env](file://.env#L1-L21)
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L234)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)

**Section sources**
- [config.py](file://app/core/config.py#L1-L55)
- [.env.example](file://.env.example#L1-L11)
- [.env](file://.env#L1-L21)
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L234)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)

## Performance Considerations
- Concurrency: External API calls are executed concurrently to reduce latency.
- Caching: No explicit caching is implemented in the provided code; consider Redis for caching traffic/weather responses keyed by coordinates and timestamps.
- Rate limiting: External APIs impose quotas; implement client-side throttling and exponential backoff.
- Batching: Use batch endpoints and concurrent workers for high-throughput scenarios.
- CPU-bound scoring: DifficultyEngine is lightweight; keep scoring logic pure and avoid I/O inside hot loops.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing API keys: ExternalAPIService falls back to default factors and logs warnings.
- Network errors: External API calls catch exceptions and return defaults; inspect logs for error messages.
- Invalid responses: External API service validates response structure and logs warnings before returning defaults.
- Unit testing: Comprehensive tests validate scoring boundaries, factor contributions, and explanations.

**Section sources**
- [external_apis.py](file://backend/app/services/external_apis.py#L33-L71)
- [external_apis.py](file://backend/app/services/external_apis.py#L66-L134)
- [test_difficulty_engine.py](file://tests/test_difficulty_engine.py#L1-L293)

## Conclusion
The difficulty engine provides a robust, extensible framework for computing multi-factor delivery difficulty. It integrates with external traffic and weather APIs while gracefully handling failures. Its outputs feed into dispatch optimization and pay calculations, enabling fair and efficient assignment strategies. With appropriate caching and rate-limiting, it can scale to support batch and real-time workloads.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Example Workflows

#### Compute Difficulty for an Existing Delivery
- Endpoint: POST /difficulty/evaluate-delivery/{id}
- Inputs: Optional traffic_level, weather_condition, is_rush_hour, is_night_delivery, is_weekend
- Behavior: Loads Delivery, constructs DifficultyFactors, evaluates difficulty, returns DifficultyResult

**Section sources**
- [difficulty.py](file://app/api/v1/endpoints/difficulty.py#L34-L62)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L354-L379)
- [delivery.py](file://app/models/delivery.py#L24-L64)

#### Dispatch Assignments Using Difficulty Scores
- DispatchEngine calls evaluate_delivery_difficulty with current context
- Builds cost matrix incorporating difficulty, fairness, fatigue, distance, and urgency
- Creates Assignment records with difficulty_score, difficulty_level, and pay components

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L258-L324)
- [assignment.py](file://app/models/assignment.py#L25-L63)

### External API Error Handling and Fallbacks
- Missing API keys: Defaults returned, warning logged
- Exceptions: Logged, defaults returned
- Invalid responses: Warning logged, defaults returned

**Section sources**
- [external_apis.py](file://backend/app/services/external_apis.py#L33-L71)
- [external_apis.py](file://backend/app/services/external_apis.py#L66-L134)

### Configuration and Environment
- API keys: HERE_API_KEY, OPENWEATHER_API_KEY
- Database and Redis: Configured via environment variables

**Section sources**
- [.env.example](file://.env.example#L1-L11)
- [.env](file://.env#L1-L21)
- [config.py](file://app/core/config.py#L1-L55)