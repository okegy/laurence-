# Entity Relationships and Constraints

<cite>
**Referenced Files in This Document**
- [app/models/user.py](file://app/models/user.py)
- [app/models/driver.py](file://app/models/driver.py)
- [app/models/delivery.py](file://app/models/delivery.py)
- [app/models/assignment.py](file://app/models/assignment.py)
- [app/models/fairness_metric.py](file://app/models/fairness_metric.py)
- [app/db/base.py](file://app/db/base.py)
- [app/db/base_class.py](file://app/db/base_class.py)
- [app/crud/crud_driver.py](file://app/crud/crud_driver.py)
- [app/crud/crud_assignment.py](file://app/crud/crud_assignment.py)
- [app/crud/crud_delivery.py](file://app/crud/crud_delivery.py)
- [backend/app/db/database.py](file://backend/app/db/database.py)
- [setup_omnifair.sql](file://setup_omnifair.sql)
- [backend/scripts/init-db.sql](file://backend/scripts/init-db.sql)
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
This document explains the entity relationships and database constraints in the OmniFair AI system. It focuses on:
- Foreign key relationships among Drivers, Deliveries, and Assignments, including referential integrity rules
- One-to-one relationships (Driver–User) and one-to-many relationships (User–Driver, Driver–Delivery)
- Many-to-many relationships mediated via the Assignment table
- Constraint definitions: unique constraints, check constraints, and not-null constraints
- Cascade behaviors for delete and update operations
- Relationship loading strategies (lazy, joined, selectin) and their performance implications
- Composite primary keys, unique constraints, and index creation strategies
- Circular dependency handling and relationship ordering in queries

## Project Structure
The data model is defined using SQLAlchemy declarative models under app/models. The Base class auto-generates table names and provides a shared foundation. The database initialization imports all models into the metadata registry so Alembic can manage migrations.

```mermaid
graph TB
subgraph "Models"
U["User"]
D["Driver"]
DL["Delivery"]
A["Assignment"]
FM["FairnessMetric"]
end
subgraph "Base Layer"
BC["Base (declarative)"]
BT["__tablename__ generation"]
end
U --> BC
D --> BC
DL --> BC
A --> BC
FM --> BC
BT --> BC
```

**Diagram sources**
- [app/db/base_class.py](file://app/db/base_class.py#L4-L12)
- [app/db/base.py](file://app/db/base.py#L1-L9)
- [app/models/user.py](file://app/models/user.py#L15-L24)
- [app/models/driver.py](file://app/models/driver.py#L25-L44)
- [app/models/delivery.py](file://app/models/delivery.py#L24-L64)
- [app/models/assignment.py](file://app/models/assignment.py#L25-L63)
- [app/models/fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)

**Section sources**
- [app/db/base.py](file://app/db/base.py#L1-L9)
- [app/db/base_class.py](file://app/db/base_class.py#L1-L12)

## Core Components
- User: Central identity with unique email, hashed password, role, and optional activity flags. Has a one-to-one relationship with Driver.
- Driver: Represents a driver with a unique user_id, personal and vehicle details, status, verification, rating, and timestamps. Maintains one-to-many relationships with Assignments and FairnessMetrics.
- Delivery: Encapsulates pickup/delivery locations, package details, constraints, priority, floors/elevators, status, and customer info.
- Assignment: Association table linking Driver and Delivery with status, timestamps, difficulty/fairness scores, pay components, and post-completion metrics.
- FairnessMetric: Periodic metrics for a Driver, including workload, difficulty distribution, fatigue, and fairness index.

Key constraints visible in the models:
- Unique constraints: user.email, driver.phone, driver.user_id
- Not-null constraints: many fields across User, Driver, Delivery, Assignment
- Enumerated domains: roles, statuses, priorities, vehicle types, difficulty levels
- Timestamps: created_at and updated_at with server defaults and updates

**Section sources**
- [app/models/user.py](file://app/models/user.py#L15-L24)
- [app/models/driver.py](file://app/models/driver.py#L25-L44)
- [app/models/delivery.py](file://app/models/delivery.py#L24-L64)
- [app/models/assignment.py](file://app/models/assignment.py#L25-L63)
- [app/models/fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)

## Architecture Overview
The system enforces referential integrity through foreign keys and leverages SQLAlchemy ORM relationships. The following diagram maps the actual relationships defined in the models.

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
int user_id UK FK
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
USER ||--o| DRIVER : "one-to-one via user_id"
DRIVER ||--o{ ASSIGNMENT : "one-to-many"
DELIVERY ||--o{ ASSIGNMENT : "one-to-many"
DRIVER ||--o{ FAIRNESSMETRIC : "one-to-many"
```

**Diagram sources**
- [app/models/user.py](file://app/models/user.py#L15-L24)
- [app/models/driver.py](file://app/models/driver.py#L25-L44)
- [app/models/delivery.py](file://app/models/delivery.py#L24-L64)
- [app/models/assignment.py](file://app/models/assignment.py#L25-L63)
- [app/models/fairness_metric.py](file://app/models/fairness_metric.py#L10-L51)

## Detailed Component Analysis

### Driver–User Relationship (One-to-One)
- Relationship: Driver.user_id is a foreign key referencing User.id and is constrained to be unique in the Driver table.
- Implication: Each Driver corresponds to exactly one User; each User may correspond to zero or one Driver.
- Loading strategy: The relationship is defined as uselist=False, indicating lazy loading of a single related User from Driver.

```mermaid
sequenceDiagram
participant Svc as "Service/CRUD"
participant DB as "SQLAlchemy ORM"
participant Drv as "Driver"
participant Usr as "User"
Svc->>DB : Query(Driver).options(selectinload(Driver.user))
DB->>Drv : Load Driver row(s)
DB->>Usr : Load User rows via user_id
Drv-->>Svc : Driver instances with User
Usr-->>Svc : User instances
```

**Diagram sources**
- [app/models/driver.py](file://app/models/driver.py#L27-L43)
- [app/models/user.py](file://app/models/user.py#L23-L24)

**Section sources**
- [app/models/driver.py](file://app/models/driver.py#L25-L44)
- [app/models/user.py](file://app/models/user.py#L15-L24)

### Driver–Delivery Relationship (One-to-Many via Assignment)
- Relationship: Assignment links Driver and Delivery via driver_id and delivery_id.
- Implication: One Driver can have many Assignments; one Delivery can have one Assignment (per the Delivery–Assignment relationship definition).
- Loading strategy: Use joinedload or selectinload when fetching Assignments with Driver or Delivery to avoid N+1 queries.

```mermaid
sequenceDiagram
participant Svc as "Service/CRUD"
participant DB as "SQLAlchemy ORM"
participant Asg as "Assignment"
participant Drv as "Driver"
participant Dlv as "Delivery"
Svc->>DB : Query(Assignment).options(joinedload(Assignment.driver), joinedload(Assignment.delivery))
DB->>Asg : Load Assignment row(s)
DB->>Drv : Load Driver rows
DB->>Dlv : Load Delivery rows
Asg-->>Svc : Assignment instances with Driver and Delivery
```

**Diagram sources**
- [app/models/assignment.py](file://app/models/assignment.py#L29-L63)
- [app/models/driver.py](file://app/models/driver.py#L42-L43)
- [app/models/delivery.py](file://app/models/delivery.py#L63-L64)

**Section sources**
- [app/models/assignment.py](file://app/models/assignment.py#L25-L63)
- [app/models/driver.py](file://app/models/driver.py#L41-L44)
- [app/models/delivery.py](file://app/models/delivery.py#L63-L64)

### Many-to-Many Through Association Table
- Relationship: There is no explicit many-to-many table in the provided models. The intended many-to-many between Drivers and Deliveries is mediated by Assignment.
- Implication: The association is explicit and controlled via Assignment records, enabling rich auditing and scoring.

**Section sources**
- [app/models/assignment.py](file://app/models/assignment.py#L25-L63)

### Constraint Definitions
- Unique constraints:
  - User.email: enforced via unique=True
  - Driver.phone: enforced via unique=True
  - Driver.user_id: enforced via unique=True (via column-level unique constraint)
- Not-null constraints:
  - User.email, hashed_password
  - Driver.name, phone, vehicle_type
  - Delivery fields: pickup_address, pickup_latitude, pickup_longitude, delivery_address, delivery_latitude, delivery_longitude, package_weight, estimated_distance, estimated_duration, customer_name, customer_phone
  - Assignment fields: driver_id, delivery_id, difficulty_score, difficulty_level, fairness_score, base_pay, final_pay
- Check constraints:
  - Rating range: Driver.rating defaults to 5.0; define a CHECK constraint in the database to enforce a bounded range (e.g., 1.0 to 5.0) if desired.
  - Enumerations: Enforced by SQLAlchemy enums; ensure database enums align with Python enums.
- Indexes:
  - Primary keys are implicit via primary_key=True.
  - Explicit indexes: User.email, Driver.phone, Driver.user_id are declared as index=True in the models.

**Section sources**
- [app/models/user.py](file://app/models/user.py#L17-L21)
- [app/models/driver.py](file://app/models/driver.py#L26-L39)
- [app/models/delivery.py](file://app/models/delivery.py#L24-L62)
- [app/models/assignment.py](file://app/models/assignment.py#L25-L50)

### Cascade Behaviors
- Current model definitions do not specify cascade behaviors on foreign keys.
- Recommended cascades (aligned with typical business semantics):
  - Driver.delete: SET NULL or RESTRICT on user_id to prevent orphaning Users
  - Assignment.delete: CASCADE on driver_id and delivery_id to keep referential integrity when deleting Drivers or Deliveries
  - Assignment.update: NO ACTION/RESTRICT on driver_id and delivery_id to prevent accidental moves
- These behaviors should be reflected in Alembic migrations and database schema.

**Section sources**
- [app/models/driver.py](file://app/models/driver.py#L27-L27)
- [app/models/assignment.py](file://app/models/assignment.py#L29-L30)

### Relationship Loading Strategies and Performance
- Lazy loading: Default behavior; triggers additional SELECTs when accessing related attributes (N+1 risk).
- Joined loading: Eagerly loads relationships in a single JOIN; reduces round-trips but may duplicate data.
- Selectin loading: Loads relationships in a second query with an IN clause; balances performance and duplication.
- Recommendations:
  - Use selectinload/joinedload for Assignment queries that require Driver and Delivery details.
  - Use joinedload for Driver queries requiring User details.
  - Use selectinload for Driver queries requiring Assignments and FairnessMetrics.

**Section sources**
- [app/models/driver.py](file://app/models/driver.py#L42-L43)
- [app/models/assignment.py](file://app/models/assignment.py#L62-L63)

### Composite Primary Keys and Index Creation
- Composite primary keys: Not present in the provided models.
- Unique constraints: Enforced via unique=True on email, phone, and user_id.
- Index creation strategies:
  - Add indexes on frequently filtered columns: Driver.status, Driver.is_verified, Delivery.status, Assignment.driver_id, Assignment.delivery_id.
  - Consider partial indexes for active filters (e.g., Driver status = available and verified).
  - Consider expression indexes if needed for case-insensitive lookups on emails.

**Section sources**
- [app/models/driver.py](file://app/models/driver.py#L26-L39)
- [app/models/delivery.py](file://app/models/delivery.py#L55-L57)
- [app/models/assignment.py](file://app/models/assignment.py#L29-L30)

### Circular Dependency Handling and Relationship Ordering
- The models import each other conditionally using TYPE_CHECKING guards to avoid runtime circular imports.
- Relationship ordering in queries:
  - When joining multiple relationships, order joins to minimize intermediate result sets.
  - Use explicit join orders in complex queries to ensure predictable execution plans.

**Section sources**
- [app/models/user.py](file://app/models/user.py#L7-L8)
- [app/models/driver.py](file://app/models/driver.py#L8-L11)

## Dependency Analysis
The database engine and session management are configured in backend/app/db/database.py. The engine uses connection pooling and pre-ping. The Base class is imported into the metadata registry via app/db/base.py, ensuring all models are included for Alembic.

```mermaid
graph TB
CFG["settings.DATABASE_URL"]
ENG["create_engine(...)"]
SM["sessionmaker(...)"]
DBF["get_db() generator"]
BASE["declarative_base()"]
CFG --> ENG
ENG --> SM
SM --> DBF
BASE --> DBF
```

**Diagram sources**
- [backend/app/db/database.py](file://backend/app/db/database.py#L13-L22)
- [backend/app/db/database.py](file://backend/app/db/database.py#L27-L33)

**Section sources**
- [backend/app/db/database.py](file://backend/app/db/database.py#L1-L37)
- [app/db/base.py](file://app/db/base.py#L1-L9)

## Performance Considerations
- Use appropriate relationship loading (joinedload/selectinload) to avoid N+1 queries when fetching related entities.
- Add indexes on foreign keys and frequently queried columns (driver_id, delivery_id, status).
- Consider partitioning or materialized views for audit-heavy workloads if needed.
- Monitor slow queries and adjust indexes or query patterns accordingly.

## Troubleshooting Guide
- Integrity errors on insert/update:
  - Verify unique constraints (email, phone, user_id) and not-null constraints are satisfied.
  - Confirm enum values match database enums.
- Orphaned records after deletion:
  - Implement cascade behaviors on foreign keys as recommended.
- Slow queries:
  - Add missing indexes on foreign keys and filter columns.
  - Review relationship loading strategy and switch to joinedload/selectinload where appropriate.

## Conclusion
The OmniFair AI data model establishes clear relationships between Users, Drivers, Deliveries, and Assignments, with unique and not-null constraints ensuring data integrity. While the current model does not explicitly define cascade behaviors, adopting recommended cascades and indexing strategies will improve reliability and performance. Relationship loading choices significantly impact query performance and should be tailored to common access patterns.

## Appendices

### Database Initialization Scripts
- setup_omnifair.sql: Creates a dedicated user and grants privileges for the OmniFair database.
- init-db.sql: Initializes the database environment (extensions, timezone) during container startup.

**Section sources**
- [setup_omnifair.sql](file://setup_omnifair.sql#L1-L29)
- [backend/scripts/init-db.sql](file://backend/scripts/init-db.sql#L1-L11)