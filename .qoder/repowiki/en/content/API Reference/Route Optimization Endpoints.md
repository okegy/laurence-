# Route Optimization Endpoints

<cite>
**Referenced Files in This Document**
- [routes.py](file://backend/app/api/v1/endpoints/routes.py)
- [route.py](file://backend/app/schemas/route.py)
- [route_model.py](file://backend/app/models/route.py)
- [delivery_model.py](file://backend/app/models/delivery.py)
- [driver_model.py](file://backend/app/models/driver.py)
- [delivery_schemas.py](file://backend/app/schemas/delivery.py)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py)
- [ml_service.py](file://backend/app/services/ml_service.py)
- [external_apis.py](file://backend/app/services/external_apis.py)
- [config.py](file://backend/app/core/config.py)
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
This document provides comprehensive API documentation for route optimization endpoints focused on multi-stop delivery optimization. It covers:
- The optimize route endpoint (/api/v1/routes/optimize) with request parameters, constraints, and response schemas
- The route explanation endpoint (/api/v1/routes/explain) returning SHAP-based insights for routing decisions
- Route status tracking and lifecycle management
- Alternative route suggestions and fairness-aware assignment
- Real-time traffic integration via external APIs
- Request/response schemas for multi-stop optimization, constraint handling, and performance metrics
- Examples of complex routing scenarios with multiple stops and time constraints

## Project Structure
The route optimization functionality is implemented within the backend FastAPI application under the v1 API namespace. Key components include:
- Endpoint router for routes
- Pydantic schemas for request/response modeling
- SQLAlchemy models for persistence
- Services for fairness-aware assignment and ML explainability
- External API integrations for traffic and weather

```mermaid
graph TB
subgraph "API Layer"
RoutesEndpoint["routes.py<br/>/api/v1/routes/*"]
APIRouter["api.py<br/>include_router(routes)"]
end
subgraph "Schemas"
RouteSchema["route.py<br/>RouteOptimization, RouteResponse"]
DeliverySchema["delivery_schemas.py<br/>DeliveryResponse"]
end
subgraph "Services"
FairnessEngine["fairness_engine.py<br/>FairnessEngine"]
MLService["ml_service.py<br/>MLService"]
ExternalAPI["external_apis.py<br/>ExternalAPIService"]
end
subgraph "Models"
RouteModel["route_model.py<br/>Route, RouteStatus"]
DeliveryModel["delivery_model.py<br/>Delivery, DeliveryStatus"]
DriverModel["driver_model.py<br/>Driver"]
end
Config["config.py<br/>Settings"]
APIRouter --> RoutesEndpoint
RoutesEndpoint --> RouteSchema
RoutesEndpoint --> RouteModel
RoutesEndpoint --> FairnessEngine
RoutesEndpoint --> ExternalAPI
FairnessEngine --> DeliveryModel
FairnessEngine --> DriverModel
MLService --> DeliveryModel
ExternalAPI --> DeliveryModel
Config --> FairnessEngine
Config --> MLService
```

**Diagram sources**
- [routes.py](file://backend/app/api/v1/endpoints/routes.py#L1-L125)
- [route.py](file://backend/app/schemas/route.py#L1-L44)
- [delivery_schemas.py](file://backend/app/schemas/delivery.py#L1-L79)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L1-L312)
- [ml_service.py](file://backend/app/services/ml_service.py#L1-L360)
- [external_apis.py](file://backend/app/services/external_apis.py#L1-L234)
- [route_model.py](file://backend/app/models/route.py#L1-L64)
- [delivery_model.py](file://backend/app/models/delivery.py#L1-L88)
- [driver_model.py](file://backend/app/models/driver.py#L1-L50)
- [config.py](file://backend/app/core/config.py#L1-L63)
- [api.py](file://backend/app/api/v1/api.py#L1-L16)

**Section sources**
- [routes.py](file://backend/app/api/v1/endpoints/routes.py#L1-L125)
- [api.py](file://backend/app/api/v1/api.py#L1-L16)

## Core Components
This section documents the primary route optimization endpoints and their schemas.

### Optimize Route Endpoint
- Path: /api/v1/routes/optimize
- Method: POST
- Purpose: Optimize multi-stop routes for pending deliveries using fairness-aware clustering and assignment
- Authentication: Requires dispatcher role
- Request Body Schema: RouteOptimization
  - delivery_ids: Optional[List[int]] — If omitted, optimizes up to a limit of pending deliveries
  - max_deliveries_per_route: Optional[int] — Default 10
  - prioritize_fairness: bool — Default True
- Response: List[RouteResponse]
  - Includes route metadata, metrics, financial breakdown, and explanations

Key behaviors:
- Retrieves pending deliveries (optionally filtered by delivery_ids) and available drivers
- Groups deliveries into clusters based on geographic proximity
- Creates planned routes with calculated metrics (distance, difficulty, fairness, pay)
- Generates human-readable explanations for assignment fairness and route justification
- Updates driver workload scores and persists route records

**Section sources**
- [routes.py](file://backend/app/api/v1/endpoints/routes.py#L19-L125)
- [route.py](file://backend/app/schemas/route.py#L10-L14)

### Route Listing and Retrieval
- GET /api/v1/routes/
  - Query parameters: status, driver_id, limit, offset
  - Response: List[RouteResponse]
- GET /api/v1/routes/{route_id}
  - Response: RouteResponse

These endpoints support route discovery and inspection with optional filtering.

**Section sources**
- [routes.py](file://backend/app/api/v1/endpoints/routes.py#L126-L164)

### Route Status Management
- PUT /api/v1/routes/{route_id}/status
- Request Body: {"status": string}
- Supported statuses: PLANNED, ACTIVE, COMPLETED, CANCELLED
- Behavior:
  - Sets timestamps for start/completion
  - Adjusts driver workload upon completion

**Section sources**
- [routes.py](file://backend/app/api/v1/endpoints/routes.py#L165-L205)
- [route_model.py](file://backend/app/models/route.py#L12-L17)

### Route Explanation Endpoint
- GET /api/v1/routes/{route_id}/explanation
- Response includes:
  - Optimization summary (algorithm, total deliveries, total distance, average difficulty, fairness score)
  - Assignment explanation and fairness justification
  - Pay breakdown (base pay, bonuses, total pay)
  - Per-delivery details (id, address, difficulty, pay)

Note: The explanation fields are precomputed during route creation and stored in the Route entity.

**Section sources**
- [routes.py](file://backend/app/api/v1/endpoints/routes.py#L207-L250)

### Request and Response Schemas

#### RouteOptimization (Request)
- delivery_ids: Optional[List[int]]
- max_deliveries_per_route: Optional[int] = 10
- prioritize_fairness: bool = True

#### RouteResponse (Response)
- id: int
- driver_id: int
- name: Optional[str]
- status: RouteStatus
- total_distance: Optional[float]
- estimated_duration: Optional[int]
- total_deliveries: int
- average_difficulty: Optional[float]
- workload_score: Optional[float]
- fairness_score: Optional[float]
- optimization_algorithm: Optional[str]
- optimization_parameters: Optional[Dict[str, Any]]
- alternative_assignments: Optional[Dict[str, Any]]
- total_base_pay: Optional[float]
- total_bonuses: Optional[float]
- total_pay: Optional[float]
- assignment_explanation: Optional[str]
- fairness_justification: Optional[str]
- created_at: datetime
- started_at: Optional[datetime]
- completed_at: Optional[datetime]

**Section sources**
- [route.py](file://backend/app/schemas/route.py#L10-L44)

## Architecture Overview
The route optimization pipeline integrates several services and models to produce fair, efficient routes with explainability and real-time data.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes.py"
participant Fairness as "fairness_engine.py"
participant Ext as "external_apis.py"
participant DB as "SQLAlchemy Models"
Client->>API : POST /api/v1/routes/optimize
API->>DB : Query pending deliveries and available drivers
API->>Ext : Fetch traffic/weather factors (optional)
API->>Fairness : Calculate difficulty and fairness metrics
Fairness-->>API : Driver fairness metrics, difficulty scores
API->>DB : Create Route and Delivery records with explanations
API-->>Client : List[RouteResponse]
Client->>API : GET /api/v1/routes/{route_id}/explanation
API->>DB : Load Route and Deliveries
API-->>Client : Explanation payload with SHAP-style insights
```

**Diagram sources**
- [routes.py](file://backend/app/api/v1/endpoints/routes.py#L19-L125)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L38-L312)
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L234)
- [route_model.py](file://backend/app/models/route.py#L18-L64)
- [delivery_model.py](file://backend/app/models/delivery.py#L25-L88)

## Detailed Component Analysis

### Route Optimization Workflow
The optimize endpoint orchestrates clustering, assignment, and explanation generation.

```mermaid
flowchart TD
Start(["POST /api/v1/routes/optimize"]) --> LoadDeliveries["Load pending deliveries<br/>Optionally filter by ids"]
LoadDeliveries --> LoadDrivers["Load available drivers"]
LoadDrivers --> Cluster["Cluster deliveries by geography"]
Cluster --> ForEachDriver{"For each driver-cluster"}
ForEachDriver --> |Has deliveries| CreateRoute["Create Route record<br/>Set status PLANNED"]
CreateRoute --> Metrics["Compute metrics:<br/>distance, difficulty, fairness, pay"]
Metrics --> Explain["Generate explanations:<br/>assignment + fairness"]
Explain --> Persist["Persist Route and update Deliveries"]
ForEachDriver --> |No deliveries| Next["Skip driver"]
Persist --> Done(["Return List[RouteResponse]"])
Next --> Done
```

**Diagram sources**
- [routes.py](file://backend/app/api/v1/endpoints/routes.py#L19-L125)

**Section sources**
- [routes.py](file://backend/app/api/v1/endpoints/routes.py#L19-L125)

### Fairness-Aware Assignment and Pay Calculation
The fairness engine computes driver metrics, evaluates assignment scores, and calculates fair pay with difficulty and fairness adjustments.

```mermaid
classDiagram
class FairnessEngine {
+calculate_delivery_difficulty(delivery, traffic_factor, weather_factor) float
+get_driver_fairness_metrics(driver) FairnessMetrics
+assign_delivery_fairly(delivery, drivers, traffic_factor, weather_factor) AssignmentResult
+calculate_fair_pay(delivery, driver, difficulty, metrics) float
}
class FairnessMetrics {
+float workload_score
+float difficulty_average
+float pay_per_hour
+int recent_assignments
+float fairness_adjustment
+string explanation
}
class AssignmentResult {
+int driver_id
+int delivery_id
+float fairness_score
+float pay_amount
+string explanation
+Dict[] alternative_options
}
FairnessEngine --> FairnessMetrics : "returns"
FairnessEngine --> AssignmentResult : "returns"
```

**Diagram sources**
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L18-L312)

**Section sources**
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L38-L312)

### SHAP-Based Insights for Routing Decisions
While the route explanation endpoint returns a human-readable explanation, the ML service provides SHAP-based feature contributions for effort predictions. These insights can be integrated into route explanations.

```mermaid
sequenceDiagram
participant API as "routes.py"
participant ML as "ml_service.py"
participant Delivery as "delivery_model.py"
API->>ML : predict_delivery_effort(delivery, driver, traffic_factor, weather_factor)
ML->>ML : Prepare features and scale
ML->>ML : Model prediction
ML->>ML : SHAP explainer
ML-->>API : (effort, confidence, shap_explanation)
API->>Delivery : Store shap_explanation (if used)
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L45-L83)
- [delivery_model.py](file://backend/app/models/delivery.py#L72-L76)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L267-L309)

### Real-Time Traffic Integration
External APIs provide traffic and weather factors used to adjust delivery difficulty and route estimates.

```mermaid
sequenceDiagram
participant API as "routes.py"
participant Ext as "external_apis.py"
participant Config as "config.py"
API->>Ext : get_traffic_factor(pickup_lat, pickup_lng, delivery_lat, delivery_lng)
Ext->>Config : Read HERE API key
Ext-->>API : traffic_factor
API->>Ext : get_weather_factor(lat, lng)
Ext->>Config : Read OpenWeather API key
Ext-->>API : weather_factor
```

**Diagram sources**
- [external_apis.py](file://backend/app/services/external_apis.py#L22-L134)
- [config.py](file://backend/app/core/config.py#L35-L38)

**Section sources**
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L234)
- [config.py](file://backend/app/core/config.py#L35-L38)

### Route Status Tracking
Routes progress through PLANNED → ACTIVE → COMPLETED with timestamp updates and driver workload adjustments.

```mermaid
stateDiagram-v2
[*] --> PLANNED
PLANNED --> ACTIVE : "status set to ACTIVE"
ACTIVE --> COMPLETED : "status set to COMPLETED"
PLANNED --> CANCELLED : "status set to CANCELLED"
ACTIVE --> PLANNED : "status reset to PLANNED"
COMPLETED --> [*]
CANCELLED --> [*]
```

**Diagram sources**
- [route_model.py](file://backend/app/models/route.py#L12-L17)
- [routes.py](file://backend/app/api/v1/endpoints/routes.py#L165-L205)

**Section sources**
- [routes.py](file://backend/app/api/v1/endpoints/routes.py#L165-L205)
- [route_model.py](file://backend/app/models/route.py#L12-L17)

### Alternative Route Suggestions
The fairness engine generates alternative driver options for transparency, which can be included in route explanations or returned via the explanation endpoint.

```mermaid
flowchart TD
A["Evaluate drivers for a delivery"] --> B["Compute efficiency and fairness scores"]
B --> C["Rank drivers by combined score"]
C --> D["Select best driver"]
D --> E["Record alternatives:<br/>driver_id, score, reason"]
```

**Diagram sources**
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L144-L236)

**Section sources**
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L144-L236)

## Dependency Analysis
The route optimization system exhibits clear separation of concerns:
- API endpoints depend on services for business logic
- Services depend on models for persistence and on configuration for parameters
- External APIs are optional and configurable

```mermaid
graph TB
RoutesEndpoint["routes.py"] --> FairnessEngine["fairness_engine.py"]
RoutesEndpoint --> ExternalAPI["external_apis.py"]
RoutesEndpoint --> RouteSchema["route.py"]
RoutesEndpoint --> RouteModel["route_model.py"]
FairnessEngine --> DeliveryModel["delivery_model.py"]
FairnessEngine --> DriverModel["driver_model.py"]
FairnessEngine --> Config["config.py"]
ExternalAPI --> Config
```

**Diagram sources**
- [routes.py](file://backend/app/api/v1/endpoints/routes.py#L1-L125)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L1-L312)
- [external_apis.py](file://backend/app/services/external_apis.py#L1-L234)
- [route.py](file://backend/app/schemas/route.py#L1-L44)
- [route_model.py](file://backend/app/models/route.py#L1-L64)
- [delivery_model.py](file://backend/app/models/delivery.py#L1-L88)
- [driver_model.py](file://backend/app/models/driver.py#L1-L50)
- [config.py](file://backend/app/core/config.py#L1-L63)

**Section sources**
- [routes.py](file://backend/app/api/v1/endpoints/routes.py#L1-L125)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L1-L312)
- [external_apis.py](file://backend/app/services/external_apis.py#L1-L234)
- [route.py](file://backend/app/schemas/route.py#L1-L44)
- [route_model.py](file://backend/app/models/route.py#L1-L64)
- [delivery_model.py](file://backend/app/models/delivery.py#L1-L88)
- [driver_model.py](file://backend/app/models/driver.py#L1-L50)
- [config.py](file://backend/app/core/config.py#L1-L63)

## Performance Considerations
- Delivery limiting: Pending deliveries are limited during optimization to prevent long-running operations
- Clustering: Geographic clustering reduces computational complexity for multi-stop routing
- Async external APIs: Traffic and weather calls are asynchronous to minimize latency
- Model caching: ML model is persisted and reloaded to avoid frequent retraining
- Fairness metrics: Recent history queries are capped to maintain responsiveness

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- No pending deliveries found: Ensure there are deliveries with status PENDING and optionally provide valid delivery_ids
- No available drivers found: Verify driver availability and ensure drivers are marked as available
- Missing external API keys: Configure HERE_API_KEY and OPENWEATHER_API_KEY in environment settings
- Model not trained: Allow sufficient training samples or rely on default predictions until model is ready
- Route not found: Confirm route_id exists and is accessible to the requesting user

**Section sources**
- [routes.py](file://backend/app/api/v1/endpoints/routes.py#L37-L50)
- [external_apis.py](file://backend/app/services/external_apis.py#L33-L35)
- [ml_service.py](file://backend/app/services/ml_service.py#L84-L101)

## Conclusion
The route optimization endpoints provide a robust, fairness-aware solution for multi-stop delivery routing. They integrate real-time traffic and weather data, offer explainability through SHAP-based insights, track route lifecycles, and support alternative route suggestions. The modular design enables extensibility for additional constraints, metrics, and external integrations.