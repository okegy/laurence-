# Delivery Management Endpoints

<cite>
**Referenced Files in This Document**
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py)
- [delivery.py](file://backend/app/models/delivery.py)
- [delivery.py](file://backend/app/schemas/delivery.py)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py)
- [dispatch_engine.py](file://app/services/dispatch_engine.py)
- [ml_service.py](file://backend/app/services/ml_service.py)
- [assignments.py](file://app/api/v1/endpoints/assignments.py)
- [assignment.py](file://app/schemas/assignment.py)
- [assignment.py](file://app/models/assignment.py)
- [crud_delivery.py](file://app/crud/crud_delivery.py)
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
This document provides comprehensive API documentation for delivery management endpoints. It covers the create delivery endpoint, assignment explanation capabilities, delivery status updates, bulk operations, and filtering options. The documentation includes request/response schemas, validation rules, error handling, and practical examples of complex delivery scenarios.

## Project Structure
The delivery management system is organized around FastAPI routers and SQLAlchemy models with supporting services for dispatch optimization, ML explanations, and CRUD operations.

```mermaid
graph TB
subgraph "API Layer"
DAPI["Deliveries API<br/>/api/v1/deliveries"]
AAPI["Assignments API<br/>/api/v1/assignments"]
DPAPI["Dispatch API<br/>/api/v1/dispatch"]
end
subgraph "Services"
DE["Dispatch Engine"]
ML["ML Service<br/>SHAP Explanations"]
FE["Fairness Engine"]
end
subgraph "Data Layer"
DM["Delivery Model"]
AM["Assignment Model"]
DC["Delivery CRUD"]
end
DAPI --> DE
DAPI --> ML
DAPI --> FE
DAPI --> DC
AAPI --> DE
AAPI --> FE
DPAPI --> DE
DPAPI --> ML
```

**Diagram sources**
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L26-L105)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L20-L138)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L491-L524)

**Section sources**
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L26-L105)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L20-L138)

## Core Components
The delivery management system consists of three primary components:

### Delivery Endpoints
- Create delivery with route information and ML predictions
- List deliveries with filtering options
- Get individual delivery details
- Assign delivery to drivers with fairness considerations
- Update delivery status with audit logging
- Explain assignment decisions with SHAP-based reasoning

### Dispatch Endpoints  
- Single delivery assignment preview
- Batch dispatch optimization
- Available drivers listing
- Pending deliveries filtering
- Optimization settings retrieval

### Assignment Endpoints
- Create manual assignments
- Driver-specific assignment queries
- Assignment acceptance and completion workflows

**Section sources**
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L27-L323)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L350)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L24-L159)

## Architecture Overview
The system implements a layered architecture with clear separation between API endpoints, business logic, and data persistence.

```mermaid
sequenceDiagram
participant Client as "Client Application"
participant DeliveryAPI as "Delivery API"
participant DispatchEngine as "Dispatch Engine"
participant MLService as "ML Service"
participant FairnessEngine as "Fairness Engine"
participant Database as "Database"
Client->>DeliveryAPI : POST /api/v1/deliveries/
DeliveryAPI->>DispatchEngine : Calculate difficulty
DispatchEngine->>FairnessEngine : Evaluate fairness
DispatchEngine->>MLService : Generate SHAP explanation
MLService-->>DispatchEngine : SHAP values & explanation
DispatchEngine-->>DeliveryAPI : Assignment candidates
DeliveryAPI->>Database : Store delivery with explanations
DeliveryAPI-->>Client : DeliveryResponse with ML prediction
Note over Client,Database : Delivery created with SHAP-based reasoning
```

