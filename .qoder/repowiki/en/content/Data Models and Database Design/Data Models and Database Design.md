# Data Models and Database Design

<cite>
**Referenced Files in This Document**
- [driver.py](file://app/models/driver.py)
- [delivery.py](file://app/models/delivery.py)
- [assignment.py](file://app/models/assignment.py)
- [user.py](file://app/models/user.py)
- [fairness_metric.py](file://app/models/fairness_metric.py)
- [audit_log.py](file://app/models/audit_log.py)
- [base_class.py](file://app/db/base_class.py)
- [base.py](file://app/db/base.py)
- [crud_assignment.py](file://app/crud/crud_assignment.py)
- [crud_delivery.py](file://app/crud/crud_delivery.py)
- [schemas_driver.py](file://app/schemas/driver.py)
- [schemas_delivery.py](file://app/schemas/delivery.py)
- [schemas_assignment.py](file://app/schemas/assignment.py)
- [schemas_user.py](file://app/schemas/user.py)
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py)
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
This document describes the OmniFair AI database schema and data models for drivers, deliveries, assignments, users, fairness metrics, and audit logs. It explains entity relationships, field definitions, data types, primary/foreign keys, indexes, constraints, validation and business rules, data lifecycle, schema evolution with Alembic, and compliance-related audit trails. It also outlines data access patterns and performance considerations.

## Project Structure
The data model layer is implemented with SQLAlchemy declarative models under app/models, with Pydantic schemas under app/schemas. Alembic manages schema migrations in backend/alembic/versions. The Base class centralizes table naming and ORM configuration.

```mermaid
graph TB
subgraph "Models"
M_User["User"]
M_Driver["Driver"]
M_Delivery["Delivery"]
M_Assignment["Assignment"]
M_Fairness["FairnessMetric"]
M_Audit["AuditLog"]
end
subgraph "Schemas"
S_User["User schemas"]
S_Driver["Driver schemas"]
S_Delivery["Delivery schemas"]
S_Assignment["Assignment schemas"]
end
subgraph "CRUD"
C_Assignment["CRUDAssignment"]
C_Delivery["CRUDDelivery"]
end
subgraph "Alembic"
V001["001_initial_schema.py"]
end
M_User --> M_Driver
M_Driver --> M_Assignment
M_Delivery --> M_Assignment
M_Driver --> M_Fairness
C_Assignment --> M_Assignment
C_Delivery --> M_Delivery
S_User -. validate .-> M_User
S_Driver -. validate .-> M_Driver
S_Delivery -. validate .-> M_Delivery
S_Assignment -. validate .-> M_Assignment
V001 --> M_User
V001 --> M_Driver
V001 --> M_Delivery
V001 --> M_Audit
```

**Diagram sources**
- [base_class.py](file://app/db/base_class.py#L4-L12)
- [base.py](file://app/db/base.py#L1-L9)
- [user.py](file://app/models/user.py#L15-L24)
- [driver.py](file://app/models/driver.py#L25-L44)
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [audit_log.py](file://app/models/audit_log.py#L22-L52)
- [schemas_user.py](file://app/schemas/user.py#L6-L33)
- [schemas_driver.py](file://app/schemas/driver.py#L6-L40)
- [schemas_delivery.py](file://app/schemas/delivery.py#L6-L58)
- [schemas_assignment.py](file://app/schemas/assignment.py#L6-L57)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L7-L27)
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L19-L178)

**Section sources**
- [base_class.py](file://app/db/base_class.py#L4-L12)
- [base.py](file://app/db/base.py#L1-L9)
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L19-L178)

## Core Components
This section documents the core entities and their fields, data types, and constraints.

- User
  - Fields: id (PK), email (unique, indexed), hashed_password, is_active, is_superuser, role (enum)
  - Indexes: unique email, id, username (initial schema)
  - Constraints: unique email; role enum
  - Relationships: one driver (uselist=False)

- Driver
  - Fields: id (PK), user_id (FK to User.id, unique), name, phone (unique), vehicle_type (enum), license_plate, coordinates, status (enum), is_verified, rating, total_deliveries, timestamps
  - Indexes: id, user_id (unique)
  - Constraints: unique phone; unique user_id; enum fields
  - Relationships: belongs to User; has many Assignments; has many FairnessMetrics

- Delivery
  - Fields: id (PK), addresses and coordinates, package details (weight, dimensions, value), priority (enum), floors and elevators, status (enum), timestamps, customer info
  - Indexes: id
  - Constraints: enum fields; numeric ranges implied by domain logic
  - Relationships: one Assignment (uselist=False)

- Assignment
  - Fields: id (PK), driver_id (FK), delivery_id (FK), status (enum), timestamps, difficulty/fairness scores, pay components, explanation/metadata, actuals, driver rating
  - Indexes: id
  - Constraints: enums; non-negative pay components; difficulty/fairness scores in [0,1]; foreign keys required
  - Relationships: belongs to Driver and Delivery

- FairnessMetric
  - Fields: id (PK), driver_id (FK), period bounds, workload totals, difficulty counts, scores (avg difficulty, fatigue, fairness index), additional metrics, metadata, timestamps
  - Indexes: id
  - Constraints: non-negative counters and scores; fairness index in [0,1]
  - Relationships: belongs to Driver

- AuditLog
  - Fields: id (PK), action (enum), severity (enum), user_id/driver_id/delivery_id/assignment_id, description, inputs/outputs/reasoning, bias/fairness impact, system/model versions, IP/user-agent, timestamps
  - Indexes: id
  - Constraints: enum fields; optional actor/context per action

**Section sources**
- [user.py](file://app/models/user.py#L15-L24)
- [driver.py](file://app/models/driver.py#L25-L44)
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [audit_log.py](file://app/models/audit_log.py#L22-L52)
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L19-L178)

## Architecture Overview
The data model follows a relational design with explicit foreign keys and bidirectional relationships. The Base class ensures automatic table naming. Alembic manages initial schema creation and future migrations.

```mermaid
erDiagram
USERS {
integer id PK
string email UK
string username UK
string hashed_password
boolean is_active
boolean is_verified
timestamptz created_at
timestamptz updated_at
}
DRIVERS {
integer id PK
integer user_id UK FK
string license_number UK
string vehicle_type
float vehicle_capacity
integer total_deliveries
float total_distance
float total_earnings
float average_rating
float current_workload_score
float weekly_workload_score
float monthly_workload_score
boolean is_available
float current_location_lat
float current_location_lng
json performance_features
json fairness_adjustments
timestamptz created_at
timestamptz updated_at
}
ROUTES {
integer id PK
integer driver_id FK
string name
enum status
float total_distance
integer estimated_duration
integer total_deliveries
float average_difficulty
float workload_score
float fairness_score
string optimization_algorithm
json optimization_parameters
json alternative_assignments
float total_base_pay
float total_bonuses
float total_pay
string assignment_explanation
string fairness_justification
timestamptz created_at
timestamptz started_at
timestamptz completed_at
}
DELIVERIES {
integer id PK
integer driver_id FK
integer route_id FK
string pickup_address
float pickup_lat
float pickup_lng
string delivery_address
float delivery_lat
float delivery_lng
string customer_name
string customer_phone
float package_weight
float package_value
string special_instructions
timestamptz requested_pickup_time
timestamptz requested_delivery_time
integer estimated_duration
enum status
enum priority
float base_distance
float estimated_difficulty
float traffic_factor
float weather_factor
float final_difficulty_score
float base_pay
float difficulty_bonus
float fairness_adjustment
float total_pay
float ml_effort_prediction
float ml_confidence
json shap_explanation
timestamptz created_at
timestamptz assigned_at
timestamptz picked_up_at
timestamptz delivered_at
}
AUDIT_LOGS {
integer id PK
enum action
enum severity
integer user_id
integer driver_id
integer delivery_id
integer assignment_id
text description
json inputs
json outputs
text reasoning
float bias_score
string fairness_metrics
string system_version
string model_version
string ip_address
string user_agent
timestamptz created_at
}
DRIVERS }o--|| USERS : "belongs to"
ROUTES }o--|| DRIVERS : "belongs to"
DELIVERIES }o--|| DRIVERS : "belongs to"
DELIVERIES }o--|| ROUTES : "belongs to"
AUDIT_LOGS }o--|| USERS : "performed by"
```

**Diagram sources**
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L19-L178)

## Detailed Component Analysis

### Drivers, Deliveries, and Assignments Relationship
Drivers are linked to Users and can be assigned to Deliveries via Assignments. Each Delivery corresponds to a single Assignment.

```mermaid
classDiagram
class User {
+int id
+string email
+string hashed_password
+boolean is_active
+boolean is_superuser
+UserRole role
}
class Driver {
+int id
+int user_id
+string name
+string phone
+VehicleType vehicle_type
+string license_plate
+float current_latitude
+float current_longitude
+DriverStatus status
+boolean is_verified
+float rating
+int total_deliveries
+timestamptz created_at
+timestamptz updated_at
}
class Delivery {
+int id
+string pickup_address
+float pickup_latitude
+float pickup_longitude
+string delivery_address
+float delivery_latitude
+float delivery_longitude
+float package_weight
+json package_dimensions
+float package_value
+text special_instructions
+float estimated_distance
+int estimated_duration
+timestamptz delivery_window_start
+timestamptz delivery_window_end
+DeliveryPriority priority
+int pickup_floor
+int delivery_floor
+boolean has_elevator_pickup
+boolean has_elevator_delivery
+DeliveryStatus status
+string customer_name
+string customer_phone
}
class Assignment {
+int id
+int driver_id
+int delivery_id
+AssignmentStatus status
+timestamptz assigned_at
+timestamptz accepted_at
+timestamptz started_at
+timestamptz completed_at
+float difficulty_score
+DifficultyLevel difficulty_level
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
User "1" <-- "1" Driver : "has one"
Driver "1" <-- "many" Assignment : "creates"
Delivery "1" <-- "many" Assignment : "is assigned to"
```

**Diagram sources**
- [user.py](file://app/models/user.py#L15-L24)
- [driver.py](file://app/models/driver.py#L25-L44)
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [assignment.py](file://app/models/assignment.py#L25-L63)

**Section sources**
- [driver.py](file://app/models/driver.py#L25-L44)
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [assignment.py](file://app/models/assignment.py#L25-L63)

### Fairness Metrics Model
Fairness metrics capture workload, difficulty distribution, fatigue, and fairness index for drivers over time windows.

```mermaid
classDiagram
class FairnessMetric {
+int id
+int driver_id
+timestamptz period_start
+timestamptz period_end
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
+json calculation_metadata
+timestamptz calculated_at
+timestamptz updated_at
}
Driver "1" <-- "many" FairnessMetric : "aggregates"
```

**Diagram sources**
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)

**Section sources**
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)

### Audit Log Model
Audit logs record actions, actors, affected entities, and fairness/bias metadata for compliance.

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
+text description
+json inputs
+json outputs
+text reasoning
+float bias_score
+text fairness_impact
+string system_version
+string model_version
+string ip_address
+string user_agent
+timestamptz created_at
}
```

**Diagram sources**
- [audit_log.py](file://app/models/audit_log.py#L22-L52)

**Section sources**
- [audit_log.py](file://app/models/audit_log.py#L22-L52)

### Data Validation and Business Rules
- Enums constrain statuses and priorities to predefined sets.
- Numeric fields enforce non-negative pay components and bounded scores (0–1).
- Unique constraints ensure uniqueness of emails, driver license numbers, and phone numbers.
- Foreign keys maintain referential integrity between Assignments, Drivers, and Deliveries.
- Timestamps support auditability and lifecycle tracking.

**Section sources**
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [driver.py](file://app/models/driver.py#L25-L44)
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L19-L178)

### Data Lifecycle: Creation, Assignment, Completion, Archival
- Creation: Users sign up; Drivers link to Users; Deliveries created with pickup/delivery details and priority.
- Assignment: Dispatch engine assigns Drivers to Deliveries; Assignment records created with difficulty/fairness scores and pay components.
- Completion: Driver completes assignment; actual duration/distance/rating recorded; Assignment status updated.
- Archival: Historical Assignments and Deliveries can be queried by date ranges and statuses; Fairness metrics aggregated periodically.

```mermaid
flowchart TD
Start(["Lifecycle Start"]) --> CreateDelivery["Create Delivery"]
CreateDelivery --> CreateAssignment["Create Assignment<br/>Assign Driver"]
CreateAssignment --> InProgress["Driver picks up & delivers"]
InProgress --> Complete["Mark Completed<br/>Record actuals"]
Complete --> Archive["Archive Historical Records"]
Archive --> End(["Lifecycle End"])
```

**Section sources**
- [crud_assignment.py](file://app/crud/crud_assignment.py#L34-L56)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L16-L27)

### Data Access Patterns and Caching Strategies
- CRUD access patterns:
  - Retrieve recent assignments for a driver within a window.
  - Get active assignments by status.
  - Update delivery status.
- Caching strategies:
  - Cache frequently accessed driver availability and recent metrics.
  - Cache fairness index and recent difficulty distributions for dispatch decisions.
  - Use Redis to store short-lived keys for active assignments and driver locations.

[No sources needed since this section provides general guidance]

### Schema Evolution and Migration Management
- Initial schema is defined in Alembic revision 001, creating Users, Drivers, Routes, Deliveries, and AuditLogs with appropriate indexes and constraints.
- Future migrations should add columns with defaults, create indexes for new query patterns, and preserve backward compatibility.

```mermaid
sequenceDiagram
participant Dev as "Developer"
participant Alembic as "Alembic"
participant DB as "Database"
Dev->>Alembic : "alembic revision --autogenerate"
Alembic->>DB : "inspect current schema"
Alembic-->>Dev : "generate migration script"
Dev->>Alembic : "alembic upgrade head"
Alembic->>DB : "apply DDL changes"
DB-->>Dev : "schema updated"
```

**Diagram sources**
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L19-L178)

**Section sources**
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L19-L178)

## Dependency Analysis
The models depend on the shared Base class for naming and ORM behavior. CRUD modules encapsulate data access logic and expose typed methods for queries and updates.

```mermaid
graph LR
Base["Base (declarative)"] --> UserM["User model"]
Base --> DriverM["Driver model"]
Base --> DeliveryM["Delivery model"]
Base --> AssignmentM["Assignment model"]
Base --> FairnessM["FairnessMetric model"]
Base --> AuditM["AuditLog model"]
UserM --> DriverM
DriverM --> AssignmentM
DeliveryM --> AssignmentM
DriverM --> FairnessM
CRUDA["CRUDAssignment"] --> AssignmentM
CRDDD["CRUDDelivery"] --> DeliveryM
```

**Diagram sources**
- [base_class.py](file://app/db/base_class.py#L4-L12)
- [base.py](file://app/db/base.py#L1-L9)
- [user.py](file://app/models/user.py#L15-L24)
- [driver.py](file://app/models/driver.py#L25-L44)
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [audit_log.py](file://app/models/audit_log.py#L22-L52)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L7-L27)

**Section sources**
- [base_class.py](file://app/db/base_class.py#L4-L12)
- [base.py](file://app/db/base.py#L1-L9)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L7-L27)

## Performance Considerations
- Indexes: Ensure id, email, username, and unique constraints are indexed as per initial schema.
- Queries: Use filtered queries for pending deliveries and recent assignments; avoid N+1 by leveraging joined loads where appropriate.
- Caching: Store hot data in Redis with TTLs aligned to shift lengths and refresh intervals.
- Aggregation: Compute fairness metrics in batches and cache results to reduce real-time computation overhead.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Integrity errors: Verify foreign keys and unique constraints before inserts/updates.
- Status transitions: Enforce business rules for status changes (e.g., cannot complete before accepted/in-progress).
- Audit trail: Ensure all sensitive actions log inputs, outputs, and reasoning for compliance.

**Section sources**
- [audit_log.py](file://app/models/audit_log.py#L22-L52)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [delivery.py](file://app/models/delivery.py#L24-L64)

## Conclusion
The OmniFair AI schema establishes clear relationships among Users, Drivers, Deliveries, Assignments, FairnessMetrics, and AuditLogs. Constraints and enums ensure data integrity, while indexes and CRUD patterns enable efficient access. Alembic governs schema evolution, and audit logs support compliance. Applying the recommended caching and performance strategies will improve operational efficiency.

## Appendices

### Appendix A: Field Definitions and Types
- User: integers (id), strings (email, hashed_password), booleans (is_active, is_superuser), enum (role)
- Driver: integers (id, user_id, total_deliveries), floats (rating, coordinates), strings (phone, license_plate), enums (vehicle_type, status), timestamps
- Delivery: integers (id, pickup_floor, delivery_floor), floats (estimated_distance, estimated_duration, package_weight/value), strings (pickup/delivery addresses, customer info), enums (status, priority), JSON (package_dimensions), timestamps
- Assignment: integers (id, driver_id, delivery_id), floats (difficulty/fairness/pay components), enums (status, difficulty_level), JSON (reasoning_metadata), timestamps, optional actuals and rating
- FairnessMetric: integers (id, driver_id, counts), floats (totals and scores), timestamps, JSON (calculation_metadata)
- AuditLog: integers (id, user_id/driver_id/delivery_id/assignment_id), enums (action, severity), JSON/text fields, timestamps

**Section sources**
- [user.py](file://app/models/user.py#L15-L24)
- [driver.py](file://app/models/driver.py#L25-L44)
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)
- [audit_log.py](file://app/models/audit_log.py#L22-L52)