# Entity Models

<cite>
**Referenced Files in This Document**
- [driver.py](file://app/models/driver.py)
- [delivery.py](file://app/models/delivery.py)
- [assignment.py](file://app/models/assignment.py)
- [user.py](file://app/models/user.py)
- [fairness_metric.py](file://app/models/fairness_metric.py)
- [base_class.py](file://app/db/base_class.py)
- [base.py](file://app/db/base.py)
- [driver.py](file://app/schemas/driver.py)
- [delivery.py](file://app/schemas/delivery.py)
- [assignment.py](file://app/schemas/assignment.py)
- [user.py](file://app/schemas/user.py)
- [fairness_metric.py](file://app/schemas/fairness_metric.py)
- [crud_driver.py](file://app/crud/crud_driver.py)
- [crud_assignment.py](file://app/crud/crud_assignment.py)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py)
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
This document provides a comprehensive entity model specification for the OmniFair AI system. It covers the Driver, Delivery, Assignment, User, and FairnessMetric models with field definitions, data types, constraints, validation rules, relationships, foreign keys, cascade behaviors, and serialization patterns used in API responses and data transfer objects. The goal is to enable developers and stakeholders to understand the domain data structures, their interdependencies, and how they are represented in the ORM and Pydantic layers.

## Project Structure
The entity models are defined using SQLAlchemy declarative base classes and mapped to database tables. Pydantic schemas define serialization contracts for API requests and responses. CRUD modules encapsulate persistence operations.

```mermaid
graph TB
subgraph "Database Layer"
BaseClass["Base (declarative base)"]
User["User"]
Driver["Driver"]
Delivery["Delivery"]
Assignment["Assignment"]
FairnessMetric["FairnessMetric"]
end
subgraph "Pydantic Schemas"
S_User["User Schema"]
S_Driver["Driver Schema"]
S_Delivery["Delivery Schema"]
S_Assignment["Assignment Schema"]
S_FairnessMetric["FairnessMetric Schema"]
end
subgraph "CRUD Services"
C_Driver["CRUDDriver"]
C_Assignment["CRUDAssignment"]
C_Fairness["CRUDFairnessMetric"]
end
BaseClass --> User
BaseClass --> Driver
BaseClass --> Delivery
BaseClass --> Assignment
BaseClass --> FairnessMetric
User --> Driver
Driver --> Assignment
Delivery --> Assignment
Driver --> FairnessMetric
S_User -.-> User
S_Driver -.-> Driver
S_Delivery -.-> Delivery
S_Assignment -.-> Assignment
S_FairnessMetric -.-> FairnessMetric
C_Driver --> Driver
C_Assignment --> Assignment
C_Fairness --> FairnessMetric
```

**Diagram sources**
- [base_class.py](file://app/db/base_class.py#L1-L12)
- [base.py](file://app/db/base.py#L1-L9)
- [user.py](file://app/models/user.py#L1-L24)
- [driver.py](file://app/models/driver.py#L1-L44)
- [delivery.py](file://app/models/delivery.py#L1-L64)
- [assignment.py](file://app/models/assignment.py#L1-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L1-L51)
- [user.py](file://app/schemas/user.py#L1-L33)
- [driver.py](file://app/schemas/driver.py#L1-L40)
- [delivery.py](file://app/schemas/delivery.py#L1-L58)
- [assignment.py](file://app/schemas/assignment.py#L1-L57)
- [fairness_metric.py](file://app/schemas/fairness_metric.py#L1-L43)
- [crud_driver.py](file://app/crud/crud_driver.py#L1-L43)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L1-L56)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L1-L28)

**Section sources**
- [base_class.py](file://app/db/base_class.py#L1-L12)
- [base.py](file://app/db/base.py#L1-L9)

## Core Components

### User Model
- Purpose: Authentication and authorization backbone for the system.
- Fields and Types:
  - id: integer, primary key, indexed
  - email: string, unique, indexed, not null
  - hashed_password: string, not null
  - is_active: boolean, default true
  - is_superuser: boolean, default false
  - role: enum UserRole, default driver
- Constraints and Validation:
  - Unique email
  - Role must be one of admin, dispatcher, driver
  - Password must be hashed before storage
- Relationships:
  - One-to-one with Driver via driver relationship
- Serialization:
  - Pydantic schema supports base, create, update, and DB variants with orm_mode enabled

**Section sources**
- [user.py](file://app/models/user.py#L1-L24)
- [user.py](file://app/schemas/user.py#L1-L33)

### Driver Model
- Purpose: Represents a driver with profile, availability, and performance indicators.
- Fields and Types:
  - id: integer, primary key, indexed
  - user_id: integer, foreign key to User(id), unique
  - name: string, not null
  - phone: string, unique, not null
  - vehicle_type: enum VehicleType, not null
  - license_plate: string, nullable
  - current_latitude: float, nullable
  - current_longitude: float, nullable
  - status: enum DriverStatus, default offline
  - is_verified: boolean, default false
  - rating: float, default 5.0
  - total_deliveries: integer, default 0
  - created_at: timestamp with timezone, server default now
  - updated_at: timestamp with timezone, on update now
- Constraints and Validation:
  - Phone must be unique
  - Rating constrained to typical star range
  - Status must be one of available, busy, offline, on_break
  - Vehicle type must be one of bike, scooter, car, van
- Relationships:
  - Many-to-one with User
  - One-to-many with Assignment
  - One-to-many with FairnessMetric
- Serialization:
  - Pydantic schema supports base, create, update, and DB variants with orm_mode enabled

**Section sources**
- [driver.py](file://app/models/driver.py#L1-L44)
- [driver.py](file://app/schemas/driver.py#L1-L40)

### Delivery Model
- Purpose: Encapsulates delivery logistics, package details, and scheduling windows.
- Fields and Types:
  - id: integer, primary key, indexed
  - pickup_address: string, not null
  - pickup_latitude: float, not null
  - pickup_longitude: float, not null
  - delivery_address: string, not null
  - delivery_latitude: float, not null
  - delivery_longitude: float, not null
  - package_weight: float, not null (kg)
  - package_dimensions: json, nullable ({length, width, height})
  - package_value: float, nullable
  - special_instructions: text, nullable
  - estimated_distance: float, not null (km)
  - estimated_duration: integer, not null (minutes)
  - delivery_window_start: timestamp with timezone, nullable
  - delivery_window_end: timestamp with timezone, nullable
  - priority: enum DeliveryPriority, default normal
  - pickup_floor: integer, default 0
  - delivery_floor: integer, default 0
  - has_elevator_pickup: boolean, default true
  - has_elevator_delivery: boolean, default true
  - status: enum DeliveryStatus, default pending
  - created_at: timestamp with timezone, server default now
  - updated_at: timestamp with timezone, on update now
  - customer_name: string, not null
  - customer_phone: string, not null
- Constraints and Validation:
  - Coordinates must be numeric
  - Priority must be one of low, normal, high, urgent
  - Status must be one of pending, assigned, in_progress, delivered, cancelled
  - Floors must be integers
  - Elevator flags must be booleans
- Relationships:
  - One-to-one with Assignment via assignment relationship
- Serialization:
  - Pydantic schema supports base, create, update, and DB variants with orm_mode enabled

**Section sources**
- [delivery.py](file://app/models/delivery.py#L1-L64)
- [delivery.py](file://app/schemas/delivery.py#L1-L58)

### Assignment Model
- Purpose: Links drivers to deliveries, captures timestamps, difficulty, fairness, and pay components.
- Fields and Types:
  - id: integer, primary key, indexed
  - driver_id: integer, foreign key to Driver(id), not null
  - delivery_id: integer, foreign key to Delivery(id), not null
  - status: enum AssignmentStatus, default assigned
  - assigned_at: timestamp with timezone, server default now
  - accepted_at: timestamp with timezone, nullable
  - started_at: timestamp with timezone, nullable
  - completed_at: timestamp with timezone, nullable
  - difficulty_score: float, not null (0.0–1.0)
  - difficulty_level: enum DifficultyLevel, not null
  - fairness_score: float, not null (0.0–1.0)
  - base_pay: float, not null
  - difficulty_bonus: float, default 0.0
  - traffic_bonus: float, default 0.0
  - weather_bonus: float, default 0.0
  - fairness_compensation: float, default 0.0
  - final_pay: float, not null
  - explanation: text, nullable
  - reasoning_metadata: json, nullable
  - actual_duration: integer, nullable (minutes)
  - actual_distance: float, nullable (km)
  - driver_rating: float, nullable (1–5 stars)
- Constraints and Validation:
  - Scores constrained to 0.0–1.0 ranges
  - Pay fields must be numeric
  - Status must be one of assigned, accepted, in_progress, completed, cancelled
  - Difficulty level must be one of L1, L2, L3, L4
- Relationships:
  - Many-to-one with Driver
  - Many-to-one with Delivery
- Serialization:
  - Pydantic schema supports base, create, update, and DB variants with orm_mode enabled

**Section sources**
- [assignment.py](file://app/models/assignment.py#L1-L63)
- [assignment.py](file://app/schemas/assignment.py#L1-L57)

### FairnessMetric Model
- Purpose: Historical workload and fatigue tracking for drivers over defined periods.
- Fields and Types:
  - id: integer, primary key, indexed
  - driver_id: integer, foreign key to Driver(id), not null
  - period_start: timestamp with timezone, not null
  - period_end: timestamp with timezone, not null
  - total_assignments: integer, default 0
  - total_distance: float, default 0.0 (km)
  - total_duration: integer, default 0 (minutes)
  - total_earnings: float, default 0.0
  - l1_count: integer, default 0
  - l2_count: integer, default 0
  - l3_count: integer, default 0
  - l4_count: integer, default 0
  - average_difficulty: float, default 0.0 (0.0–1.0)
  - extreme_route_count: integer, default 0 (L3 + L4)
  - fatigue_score: float, default 0.0 (0.0–1.0)
  - fairness_index: float, default 1.0 (0.0–1.0, higher is fairer)
  - consecutive_difficult_days: integer, default 0
  - rest_periods: integer, default 0
  - overtime_hours: float, default 0.0
  - calculation_metadata: json, nullable
  - calculated_at: timestamp with timezone, server default now
  - updated_at: timestamp with timezone, on update now
- Constraints and Validation:
  - Period boundaries must be specified
  - Counts and scores constrained to non-negative values with score bounds
- Relationships:
  - Many-to-one with Driver
- Serialization:
  - Pydantic schema supports base, create, and DB variants with orm_mode enabled

**Section sources**
- [fairness_metric.py](file://app/models/fairness_metric.py#L1-L51)
- [fairness_metric.py](file://app/schemas/fairness_metric.py#L1-L43)

## Architecture Overview
The entity models form a relational schema centered around Users and Drivers, with Deliveries and Assignments mediating the dispatch process. FairnessMetrics capture historical aggregates for fairness computations.

```mermaid
erDiagram
USER {
int id PK
string email UK
string hashed_password
boolean is_active
boolean is_superuser
enum role
}
DRIVER {
int id PK
int user_id FK
string name
string phone UK
enum vehicle_type
string license_plate
float current_latitude
float current_longitude
enum status
boolean is_verified
float rating
int total_deliveries
timestamptz created_at
timestamptz updated_at
}
DELIVERY {
int id PK
string pickup_address
float pickup_latitude
float pickup_longitude
string delivery_address
float delivery_latitude
float delivery_longitude
float package_weight
json package_dimensions
float package_value
text special_instructions
float estimated_distance
int estimated_duration
timestamptz delivery_window_start
timestamptz delivery_window_end
enum priority
int pickup_floor
int delivery_floor
boolean has_elevator_pickup
boolean has_elevator_delivery
enum status
timestamptz created_at
timestamptz updated_at
string customer_name
string customer_phone
}
ASSIGNMENT {
int id PK
int driver_id FK
int delivery_id FK
enum status
timestamptz assigned_at
timestamptz accepted_at
timestamptz started_at
timestamptz completed_at
float difficulty_score
enum difficulty_level
float fairness_score
float base_pay
float difficulty_bonus
float traffic_bonus
float weather_bonus
float fairness_compensation
float final_pay
text explanation
json reasoning_metadata
int actual_duration
float actual_distance
float driver_rating
}
FAIRNESSMETRIC {
int id PK
int driver_id FK
timestamptz period_start
timestamptz period_end
int total_assignments
float total_distance
int total_duration
float total_earnings
int l1_count
int l2_count
int l3_count
int l4_count
float average_difficulty
int extreme_route_count
float fatigue_score
float fairness_index
int consecutive_difficult_days
int rest_periods
float overtime_hours
json calculation_metadata
timestamptz calculated_at
timestamptz updated_at
}
USER ||--o| DRIVER : "has_one"
DRIVER ||--o{ ASSIGNMENT : "has_many"
DELIVERY ||--o| ASSIGNMENT : "has_one"
DRIVER ||--o{ FAIRNESSMETRIC : "has_many"
```

**Diagram sources**
- [user.py](file://app/models/user.py#L1-L24)
- [driver.py](file://app/models/driver.py#L1-L44)
- [delivery.py](file://app/models/delivery.py#L1-L64)
- [assignment.py](file://app/models/assignment.py#L1-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L1-L51)

## Detailed Component Analysis

### Driver Model Details
- Performance Metrics:
  - rating: float, default 5.0
  - total_deliveries: integer, default 0
- Workload Tracking:
  - No direct workload fields here; tracked via Assignments and FairnessMetrics
- Availability:
  - status: enum with available, busy, offline, on_break
  - is_verified: boolean, default false
- Location Tracking:
  - current_latitude and current_longitude: floats, nullable
- Relationships:
  - One-to-one with User via user relationship
  - One-to-many with Assignment via assignments relationship
  - One-to-many with FairnessMetric via fairness_metrics relationship

**Section sources**
- [driver.py](file://app/models/driver.py#L25-L44)

### Delivery Model Details
- Location Data:
  - pickup_* and delivery_* coordinates and addresses
- Difficulty Scoring:
  - Not directly stored here; derived or associated via Assignments and FairnessMetrics
- Status Tracking:
  - status: enum with pending, assigned, in_progress, delivered, cancelled
- Priority and Constraints:
  - priority: enum low, normal, high, urgent
  - delivery_window_start/end: nullable time windows
- Package Details:
  - weight, dimensions, value, special instructions
- Relationships:
  - One-to-one with Assignment via assignment relationship

**Section sources**
- [delivery.py](file://app/models/delivery.py#L24-L64)

### Assignment Model Details
- Linkage Between Entities:
  - driver_id FK to Driver
  - delivery_id FK to Delivery
- Timestamps and Lifecycle:
  - assigned_at, accepted_at, started_at, completed_at
- Fairness and Pay:
  - difficulty_score, difficulty_level, fairness_score
  - base_pay, bonuses, fairness_compensation, final_pay
- Explanation and Metadata:
  - explanation: text
  - reasoning_metadata: json
- Completion Data:
  - actual_duration, actual_distance, driver_rating
- Relationships:
  - Many-to-one with Driver and Delivery

**Section sources**
- [assignment.py](file://app/models/assignment.py#L25-L63)

### User Model Details
- Authentication:
  - email: unique, not null
  - hashed_password: not null
- Role-Based Access Control:
  - role: enum admin, dispatcher, driver
  - is_active: boolean, default true
  - is_superuser: boolean, default false
- Relationships:
  - One-to-one with Driver via driver relationship

**Section sources**
- [user.py](file://app/models/user.py#L15-L24)

### FairnessMetric Model Details
- Historical Workload:
  - total_assignments, total_distance, total_duration, total_earnings
- Difficulty Distribution:
  - l1_count through l4_count
- Fairness and Fatigue:
  - average_difficulty, extreme_route_count, fatigue_score, fairness_index
- Additional Indicators:
  - consecutive_difficult_days, rest_periods, overtime_hours
- Calculation Metadata:
  - calculation_metadata: json
- Relationships:
  - Many-to-one with Driver

**Section sources**
- [fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)

### Relationship Mappings and Foreign Keys
- User → Driver: one-to-one (Driver.user_id → User.id)
- Driver → Assignment: one-to-many (Assignment.driver_id → Driver.id)
- Delivery → Assignment: one-to-one (Assignment.delivery_id → Delivery.id)
- Driver → FairnessMetric: one-to-many (FairnessMetric.driver_id → Driver.id)

Cascade Behaviors:
- No explicit cascade options are defined in the referenced model files; defaults apply. If cascading deletes or updates are required, they should be configured explicitly in the model definitions.

**Section sources**
- [driver.py](file://app/models/driver.py#L27-L44)
- [assignment.py](file://app/models/assignment.py#L29-L30)
- [fairness_metric.py](file://app/models/fairness_metric.py#L14-L14)
- [delivery.py](file://app/models/delivery.py#L64-L64)

### Model Serialization and DTO Patterns
- Pydantic Base Classes:
  - DriverBase, DriverCreate, DriverUpdate, DriverInDBBase
  - DeliveryBase, DeliveryCreate, DeliveryUpdate, DeliveryInDBBase
  - AssignmentBase, AssignmentCreate, AssignmentUpdate, AssignmentInDBBase
  - UserBase, UserCreate, UserUpdate, UserInDBBase
  - FairnessMetricBase, FairnessMetricCreate, FairnessMetricInDBBase
- ORM Mode:
  - All *_InDBBase schemas set orm_mode = True to support SQLAlchemy ORM object marshaling
- Usage:
  - Create schemas validate incoming payloads
  - InDB schemas represent persisted entities for API responses

**Section sources**
- [driver.py](file://app/schemas/driver.py#L1-L40)
- [delivery.py](file://app/schemas/delivery.py#L1-L58)
- [assignment.py](file://app/schemas/assignment.py#L1-L57)
- [user.py](file://app/schemas/user.py#L1-L33)
- [fairness_metric.py](file://app/schemas/fairness_metric.py#L1-L43)

### CRUD Operations and Query Patterns
- Driver:
  - Retrieve by user_id, phone
  - Update location and status
  - Filter available and verified drivers
- Assignment:
  - Retrieve by driver or delivery
  - Filter recent and active assignments
  - Complete an assignment with actual metrics and rating
- FairnessMetric:
  - Retrieve latest metric per driver
  - Retrieve by driver and period

**Section sources**
- [crud_driver.py](file://app/crud/crud_driver.py#L1-L43)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L1-L56)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L1-L28)

## Dependency Analysis
The models depend on the shared declarative base for table naming and ORM features. Pydantic schemas depend on model enums for validation. CRUD modules depend on models and schemas for persistence and data transfer.

```mermaid
graph LR
Base["Base (declarative)"] --> UserM["User Model"]
Base --> DriverM["Driver Model"]
Base --> DeliveryM["Delivery Model"]
Base --> AssignmentM["Assignment Model"]
Base --> FMetric["FairnessMetric Model"]
UserM --> DriverM
DriverM --> AssignmentM
DeliveryM --> AssignmentM
DriverM --> FMetric
S_User["User Schema"] --> UserM
S_Driver["Driver Schema"] --> DriverM
S_Delivery["Delivery Schema"] --> DeliveryM
S_Assignment["Assignment Schema"] --> AssignmentM
S_Fairness["FairnessMetric Schema"] --> FMetric
C_Driver["CRUDDriver"] --> DriverM
C_Assignment["CRUDAssignment"] --> AssignmentM
C_Fairness["CRUDFairnessMetric"] --> FMetric
```

**Diagram sources**
- [base_class.py](file://app/db/base_class.py#L1-L12)
- [base.py](file://app/db/base.py#L1-L9)
- [user.py](file://app/models/user.py#L1-L24)
- [driver.py](file://app/models/driver.py#L1-L44)
- [delivery.py](file://app/models/delivery.py#L1-L64)
- [assignment.py](file://app/models/assignment.py#L1-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L1-L51)
- [user.py](file://app/schemas/user.py#L1-L33)
- [driver.py](file://app/schemas/driver.py#L1-L40)
- [delivery.py](file://app/schemas/delivery.py#L1-L58)
- [assignment.py](file://app/schemas/assignment.py#L1-L57)
- [fairness_metric.py](file://app/schemas/fairness_metric.py#L1-L43)
- [crud_driver.py](file://app/crud/crud_driver.py#L1-L43)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L1-L56)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L1-L28)

**Section sources**
- [base.py](file://app/db/base.py#L1-L9)

## Performance Considerations
- Indexes:
  - Primary keys are indexed by default; consider adding indexes on frequently filtered columns such as Driver.user_id, Assignment.driver_id, Assignment.delivery_id, FairnessMetric.driver_id for improved join and lookup performance.
- Enums:
  - Using Python enums reduces storage overhead and improves query readability; ensure database enforces enum values at the application level.
- JSON Fields:
  - JSON fields (package_dimensions, reasoning_metadata, calculation_metadata) offer flexibility but can complicate indexing; consider extracting frequently queried subfields if needed.
- Timestamps:
  - Timezone-aware timestamps improve consistency across deployments; ensure application logic handles timezone conversions appropriately.
- ORM Mode:
  - Pydantic orm_mode enables efficient serialization of ORM objects; avoid unnecessary object copies in API handlers.

## Troubleshooting Guide
- Unique Constraint Violations:
  - Driver.phone and User.email must be unique; handle IntegrityError when creating or updating records.
- Relationship Integrity:
  - Ensure foreign keys are set before creating Assignments; missing driver_id or delivery_id will cause IntegrityError.
- Status Transitions:
  - Validate status transitions according to business rules (e.g., accepted after assigned, in_progress after accepted).
- Location Updates:
  - Driver location updates should be batched to reduce transaction overhead; verify coordinate ranges are valid.
- Fairness Metric Gaps:
  - If latest metric is missing for a period, trigger recalculation via CRUDFairnessMetric.get_by_driver_and_period.

**Section sources**
- [crud_driver.py](file://app/crud/crud_driver.py#L20-L41)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L34-L54)
- [crud_fairness_metric.py](file://app/crud/crud_fairness_metric.py#L8-L27)

## Conclusion
The OmniFair AI entity models provide a robust foundation for managing drivers, deliveries, assignments, users, and fairness metrics. The schema emphasizes clear relationships, strong typing via enums, and practical constraints for real-world logistics. Pydantic schemas ensure consistent API contracts, while CRUD modules encapsulate common persistence patterns. Extending or modifying these models should preserve referential integrity, maintain enum boundaries, and align with the existing serialization and validation patterns.