**Diagram sources**
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L29-L105)
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L279-L311)
- [ml_service.py](file://backend/app/services/ml_service.py#L45-L78)

## Detailed Component Analysis

### Create Delivery Endpoint
The create delivery endpoint handles new delivery requests with comprehensive validation and automatic processing.

#### Request Schema
```mermaid
classDiagram
class DeliveryCreate {
+string pickup_address
+float pickup_latitude
+float pickup_longitude
+string delivery_address
+float delivery_latitude
+float delivery_longitude
+float package_weight
+float estimated_distance
+int estimated_duration
+string customer_name
+string customer_phone
+dict package_dimensions
+float package_value
+string special_instructions
+datetime delivery_window_start
+datetime delivery_window_end
+enum priority
+int pickup_floor
+int delivery_floor
+bool has_elevator_pickup
+bool has_elevator_delivery
}
class DeliveryResponse {
+int id
+string status
+string explanation
+dict shap_explanation
+float final_difficulty_score
+float ml_effort_prediction
+float ml_confidence
+float base_pay
+float total_pay
+datetime created_at
+datetime updated_at
}
DeliveryCreate --> DeliveryResponse : "creates"
```

**Diagram sources**
- [delivery.py](file://backend/app/schemas/delivery.py#L29-L41)
- [delivery.py](file://backend/app/schemas/delivery.py#L54-L58)

#### Processing Workflow
```mermaid
flowchart TD
Start([Create Delivery Request]) --> ValidateInput["Validate Required Fields"]
ValidateInput --> InputValid{"All Required Fields Present?"}
InputValid --> |No| Return400["Return 400 Bad Request"]
InputValid --> |Yes| GetRouteInfo["Fetch Route Information"]
GetRouteInfo --> CalculateDifficulty["Calculate Delivery Difficulty"]
CalculateDifficulty --> GenerateMLPrediction["Generate ML Prediction"]
GenerateMLPrediction --> CreateDeliveryRecord["Create Delivery Record"]
CreateDeliveryRecord --> CalculatePay["Calculate Base Pay"]
CalculatePay --> StoreDelivery["Store in Database"]
StoreDelivery --> ReturnSuccess["Return DeliveryResponse"]
Return400 --> End([End])
ReturnSuccess --> End
```

**Diagram sources**
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L29-L105)

#### Validation Rules
- Required fields: pickup_address, pickup_latitude, pickup_longitude, delivery_address, delivery_latitude, delivery_longitude, package_weight, estimated_distance, estimated_duration, customer_name, customer_phone
- Coordinate validation: latitude (-90 to 90), longitude (-180 to 180)
- Weight validation: positive float values
- Distance validation: positive float values
- Duration validation: positive integer values

#### Error Handling
- 400 Bad Request: Invalid coordinates, missing required fields, negative values
- 500 Internal Server Error: Database connection failures, ML service unavailability
- Background processing: Auto-assignment scheduling with error logging

**Section sources**
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L29-L105)
- [delivery.py](file://backend/app/schemas/delivery.py#L29-L41)

### Explain Assignment Endpoint
The explain assignment endpoint provides SHAP-based reasoning for driver assignments.

#### Endpoint Definition
- **Method**: GET
- **Path**: `/api/v1/deliveries/{delivery_id}/explanation`
- **Response**: Comprehensive explanation object with ML insights

#### Explanation Schema
```mermaid
classDiagram
class ExplanationResponse {
+int delivery_id
+DifficultyAnalysis difficulty_analysis
+PayBreakdown pay_breakdown
+MLPrediction ml_prediction
+DriverFairness driver_fairness
}
class DifficultyAnalysis {
+float base_difficulty
+dict factors
}
class PayBreakdown {
+float base_pay
+float difficulty_bonus
+float fairness_adjustment
+float total_pay
}
class MLPrediction {
+float effort_prediction
+float confidence
+SHAPExplanation explanation
}
class SHAPExplanation {
+string explanation
+list top_features
+float base_value
}
ExplanationResponse --> DifficultyAnalysis
ExplanationResponse --> PayBreakdown
ExplanationResponse --> MLPrediction
MLPrediction --> SHAPExplanation
```

**Diagram sources**
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L270-L322)
- [ml_service.py](file://backend/app/services/ml_service.py#L267-L302)

#### SHAP-Based Reasoning Features
The ML service generates explanations using SHAP (SHapley Additive exPlanations):

1. **Feature Contributions**: Top contributing factors to delivery effort
2. **Impact Analysis**: Whether features increase or decrease effort
3. **Confidence Metrics**: Prediction reliability scores
4. **Human-Readable Explanations**: Natural language summaries

**Section sources**
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L270-L322)
- [ml_service.py](file://backend/app/services/ml_service.py#L267-L302)

### Delivery Status Update Endpoints
Multiple endpoints handle delivery lifecycle management:

#### Single Delivery Update
- **Endpoint**: PUT `/api/v1/deliveries/{delivery_id}/status`
- **Purpose**: Update delivery status with automatic timestamp management
- **Supported Statuses**: PENDING, ASSIGNED, IN_PROGRESS, COMPLETED, CANCELLED

#### Bulk Operations
- **Pending Deliveries**: GET `/api/v1/dispatch/pending-deliveries`
- **Available Drivers**: GET `/api/v1/dispatch/available-drivers`
- **Batch Dispatch**: POST `/api/v1/dispatch/batch`

#### Status Transition Logic
```mermaid
stateDiagram-v2
[*] --> PENDING
PENDING --> ASSIGNED : Driver Assigned
ASSIGNED --> IN_PROGRESS : Driver Accepted
IN_PROGRESS --> COMPLETED : Delivery Finished
PENDING --> CANCELLED : Cancelled
ASSIGNED --> CANCELLED : Cancelled
IN_PROGRESS --> CANCELLED : Cancelled
COMPLETED --> [*]
CANCELLED --> [*]
note right of IN_PROGRESS
Automatic timestamps :
picked_up_at set
end note
note right of COMPLETED
Automatic timestamps :
delivered_at set
Driver workload adjusted
end note
```

**Diagram sources**
- [delivery.py](file://backend/app/models/delivery.py#L11-L17)
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L225-L268)

**Section sources**
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L225-L268)
- [delivery.py](file://backend/app/models/delivery.py#L11-L17)

### Dispatch and Assignment Endpoints
The system provides comprehensive dispatch capabilities:

#### Single Delivery Assignment
- **Endpoint**: POST `/api/v1/deliveries/{delivery_id}/assign`
- **Features**: Fairness-aware driver selection, real-time availability checking
- **Response**: AssignmentResult with explanation and alternative options

#### Batch Operations
- **Endpoint**: POST `/api/v1/dispatch/batch`
- **Filters**: Priority-based filtering, delivery limits
- **Preview Mode**: Non-destructive optimization simulation

#### Assignment Management
- **Manual Creation**: POST `/api/v1/assignments/`
- **Driver Queries**: GET `/api/v1/assignments/driver/{driver_id}`
- **Accept/Complete**: PUT `/api/v1/assignments/{assignment_id}/accept` and `/api/v1/assignments/{assignment_id}/complete`

**Section sources**
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L350)
- [assignments.py](file://app/api/v1/endpoints/assignments.py#L24-L159)

## Dependency Analysis
The system exhibits clear dependency relationships between components:

```mermaid
graph TB
subgraph "External Dependencies"
ExtAPI["External Route API"]
MLModel["ML Prediction Model"]
SHAPExplainer["SHAP Explainer"]
end
subgraph "Internal Services"
FairnessEngine["Fairness Engine"]
DispatchEngine["Dispatch Engine"]
AuditService["Audit Service"]
end
subgraph "Data Access"
DeliveryCRUD["Delivery CRUD"]
AssignmentCRUD["Assignment CRUD"]
DriverCRUD["Driver CRUD"]
end
DeliveryCRUD --> FairnessEngine
DeliveryCRUD --> DispatchEngine
DeliveryCRUD --> AuditService
DispatchEngine --> SHAPExplainer
DispatchEngine --> MLModel
FairnessEngine --> DriverCRUD
AssignmentCRUD --> DispatchEngine
DeliveryCRUD --> ExtAPI
```

**Diagram sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L491-L524)
- [ml_service.py](file://backend/app/services/ml_service.py#L267-L302)
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L37-L44)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L491-L524)
- [ml_service.py](file://backend/app/services/ml_service.py#L267-L302)

## Performance Considerations
The system implements several performance optimization strategies:

### Caching Strategies
- **Driver Availability**: Real-time availability checks with caching
- **Route Information**: External API responses cached for reuse
- **ML Predictions**: Model predictions cached when possible

### Scalability Features
- **Background Processing**: Auto-assignment runs asynchronously
- **Batch Operations**: Efficient processing of multiple deliveries
- **Lazy Loading**: Related objects loaded only when accessed

### Resource Management
- **Connection Pooling**: Database connections managed efficiently
- **Memory Optimization**: Large result sets paginated
- **Timeout Handling**: External API calls with appropriate timeouts

## Troubleshooting Guide

### Common Error Scenarios

#### Invalid Address Coordinates
**Symptoms**: 400 Bad Request with coordinate validation errors
**Causes**: Latitude outside (-90, 90), longitude outside (-180, 180)
**Resolution**: Verify coordinate precision and range

#### Missing Required Fields
**Symptoms**: 400 Bad Request for incomplete delivery requests
**Causes**: Missing pickup/delivery address or contact information
**Resolution**: Ensure all mandatory fields are provided

#### ML Service Unavailable
**Symptoms**: Default predictions with warning messages
**Causes**: Model not loaded or training incomplete
**Resolution**: Check model deployment status

#### Driver Assignment Failures
**Symptoms**: 400 Bad Request for unavailable drivers
**Causes**: No drivers meet assignment criteria
**Resolution**: Review driver availability and constraints

### Debug Information
The system provides comprehensive logging for troubleshooting:

- **Audit Trail**: Complete history of delivery operations
- **Error Logs**: Detailed error messages with stack traces
- **Performance Metrics**: Timing information for slow operations
- **ML Explanations**: SHAP feature contributions for prediction analysis

**Section sources**
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L141-L145)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L189-L222)

## Conclusion
The delivery management system provides a comprehensive API for modern logistics operations. Its key strengths include:

- **Automated Decision Making**: SHAP-based explanations for all assignments
- **Real-time Processing**: Live route calculations and driver availability
- **Fairness Awareness**: Balanced workload distribution across drivers
- **Extensible Design**: Modular architecture supporting future enhancements

The system successfully balances automation with transparency, providing clear explanations for all algorithmic decisions while maintaining high performance and reliability.