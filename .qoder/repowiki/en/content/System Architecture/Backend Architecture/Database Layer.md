# Database Layer

<cite>
**Referenced Files in This Document**
- [base.py](file://app/db/base.py)
- [base_class.py](file://app/db/base_class.py)
- [session.py](file://app/db/session.py)
- [init_db.py](file://app/db/init_db.py)
- [user.py](file://app/models/user.py)
- [driver.py](file://app/models/driver.py)
- [delivery.py](file://app/models/delivery.py)
- [assignment.py](file://app/models/assignment.py)
- [fairness_metric.py](file://app/models/fairness_metric.py)
- [audit_log.py](file://app/models/audit_log.py)
- [base.py](file://app/crud/base.py)
- [crud_user.py](file://app/crud/crud_user.py)
- [crud_delivery.py](file://app/crud/crud_delivery.py)
- [crud_driver.py](file://app/crud/crud_driver.py)
- [crud_assignment.py](file://app/crud/crud_assignment.py)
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
This document describes the SQLAlchemy ORM database layer used by the application. It covers connection management via the engine and session factory, the declarative base class and model inheritance patterns, the entity models (User, Delivery, Driver, Assignment, FairnessMetric, AuditLog), database initialization and migration management, and practical guidance for CRUD operations, relationship queries, transactions, performance optimization, indexing strategies, and connection lifecycle management.

## Project Structure
The database layer is organized around a shared declarative base, a session factory configured with connection pooling, and a set of models that inherit from the base. Initialization utilities create tables and seed initial data. CRUD helpers encapsulate common persistence operations.

```mermaid
graph TB
subgraph "Database Layer"
BC["Declarative Base<br/>app/db/base_class.py"]
BM["Model Registry<br/>app/db/base.py"]
SESS["Session Factory<br/>app/db/session.py"]
INIT["Init & Seed<br/>app/db/init_db.py"]
end
subgraph "Models"
MU["User<br/>app/models/user.py"]
MD["Driver<br/>app/models/driver.py"]
ML["Delivery<br/>app/models/delivery.py"]
MA["Assignment<br/>app/models/assignment.py"]
MF["FairnessMetric<br/>app/models/fairness_metric.py"]
AUD["AuditLog<br/>app/models/audit_log.py"]
end
subgraph "CRUD"
CB["CRUDBase<br/>app/crud/base.py"]
CU["CRUDUser<br/>app/crud/crud_user.py"]
CD["CRUDDelivery<br/>app/crud/crud_delivery.py"]
CRD["CRUDDriver<br/>app/crud/crud_driver.py"]
CRA["CRUDAssignment<br/>app/crud/crud_assignment.py"]
end
BC --> BM
BM --> MU
BM --> MD
BM --> ML
BM --> MA
BM --> MF
BM --> AUD
SESS --> INIT
INIT --> MU
INIT --> MD
INIT --> ML
INIT --> MA
INIT --> MF
INIT --> AUD
CB --> CU
CB --> CD
CB --> CRD
CB --> CRA
```

**Diagram sources**
- [base_class.py](file://app/db/base_class.py#L1-L12)
- [base.py](file://app/db/base.py#L1-L9)
- [session.py](file://app/db/session.py#L1-L15)
- [init_db.py](file://app/db/init_db.py#L1-L27)
- [user.py](file://app/models/user.py#L1-L24)
- [driver.py](file://app/models/driver.py#L1-L44)
- [delivery.py](file://app/models/delivery.py#L1-L64)
- [assignment.py](file://app/models/assignment.py#L1-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L1-L51)
- [audit_log.py](file://app/models/audit_log.py#L1-L52)
- [base.py](file://app/crud/base.py#L1-L55)
- [crud_user.py](file://app/crud/crud_user.py#L1-L51)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L1-L27)
- [crud_driver.py](file://app/crud/crud_driver.py#L1-L43)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L1-L56)

**Section sources**
- [base.py](file://app/db/base.py#L1-L9)
- [base_class.py](file://app/db/base_class.py#L1-L12)
- [session.py](file://app/db/session.py#L1-L15)
- [init_db.py](file://app/db/init_db.py#L1-L27)

## Core Components
- Declarative Base: Provides a shared declarative foundation and automatic table naming.
- Session Factory: Creates scoped sessions bound to a configured engine with connection pooling and pre-ping enabled.
- Models: Define entities and relationships; each inherits from the declarative base.
- CRUD Helpers: Generic base class and specialized CRUD classes for domain entities.
- Initialization: Creates tables and seeds the first superuser.

Key responsibilities:
- Engine configuration controls connection lifecycle and health checks.
- SessionLocal provides per-request or per-task sessions with autocommit/autoflush disabled.
- Base.metadata.create_all creates tables if migrations are not used.
- CRUD classes encapsulate common operations and handle transactions.

**Section sources**
- [base_class.py](file://app/db/base_class.py#L1-L12)
- [session.py](file://app/db/session.py#L1-L15)
- [init_db.py](file://app/db/init_db.py#L1-L27)
- [base.py](file://app/db/base.py#L1-L9)
- [base.py](file://app/crud/base.py#L1-L55)

## Architecture Overview
The database architecture centers on a single engine and session factory, a shared declarative base, and a set of related models. Initialization ensures schema readiness, while CRUD helpers standardize persistence operations.

```mermaid
graph TB
ENG["SQLAlchemy Engine<br/>pool_pre_ping=True"]
SM["SessionMaker<br/>autocommit=False, autoflush=False"]
SESS["SessionLocal<br/>per-request sessions"]
BASE["Base (declarative)<br/>auto __tablename__"]
MODELS["Models<br/>User, Driver, Delivery, Assignment, FairnessMetric, AuditLog"]
INIT["init_db()<br/>create_all + seed"]
CRUD["CRUD Helpers<br/>CRUDBase + domain-specific"]
ENG --> SM
SM --> SESS
BASE --> MODELS
SESS --> MODELS
INIT --> BASE
INIT --> SESS
CRUD --> MODELS
```

**Diagram sources**
- [session.py](file://app/db/session.py#L1-L15)
- [base_class.py](file://app/db/base_class.py#L1-L12)
- [init_db.py](file://app/db/init_db.py#L1-L27)
- [base.py](file://app/crud/base.py#L1-L55)

## Detailed Component Analysis

### Declarative Base and Model Inheritance
- Base class uses a decorator to mark classes as declarative and auto-generates table names from class names.
- All models inherit from Base, ensuring they are registered with the global metadata and participate in migrations and table creation.

```mermaid
classDiagram
class Base {
+__tablename__()
+id
+__name__
}
class User
class Driver
class Delivery
class Assignment
class FairnessMetric
class AuditLog
User --> Base : "inherits"
Driver --> Base : "inherits"
Delivery --> Base : "inherits"
Assignment --> Base : "inherits"
FairnessMetric --> Base : "inherits"
AuditLog --> Base : "inherits"
```

**Diagram sources**
- [base_class.py](file://app/db/base_class.py#L1-L12)
- [user.py](file://app/models/user.py#L1-L24)
- [driver.py](file://app/models/driver.py#L1-L44)
- [delivery.py](file://app/models/delivery.py#L1-L64)
- [assignment.py](file://app/models/assignment.py#L1-L63)
- [fairness_metric.py](file://app/models/fairness_metric.py#L1-L51)
- [audit_log.py](file://app/models/audit_log.py#L1-L52)

**Section sources**
- [base_class.py](file://app/db/base_class.py#L1-L12)
- [base.py](file://app/db/base.py#L1-L9)

### Database Connection Management
- Engine is created from a URI from configuration, enabling connection pooling and pre-ping for connection health.
- SessionLocal binds the engine and disables autocommit and autoflush to centralize transaction control.
- Redis client is configured alongside the database session factory for caching needs.

```mermaid
sequenceDiagram
participant App as "Application"
participant Config as "Settings"
participant Engine as "SQLAlchemy Engine"
participant Session as "SessionLocal"
participant DB as "Database"
App->>Config : "Load SQLALCHEMY_DATABASE_URI"
App->>Engine : "create_engine(uri, pool_pre_ping=True)"
App->>Session : "sessionmaker(bind=engine)"
App->>Session : "db = Session()"
Session->>DB : "Execute queries"
Session-->>App : "Commit/Close"
```

**Diagram sources**
- [session.py](file://app/db/session.py#L1-L15)

**Section sources**
- [session.py](file://app/db/session.py#L1-L15)

### Database Initialization and Migration Management
- Initialization function creates all tables using Base.metadata.create_all and binds to the configured engine.
- After table creation, the system seeds a first superuser if none exists, using the configured credentials from settings.
- The base module imports all models to ensure they are registered with Alembic and Base metadata.

```mermaid
flowchart TD
Start(["init_db()"]) --> CreateAll["Base.metadata.create_all(engine)"]
CreateAll --> OpenSession["SessionLocal()"]
OpenSession --> CheckUser["Lookup FIRST_SUPERUSER"]
CheckUser --> HasUser{"User exists?"}
HasUser --> |No| SeedUser["Create User with FIRST_SUPERUSER_* settings"]
HasUser --> |Yes| SkipSeed["Skip seeding"]
SeedUser --> Close["db.close()"]
SkipSeed --> Close
Close --> End(["Done"])
```

**Diagram sources**
- [init_db.py](file://app/db/init_db.py#L1-L27)
- [base.py](file://app/db/base.py#L1-L9)

**Section sources**
- [init_db.py](file://app/db/init_db.py#L1-L27)
- [base.py](file://app/db/base.py#L1-L9)

### Model Definitions and Relationships

#### User
- Identity and authentication fields with role enumeration.
- One-to-one relationship with Driver via back_populates.

**Section sources**
- [user.py](file://app/models/user.py#L1-L24)

#### Driver
- Profile, verification, status, and location fields.
- Foreign key to User; relationships to Assignment and FairnessMetric.

**Section sources**
- [driver.py](file://app/models/driver.py#L1-L44)

#### Delivery
- Pickup/delivery coordinates, package details, constraints, floors, elevator availability, status timestamps, and customer info.
- Relationship to Assignment.

**Section sources**
- [delivery.py](file://app/models/delivery.py#L1-L64)

#### Assignment
- Links Driver and Delivery with status timestamps, difficulty and fairness metrics, pay components, explanations, and actual vs estimated outcomes.
- Relationships to Driver and Delivery.

**Section sources**
- [assignment.py](file://app/models/assignment.py#L1-L63)

#### FairnessMetric
- Periodic metrics for a driver including counts, totals, difficulty distribution, fatigue score, fairness index, and metadata.

**Section sources**
- [fairness_metric.py](file://app/models/fairness_metric.py#L1-L51)

#### AuditLog
- Audit actions and severity, contextual identifiers, details, bias and fairness impact, system metadata, and timestamps.

**Section sources**
- [audit_log.py](file://app/models/audit_log.py#L1-L52)

### CRUD Operations and Transaction Handling
- Generic CRUDBase supports get, get_multi, create, update, and remove with explicit commit and refresh cycles.
- Domain-specific CRUD classes add convenience methods (e.g., authentication, pending deliveries, available drivers, recent assignments).
- Transactions are managed by committing after mutating operations; sessions should be closed after use.

```mermaid
classDiagram
class CRUDBase~ModelType, CreateSchemaType, UpdateSchemaType~ {
+get(db, id)
+get_multi(db, skip, limit)
+create(db, obj_in)
+update(db, db_obj, obj_in)
+remove(db, id)
}
class CRUDUser {
+get_by_email(db, email)
+create(db, obj_in)
+update(db, db_obj, obj_in)
+authenticate(db, email, password)
+is_active(user)
+is_superuser(user)
}
class CRUDDelivery {
+get_pending_deliveries(db)
+get_by_status(db, status)
+update_status(db, delivery_id, status)
}
class CRUDDriver {
+get_by_user_id(db, user_id)
+get_available_drivers(db)
+get_by_phone(db, phone)
+update_location(db, driver_id, lat, lon)
+update_status(db, driver_id, status)
}
class CRUDAssignment {
+get_by_driver(db, driver_id)
+get_by_delivery(db, delivery_id)
+get_recent_assignments(db, driver_id, days)
+get_active_assignments(db, driver_id)
+complete_assignment(db, assignment_id, actual_duration, actual_distance, driver_rating)
}
CRUDUser --> CRUDBase : "extends"
CRUDDelivery --> CRUDBase : "extends"
CRUDDriver --> CRUDBase : "extends"
CRUDAssignment --> CRUDBase : "extends"
```

**Diagram sources**
- [base.py](file://app/crud/base.py#L1-L55)
- [crud_user.py](file://app/crud/crud_user.py#L1-L51)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L1-L27)
- [crud_driver.py](file://app/crud/crud_driver.py#L1-L43)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L1-L56)

**Section sources**
- [base.py](file://app/crud/base.py#L1-L55)
- [crud_user.py](file://app/crud/crud_user.py#L1-L51)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L1-L27)
- [crud_driver.py](file://app/crud/crud_driver.py#L1-L43)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L1-L56)

### Relationship Queries and Examples
- Fetch a user by email and update their profile; if password is included, hash before persisting.
- Retrieve pending deliveries and update status atomically.
- Get available and verified drivers for dispatch.
- Query recent or active assignments for a driver and mark completion with actual metrics.

These patterns leverage the CRUD classes and SQLAlchemy ORM to compose queries and manage transactions.

**Section sources**
- [crud_user.py](file://app/crud/crud_user.py#L1-L51)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L1-L27)
- [crud_driver.py](file://app/crud/crud_driver.py#L1-L43)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L1-L56)

## Dependency Analysis
The following diagram shows how models, base, sessions, and CRUD classes depend on each other and on the engine.

```mermaid
graph LR
BaseClass["Base (declarative)"] --> Models["Models"]
Models --> CRUD["CRUD Classes"]
Session["SessionLocal"] --> Models
Engine["SQLAlchemy Engine"] --> Session
Init["init_db"] --> Engine
Init --> Models
BaseReg["Model Registry"] --> Models
```

**Diagram sources**
- [base_class.py](file://app/db/base_class.py#L1-L12)
- [base.py](file://app/db/base.py#L1-L9)
- [session.py](file://app/db/session.py#L1-L15)
- [init_db.py](file://app/db/init_db.py#L1-L27)
- [base.py](file://app/crud/base.py#L1-L55)

**Section sources**
- [base_class.py](file://app/db/base_class.py#L1-L12)
- [base.py](file://app/db/base.py#L1-L9)
- [session.py](file://app/db/session.py#L1-L15)
- [init_db.py](file://app/db/init_db.py#L1-L27)
- [base.py](file://app/crud/base.py#L1-L55)

## Performance Considerations
- Connection pooling and pre-ping: The engine is configured with pre-ping to detect dead connections and recycle them, reducing failures under load.
- Session lifecycle: Use short-lived sessions per operation or request; avoid long-running sessions to prevent memory growth and stale state.
- Indexes: Ensure primary keys and frequently filtered columns (foreign keys, enums, timestamps) are indexed. Consider adding composite indexes for common query patterns (e.g., driver_id + status).
- Query granularity: Prefer fetching only required columns and using filters to minimize result sets.
- Batch operations: For bulk inserts/updates, use bulk methods to reduce round-trips.
- Caching: Integrate Redis for hot data to reduce database load where appropriate.
- Transactions: Keep transactions small and short; commit early to release locks promptly.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Connection failures: Verify the database URI and network connectivity; ensure the database is reachable and credentials are correct.
- Dead connections: Confirm pool_pre_ping is enabled; this helps detect and replace broken connections.
- Schema mismatches: If tables are missing or outdated, run migrations or call create_all during initialization.
- Transaction errors: Wrap operations in try/except blocks, rollback on failure, and ensure sessions are closed.
- Seeding issues: Confirm FIRST_SUPERUSER and FIRST_SUPERUSER_PASSWORD are set; verify the seed runs after tables are created.

**Section sources**
- [session.py](file://app/db/session.py#L1-L15)
- [init_db.py](file://app/db/init_db.py#L1-L27)

## Conclusion
The database layer leverages a clean separation of concerns: a shared declarative base, a robust session factory with connection pooling, a comprehensive set of models with explicit relationships, and standardized CRUD helpers. Initialization ensures schema readiness and baseline data. Following the recommended transaction and lifecycle practices will help maintain reliability and performance.