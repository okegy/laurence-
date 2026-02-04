# Delivery Model

<cite>
**Referenced Files in This Document**
- [delivery.py](file://app/models/delivery.py)
- [delivery.py](file://app/schemas/delivery.py)
- [crud_delivery.py](file://app/crud/crud_delivery.py)
- [deliveries.py](file://app/api/v1/endpoints/deliveries.py)
- [difficulty_engine.py](file://app/services/difficulty_engine.py)
- [assignment.py](file://app/models/assignment.py)
- [driver.py](file://app/models/driver.py)
- [base.py](file://app/db/base.py)
- [base.py](file://backend/app/db/base.py)
- [delivery.py](file://backend/app/models/delivery.py)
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
This document provides comprehensive documentation for the Delivery model in the OmniFair AI system. It explains the delivery request and package representation, including location data (pickup and delivery coordinates), package information (weight, dimensions, value), scheduling constraints (estimated distance and duration, delivery windows), status tracking (pending, assigned, in_progress, completed, cancelled), and timing information (created_at, updated_at, timestamps). It also documents the relationship with the Driver model via an optional foreign key assignment and details the difficulty scoring system that incorporates external factors such as traffic and weather. Validation rules, enum types, constraints, and practical examples for creation, status updates, and querying are included.

## Project Structure
The Delivery model is part of the application’s persistence layer and integrates with schemas, CRUD operations, API endpoints, and the difficulty engine service. The backend also contains a separate set of models and services under the `backend` directory, which mirror the main application structure.

```mermaid
graph TB
subgraph "Application Layer"
API["API Endpoints<br/>deliveries.py"]
CRUD["CRUD Layer<br/>crud_delivery.py"]
Schema["Pydantic Schemas<br/>schemas/delivery.py"]
Model["SQLAlchemy Model<br/>models/delivery.py"]
Diff["Difficulty Engine<br/>services/difficulty_engine.py"]
end
subgraph "Backend Layer"
BModel["Backend Model<br/>backend/app/models/delivery.py"]
end
API --> CRUD
CRUD --> Model
API --> Schema
Model --> Diff
BModel -. "mirrors structure" .- Model
```

**Diagram sources**
- [deliveries.py](file://app/api/v1/endpoints/deliveries.py#L1-L77)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L1-L27)
- [delivery.py](file://app/schemas/delivery.py#L1-L58)
- [delivery.py](file://app/models/delivery.py#L1-L64)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)
- [delivery.py](file://backend/app/models/delivery.py#L1-L88)

**Section sources**
- [deliveries.py](file://app/api/v1/endpoints/deliveries.py#L1-L77)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L1-L27)
- [delivery.py](file://app/schemas/delivery.py#L1-L58)
- [delivery.py](file://app/models/delivery.py#L1-L64)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)
- [base.py](file://app/db/base.py#L1-L9)
- [base.py](file://backend/app/db/base.py#L1-L12)
- [delivery.py](file://backend/app/models/delivery.py#L1-L88)

## Core Components
- Delivery SQLAlchemy model: Defines the persistent structure for delivery requests, including location data, package details, scheduling constraints, status, timestamps, and relationships to Driver and Route.
- Pydantic schemas: Define validation and serialization for delivery creation, updates, and database-backed models.
- CRUD operations: Provide retrieval and status update capabilities for deliveries.
- API endpoints: Expose delivery creation, listing, retrieval by ID, and status updates.
- Difficulty engine: Computes difficulty scores incorporating package, distance, accessibility, traffic, weather, and timing factors.

Key attributes and types:
- Location data: pickup_address, pickup_latitude/longitude, delivery_address, delivery_latitude/longitude
- Package information: package_weight, package_dimensions, package_value, special_instructions
- Constraints: estimated_distance, estimated_duration, delivery_window_start/end, priority
- Status and timing: status, created_at, updated_at
- Customer info: customer_name, customer_phone
- Relationships: driver (optional), route (optional)

Validation and constraints:
- Required fields for creation include pickup/delivery locations, package weight, estimated distance/duration, and customer contact.
- Status uses an enum with values pending, assigned, in_progress, delivered, cancelled.
- Priority uses an enum with low, normal, high, urgent.
- Timestamps are timezone-aware and auto-populated by the server.

**Section sources**
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [delivery.py](file://app/schemas/delivery.py#L6-L58)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L7-L27)
- [deliveries.py](file://app/api/v1/endpoints/deliveries.py#L23-L77)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L11-L23)

## Architecture Overview
The Delivery model participates in a broader delivery lifecycle involving Drivers, Assignments, and the Difficulty Engine. The Assignment model links Drivers to Deliveries and captures difficulty and fairness metrics used for pay computation and dispatch decisions.

```mermaid
classDiagram
class Delivery {
+int id
+string driver_id
+string route_id
+string pickup_address
+float pickup_lat
+float pickup_lng
+string delivery_address
+float delivery_lat
+float delivery_lng
+string customer_name
+string customer_phone
+float package_weight
+float package_value
+string special_instructions
+datetime requested_pickup_time
+datetime requested_delivery_time
+int estimated_duration
+enum status
+enum priority
+float base_distance
+float estimated_difficulty
+float traffic_factor
+float weather_factor
+float final_difficulty_score
+float base_pay
+float difficulty_bonus
+float fairness_adjustment
+float total_pay
+float ml_effort_prediction
+float ml_confidence
+json shap_explanation
+datetime created_at
+datetime assigned_at
+datetime picked_up_at
+datetime delivered_at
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
class Assignment {
+int id
+int driver_id
+int delivery_id
+enum status
+datetime assigned_at
+datetime accepted_at
+datetime started_at
+datetime completed_at
+float difficulty_score
+enum difficulty_level
+float fairness_score
+float base_pay
+float difficulty_bonus
+float traffic_bonus
+float weather_bonus
+float fairness_compensation
+float final_pay
+text explanation
+json reasoning_metadata
+int actual_duration
+float actual_distance
+float driver_rating
}
Delivery --> Driver : "optional foreign key"
Assignment --> Driver : "foreign key"
Assignment --> Delivery : "foreign key"
```

**Diagram sources**
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [driver.py](file://app/models/driver.py#L25-L44)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [delivery.py](file://backend/app/models/delivery.py#L25-L88)

## Detailed Component Analysis

### Delivery Model Fields and Types
- Identity and relationships:
  - id: integer primary key
  - driver_id: optional integer foreign key to Driver
  - route_id: optional integer foreign key to Route
- Location data:
  - pickup_address: string
  - pickup_lat/pickup_lng: floats
  - delivery_address: string
  - delivery_lat/delivery_lng: floats
- Package details:
  - package_weight: float (kg)
  - package_dimensions: JSON object with length/width/height
  - package_value: float (currency)
  - special_instructions: text
- Scheduling:
  - requested_pickup_time: datetime
  - requested_delivery_time: datetime
  - estimated_duration: integer (minutes)
- Status and priority:
  - status: enum (pending, assigned, in_progress, completed, cancelled)
  - priority: enum (low, normal, high, urgent)
- Difficulty and payment:
  - base_distance: float (miles)
  - estimated_difficulty: float (normalized)
  - traffic_factor/weather_factor: floats
  - final_difficulty_score: float
  - base_pay/difficulty_bonus/fairness_adjustment/total_pay: floats
  - ml_effort_prediction/ml_confidence: floats
  - shap_explanation: JSON
- Timestamps:
  - created_at, assigned_at, picked_up_at, delivered_at: datetime

Constraints and defaults:
- Many fields are required for creation; others have sensible defaults.
- Status defaults to pending; priority defaults to normal.
- Timestamps are timezone-aware and server-populated.

**Section sources**
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [delivery.py](file://backend/app/models/delivery.py#L25-L88)

### Status Tracking and Lifecycle
Status values:
- pending, assigned, in_progress, delivered, cancelled

Lifecycle transitions:
- Creation sets status to pending.
- Dispatch assigns a driver, updating status accordingly.
- Driver marks start and completion with appropriate timestamps.

```mermaid
stateDiagram-v2
[*] --> Pending
Pending --> Assigned : "driver assigned"
Assigned --> InProgress : "driver started"
InProgress --> Completed : "delivery finished"
Pending --> Cancelled : "cancellation"
Assigned --> Cancelled : "cancellation"
InProgress --> Cancelled : "cancellation"
```

**Diagram sources**
- [delivery.py](file://app/models/delivery.py#L11-L16)
- [assignment.py](file://app/models/assignment.py#L12-L17)

**Section sources**
- [delivery.py](file://app/models/delivery.py#L11-L16)
- [assignment.py](file://app/models/assignment.py#L12-L17)

### Difficulty Scoring System
The difficulty engine computes a normalized score (0.0–1.0) and a difficulty level (L1–L4) based on:
- Package weight, dimensions, and value
- Distance and estimated duration
- Building accessibility (floors, elevator availability)
- Traffic severity
- Weather conditions
- Time-of-day factors (rush hour, night, weekend)

```mermaid
flowchart TD
Start(["Start"]) --> Collect["Collect factors:<br/>weight, dimensions, value,<br/>distance, duration,<br/>floors, elevators,<br/>traffic, weather,<br/>time factors"]
Collect --> Scores["Compute factor scores:<br/>package, distance,<br/>accessibility, traffic,<br/>weather, timing"]
Scores --> Weighted["Weighted combination"]
Weighted --> Clamp["Clamp to [0.0, 1.0]"]
Clamp --> Level["Map to difficulty level (L1–L4)"]
Level --> Breakdown["Build factor breakdown and explanation"]
Breakdown --> End(["End"])
```

**Diagram sources**
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L98-L146)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L147-L280)

External factors influencing ratings:
- Traffic level: affects travel risk and time
- Weather condition: impacts safety and visibility
- Time factors: rush hour, night delivery, weekend

**Section sources**
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L25-L65)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L97)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L247-L279)

### Relationship with Driver Model
- Optional foreign key driver_id in Delivery links to Driver.
- Assignment model enforces a strict driver-to-delivery pairing with additional difficulty and fairness metrics.
- The relationship supports dispatch workflows and driver performance tracking.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "API Endpoints"
participant CRUD as "CRUD Delivery"
participant DB as "Database"
participant Diff as "Difficulty Engine"
Client->>API : "POST /deliveries"
API->>CRUD : "create(obj_in)"
CRUD->>DB : "insert Delivery row"
DB-->>CRUD : "new Delivery"
CRUD-->>API : "Delivery"
API-->>Client : "200 OK"
Client->>API : "GET /deliveries/{id}"
API->>CRUD : "get(id)"
CRUD->>DB : "select by id"
DB-->>CRUD : "Delivery"
CRUD-->>API : "Delivery"
API-->>Client : "200 OK"
Client->>API : "PUT /deliveries/{id} (status update)"
API->>CRUD : "update(..., obj_in=status)"
CRUD->>DB : "update status"
DB-->>CRUD : "updated Delivery"
CRUD-->>API : "Delivery"
API-->>Client : "200 OK"
```

**Diagram sources**
- [deliveries.py](file://app/api/v1/endpoints/deliveries.py#L23-L77)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L7-L27)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L354-L379)

**Section sources**
- [delivery.py](file://app/models/delivery.py#L31-L32)
- [assignment.py](file://app/models/assignment.py#L29-L30)
- [driver.py](file://app/models/driver.py#L27-L28)

### Field Validation Rules and Enums
- Enums:
  - DeliveryStatus: pending, assigned, in_progress, delivered, cancelled
  - DeliveryPriority: low, normal, high, urgent
  - DriverStatus: available, busy, offline, on_break
  - VehicleType: bike, scooter, car, van
- Validation:
  - Required fields for creation include pickup/delivery locations, package weight, estimated distance/duration, and customer contact.
  - Defaults for optional fields (e.g., package_weight, priority, timestamps).
  - JSON fields for package_dimensions support structured data.

**Section sources**
- [delivery.py](file://app/models/delivery.py#L11-L23)
- [driver.py](file://app/models/driver.py#L19-L23)
- [delivery.py](file://app/schemas/delivery.py#L29-L42)

### Examples

- Creating a delivery:
  - Endpoint: POST /api/v1/deliveries
  - Request body: DeliveryCreate schema fields (pickup/delivery coordinates, package weight, estimated distance/duration, customer name/phone)
  - Response: Delivery model with default status pending

- Retrieving a delivery:
  - Endpoint: GET /api/v1/deliveries/{delivery_id}

- Listing deliveries:
  - Endpoint: GET /api/v1/deliveries

- Updating status:
  - Endpoint: PUT /api/v1/deliveries/{delivery_id}
  - Request body: DeliveryUpdate with status field

- Querying pending deliveries:
  - Endpoint: GET /api/v1/deliveries/pending

**Section sources**
- [deliveries.py](file://app/api/v1/endpoints/deliveries.py#L10-L77)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L8-L14)
- [delivery.py](file://app/schemas/delivery.py#L29-L43)

## Dependency Analysis
The Delivery model integrates with the database layer, API layer, CRUD layer, and the difficulty engine. The backend mirrors this structure with its own models and services.

```mermaid
graph LR
DB["Database Models<br/>app/models/*"] --> API["API Endpoints<br/>app/api/v1/endpoints/*"]
API --> CRUD["CRUD Layer<br/>app/crud/*"]
CRUD --> DB
API --> Schemas["Pydantic Schemas<br/>app/schemas/*"]
DB --> Diff["Difficulty Engine<br/>app/services/difficulty_engine.py"]
BackendDB["Backend Models<br/>backend/app/models/*"] -. "parallel structure" .-> DB
```

**Diagram sources**
- [base.py](file://app/db/base.py#L1-L9)
- [base.py](file://backend/app/db/base.py#L1-L12)
- [deliveries.py](file://app/api/v1/endpoints/deliveries.py#L1-L77)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L1-L27)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)

**Section sources**
- [base.py](file://app/db/base.py#L1-L9)
- [base.py](file://backend/app/db/base.py#L1-L12)

## Performance Considerations
- Indexes: Ensure integer primary keys and foreign keys are indexed for efficient joins and lookups.
- JSON fields: Store structured data (e.g., package_dimensions) efficiently; consider normalization if queries frequently filter on nested fields.
- Enum usage: Reduces storage overhead and improves query performance compared to arbitrary strings.
- Timezone-aware timestamps: Maintain consistency across systems; avoid unnecessary conversions.
- Difficulty calculations: Precompute and cache difficulty metrics where feasible to reduce repeated computations during dispatch.

## Troubleshooting Guide
Common issues and resolutions:
- Missing required fields on creation: Ensure pickup/delivery coordinates, package weight, estimated distance/duration, and customer contact are provided.
- Status update failures: Verify the delivery exists and the target status is valid.
- Difficulty score discrepancies: Confirm external factors (traffic, weather) passed to the difficulty engine align with real-time conditions.
- Relationship errors: Check foreign key constraints for driver_id and route_id; ensure referential integrity.

**Section sources**
- [deliveries.py](file://app/api/v1/endpoints/deliveries.py#L57-L76)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L16-L25)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L354-L379)

## Conclusion
The Delivery model in OmniFair AI encapsulates the essential attributes and relationships for managing delivery requests and packages. Its integration with the difficulty engine, driver assignment, and dispatch workflows enables fair and efficient operations. By adhering to the defined enums, validation rules, and constraints, developers can reliably create, update, and query deliveries while leveraging difficulty scoring to optimize dispatch and compensation.