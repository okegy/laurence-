# Driver Model

<cite>
**Referenced Files in This Document**
- [driver.py](file://backend/app/models/driver.py)
- [driver.py](file://backend/alembic/versions/001_initial_schema.py)
- [driver.py](file://backend/app/schemas/driver.py)
- [driver.py](file://app/models/driver.py)
- [user.py](file://app/models/user.py)
- [assignment.py](file://app/models/assignment.py)
- [fairness_metric.py](file://app/models/fairness_metric.py)
- [drivers.py](file://app/api/v1/endpoints/drivers.py)
- [crud_driver.py](file://app/crud/crud_driver.py)
- [fairness_engine.py](file://app/services/fairness_engine.py)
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
This document provides comprehensive documentation for the Driver model in the OmniFair AI system. It covers all driver attributes, relationships with the User model, performance and fairness integration via JSON fields, validation rules, data types, constraints, defaults, SQLAlchemy relationships, and practical examples for creation, updates, and queries. The Driver model tracks delivery drivers with performance metrics, workload scores, availability, and machine learning integration fields for performance_features and fairness_adjustments.

## Project Structure
The Driver model is implemented in two locations within the repository:
- Backend implementation: Defines the canonical schema with performance and fairness ML fields.
- Frontend/app implementation: Provides an alternate model with different fields and enums.

The backend model integrates with:
- User model via user_id foreign key
- Assignment and FairnessMetric models for performance tracking
- CRUD and API endpoints for lifecycle operations

```mermaid
graph TB
subgraph "Backend Models"
U["User (backend)"]
D["Driver (backend)"]
A["Assignment (app)"]
FM["FairnessMetric (app)"]
end
subgraph "API & Services"
EP["Drivers API Endpoints"]
CRUD["CRUDDriver"]
FE["FairnessEngine"]
end
U <-- "one-to-one" --> D
D -- "foreign key" --> U
D -- "relationships" --> A
D -- "relationships" --> FM
EP --> CRUD
CRUD --> D
FE --> D
FE --> A
FE --> FM
```

**Diagram sources**
- [driver.py](file://backend/app/models/driver.py#L11-L48)
- [user.py](file://app/models/user.py#L15-L24)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L1-L131)
- [crud_driver.py](file://app/crud/crud_driver.py#L7-L43)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L130)

**Section sources**
- [driver.py](file://backend/app/models/driver.py#L1-L50)
- [driver.py](file://backend/alembic/versions/001_initial_schema.py#L38-L63)
- [user.py](file://app/models/user.py#L15-L24)

## Core Components
This section documents the backend Driver model attributes, data types, constraints, defaults, and relationships.

- Identity and Foreign Keys
  - id: Integer, primary key, indexed
  - user_id: Integer, foreign key to users.id, unique constraint, not null
- Personal and Vehicle Information
  - license_number: String, unique, not null
  - vehicle_type: String, not null
  - vehicle_capacity: Float, default 1.0
- Performance Metrics
  - total_deliveries: Integer
  - total_distance: Float (miles)
  - total_earnings: Float (dollars)
  - average_rating: Float, default 5.0
- Workload Tracking
  - current_workload_score: Float, default 0.0
  - weekly_workload_score: Float, default 0.0
  - monthly_workload_score: Float, default 0.0
- Availability Fields
  - is_available: Boolean, default True
  - current_location_lat: Float
  - current_location_lng: Float
- Machine Learning Integration Fields
  - performance_features: JSON, default empty dict
  - fairness_adjustments: JSON, default empty dict
- Timestamps
  - created_at: DateTime with timezone, server default now()
  - updated_at: DateTime with timezone, on update now()

Constraints and Defaults
- Unique constraints: license_number, user_id
- Not null constraints: user_id, license_number, vehicle_type
- Defaults: vehicle_capacity=1.0, multiple numeric fields default to 0 or 0.0; availability defaults to True; ratings default to 5.0; timestamps default via server/onupdate

Relationships
- One-to-one with User via user relationship
- Back-populated relationships with Assignment and FairnessMetric

**Section sources**
- [driver.py](file://backend/app/models/driver.py#L11-L48)
- [driver.py](file://backend/alembic/versions/001_initial_schema.py#L38-L63)

## Architecture Overview
The Driver model participates in a broader architecture that includes:
- User model for authentication and roles
- Assignment model for delivery assignments and difficulty/pay
- FairnessMetric model for computed fairness metrics
- FairnessEngine service for calculating fairness and workload
- API endpoints and CRUD layer for driver operations

```mermaid
classDiagram
class User {
+int id
+string email
+string hashed_password
+bool is_active
+bool is_superuser
+UserRole role
+driver : Driver
}
class Driver {
+int id
+int user_id
+string license_number
+string vehicle_type
+float vehicle_capacity
+int total_deliveries
+float total_distance
+float total_earnings
+float average_rating
+float current_workload_score
+float weekly_workload_score
+float monthly_workload_score
+bool is_available
+float current_location_lat
+float current_location_lng
+dict performance_features
+dict fairness_adjustments
+datetime created_at
+datetime updated_at
+user : User
+deliveries : Delivery
}
class Assignment {
+int id
+int driver_id
+int delivery_id
+AssignmentStatus status
+float difficulty_score
+float fairness_score
+float final_pay
+dict reasoning_metadata
+datetime assigned_at
+datetime completed_at
+driver : Driver
+delivery : Delivery
}
class FairnessMetric {
+int id
+int driver_id
+datetime period_start
+datetime period_end
+int total_assignments
+float total_distance
+int total_duration
+float total_earnings
+int l1_count
+int l2_count
+int l3_count
+int l4_count
+float average_difficulty
+int extreme_route_count
+float fatigue_score
+float fairness_index
+int consecutive_difficult_days
+int rest_periods
+float overtime_hours
+dict calculation_metadata
+datetime calculated_at
+datetime updated_at
+driver : Driver
}
User "1" <-- "1" Driver : "foreign key user_id"
Driver "1" --> "many" Assignment : "back_populates"
Driver "1" --> "many" FairnessMetric : "back_populates"
```

**Diagram sources**
- [driver.py](file://backend/app/models/driver.py#L11-L48)
- [user.py](file://app/models/user.py#L15-L24)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)

## Detailed Component Analysis

### Backend Driver Model
The backend Driver model defines the canonical schema for drivers, including ML integration fields and performance/workload metrics.

Key Attributes and Types
- Identity: id (Integer, PK), user_id (Integer, FK to users)
- Profile: license_number (String, unique), vehicle_type (String), vehicle_capacity (Float)
- Performance: total_deliveries (Integer), total_distance (Float), total_earnings (Float), average_rating (Float)
- Workload: current_workload_score (Float), weekly_workload_score (Float), monthly_workload_score (Float)
- Availability: is_available (Boolean), current_location_lat (Float), current_location_lng (Float)
- ML Fields: performance_features (JSON), fairness_adjustments (JSON)
- Timestamps: created_at, updated_at

Constraints and Defaults
- Unique constraints on license_number and user_id
- Not null on user_id, license_number, vehicle_type
- Defaults for numeric and boolean fields as documented above

Relationships
- user: relationship to User with backref
- deliveries: relationship to Delivery with back_populates

**Section sources**
- [driver.py](file://backend/app/models/driver.py#L11-L48)

### Driver Schemas
Pydantic schemas define serialization and validation for driver operations.

DriverCreate
- Required: user_id, license_number, vehicle_type
- Optional: vehicle_capacity, current_location_lat, current_location_lng

DriverUpdate
- Optional fields: license_number, vehicle_type, vehicle_capacity, current_location_lat, current_location_lng, is_available

DriverResponse
- Includes all driver attributes, including performance and fairness ML fields, plus timestamps

Validation Notes
- Pydantic validation ensures correct types and optional constraints per operation.

**Section sources**
- [driver.py](file://backend/app/schemas/driver.py#L9-L47)

### Driver API Endpoints
The Drivers API supports:
- Listing drivers
- Creating a driver profile
- Retrieving current driver profile
- Updating current driver profile
- Getting available drivers
- Updating driver location
- Updating driver status

Authorization and Validation
- Creation requires an active superuser and validates that the user exists and has the driver role, and that no driver profile exists for the user.
- Location and status updates enforce ownership for drivers and administrative privileges for dispatch/admin.

**Section sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L10-L131)

### CRUD Operations
CRUDDriver provides:
- get_by_user_id: lookup by user_id
- get_available_drivers: filter by availability and verification
- get_by_phone: lookup by phone
- update_location: update coordinates
- update_status: update driver status

Usage Patterns
- Use get_by_user_id to resolve driver from authenticated user
- Use get_available_drivers for dispatch decisions
- Use update_location and update_status for real-time driver state management

**Section sources**
- [crud_driver.py](file://app/crud/crud_driver.py#L7-L43)

### Fairness Integration
The Driver model integrates with fairness computation through:
- FairnessMetric model storing computed metrics over time windows
- FairnessEngine service calculating fairness index, workload levels, and recommendations
- Driver performance_features and fairness_adjustments JSON fields for ML model inputs and adjustments

Fairness Factors and Metrics
- Total assignments, distance, duration, earnings
- Difficulty distribution (L1–L4)
- Average difficulty, extreme route count, fatigue score
- Consecutive difficult days, rest periods, overtime hours
- Fairness index (0.0–1.0) and workload level thresholds

**Section sources**
- [fairness_engine.py](file://app/services/fairness_engine.py#L26-L130)
- [fairness_engine.py](file://app/services/fairness_engine.py#L132-L180)
- [fairness_engine.py](file://app/services/fairness_engine.py#L182-L223)
- [fairness_engine.py](file://app/services/fairness_engine.py#L225-L277)
- [fairness_engine.py](file://app/services/fairness_engine.py#L319-L366)
- [fairness_engine.py](file://app/services/fairness_engine.py#L468-L481)
- [fairness_engine.py](file://app/services/fairness_engine.py#L482-L521)
- [fairness_engine.py](file://app/services/fairness_engine.py#L523-L548)
- [fairness_engine.py](file://app/services/fairness_engine.py#L552-L578)

### Relationship with User Model
The Driver model relates to the User model via user_id:
- One-to-one relationship enforced by unique constraint on user_id
- Backref from User to driver_profile in the backend model
- Role validation ensures the user has the driver role during creation

**Section sources**
- [driver.py](file://backend/app/models/driver.py#L15)
- [user.py](file://app/models/user.py#L15-L24)
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L33-L46)

### Example Workflows

#### Driver Creation
- Validate user exists and has driver role
- Ensure no existing driver profile for the user
- Persist driver record with provided attributes

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Drivers API"
participant CRUD as "CRUDDriver"
participant DB as "Database"
Client->>API : POST /drivers (DriverCreate)
API->>API : validate user exists and role=DRIVER
API->>CRUD : get_by_user_id(user_id)
CRUD-->>API : None (not found)
API->>CRUD : create(obj_in)
CRUD->>DB : INSERT INTO drivers
DB-->>CRUD : Driver row
CRUD-->>API : Driver
API-->>Client : DriverResponse
```

**Diagram sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L23-L46)
- [crud_driver.py](file://app/crud/crud_driver.py#L8-L9)

#### Driver Location Update
- Owner can update own location; admins/dispatchers can update any driver
- Validates ownership for drivers

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Drivers API"
participant CRUD as "CRUDDriver"
participant DB as "Database"
Client->>API : PUT /drivers/{driver_id}/location (lat, lng)
API->>API : authorize (owner/admin/dispatcher)
API->>CRUD : update_location(driver_id, lat, lng)
CRUD->>DB : UPDATE drivers SET current_latitude, current_longitude
DB-->>CRUD : Driver row
CRUD-->>API : Driver
API-->>Client : {"message" : "Location updated successfully"}
```

**Diagram sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L82-L106)
- [crud_driver.py](file://app/crud/crud_driver.py#L20-L30)

#### Driver Status Update
- Owner can update own status; admins/dispatchers can update any driver
- Validates ownership for drivers

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Drivers API"
participant CRUD as "CRUDDriver"
participant DB as "Database"
Client->>API : PUT /drivers/{driver_id}/status (status)
API->>API : authorize (owner/admin/dispatcher)
API->>CRUD : update_status(driver_id, status)
CRUD->>DB : UPDATE drivers SET status
DB-->>CRUD : Driver row
CRUD-->>API : Driver
API-->>Client : {"message" : "Status updated successfully"}
```

**Diagram sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L108-L131)
- [crud_driver.py](file://app/crud/crud_driver.py#L32-L41)

#### Query Available Drivers
- Filter drivers by availability and verification status

```mermaid
flowchart TD
Start(["Query Available Drivers"]) --> Build["Build query on Driver"]
Build --> FilterAvail["Filter status = AVAILABLE"]
FilterAvail --> FilterVer["Filter is_verified = TRUE"]
FilterVer --> Exec["Execute query"]
Exec --> Results["Return List[Driver]"]
Results --> End(["Done"])
```

**Diagram sources**
- [crud_driver.py](file://app/crud/crud_driver.py#L11-L15)

## Dependency Analysis
Driver model dependencies and relationships:
- Foreign key dependency on User (user_id)
- Back-populated relationships with Assignment and FairnessMetric
- FairnessEngine depends on Driver, Assignment, and FairnessMetric for computations
- API endpoints depend on CRUD layer for operations

```mermaid
graph LR
D["Driver"] --> U["User"]
D --> A["Assignment"]
D --> FM["FairnessMetric"]
FE["FairnessEngine"] --> D
FE --> A
FE --> FM
EP["Drivers API"] --> CRUD["CRUDDriver"]
CRUD --> D
```

**Diagram sources**
- [driver.py](file://backend/app/models/driver.py#L11-L48)
- [user.py](file://app/models/user.py#L15-L24)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L130)
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L1-L131)
- [crud_driver.py](file://app/crud/crud_driver.py#L7-L43)

**Section sources**
- [driver.py](file://backend/app/models/driver.py#L11-L48)
- [user.py](file://app/models/user.py#L15-L24)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [fairness_engine.py](file://app/services/fairness_engine.py#L67-L130)
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L1-L131)
- [crud_driver.py](file://app/crud/crud_driver.py#L7-L43)

## Performance Considerations
- Indexes on frequently queried fields (user_id, license_number) improve lookup performance.
- JSON fields (performance_features, fairness_adjustments) enable flexible ML integration but avoid unnecessary writes to reduce I/O.
- Batch updates for fairness metrics (as implemented in FairnessEngine) minimize repeated computations.
- Use filters (available drivers) to limit result sets for dispatch operations.

## Troubleshooting Guide
Common issues and resolutions:
- Duplicate driver profile: Creation fails if a driver profile already exists for the user_id.
- Unauthorized updates: Location/status updates require proper authorization; drivers can only update their own records.
- Missing user: Creation requires a valid user with driver role.
- Integrity errors: Unique constraints on license_number and user_id must be respected.

**Section sources**
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L33-L46)
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L94-L100)
- [drivers.py](file://app/api/v1/endpoints/drivers.py#L119-L125)

## Conclusion
The Driver model in OmniFair AI provides a robust foundation for managing delivery drivers, integrating performance and fairness metrics, and supporting machine learning features through JSON fields. Its relationships with User, Assignment, and FairnessMetric enable comprehensive dispatch and fairness workflows. The backend implementation offers the authoritative schema with ML integration, while the frontend/app model demonstrates an alternate representation. Proper use of CRUD, API endpoints, and fairness services ensures reliable driver lifecycle management and fair assignment decisions.