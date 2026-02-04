# CRUD Operations and Data Access

<cite>
**Referenced Files in This Document**
- [base.py](file://app/crud/base.py)
- [crud_user.py](file://app/crud/crud_user.py)
- [crud_delivery.py](file://app/crud/crud_delivery.py)
- [crud_assignment.py](file://app/crud/crud_assignment.py)
- [crud_audit_log.py](file://app/crud/crud_audit_log.py)
- [session.py](file://app/db/session.py)
- [base.py](file://app/db/base.py)
- [base_class.py](file://app/db/base_class.py)
- [init_db.py](file://app/db/init_db.py)
- [config.py](file://app/core/config.py)
- [user.py](file://app/models/user.py)
- [delivery.py](file://app/models/delivery.py)
- [audit_log.py](file://app/models/audit_log.py)
- [user.py](file://app/schemas/user.py)
- [delivery.py](file://app/schemas/delivery.py)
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
This document explains the CRUD operations and data access patterns in the OmniFair AI system. It covers the generic base CRUD implementation, specialized entity implementations, database session and Redis integration, transaction handling, validation strategies, audit logging, and role-aware access patterns. The goal is to provide a clear understanding of how data is created, read, updated, deleted, queried, and audited across the system.

## Project Structure
The data access layer is organized around a generic base class and per-entity specialized CRUD classes. Models define the persistent entities, schemas define validation and serialization, and sessions manage database connections and Redis caching.

```mermaid
graph TB
subgraph "CRUD Layer"
B["CRUDBase<br/>Generic CRUD"]
CU["CRUDUser"]
CD["CRUDDelivery"]
CA["CRUDAssignment"]
CAL["CRUDAuditLog"]
end
subgraph "Models"
MU["User"]
MD["Delivery"]
MA["Assignment"]
MAL["AuditLog"]
end
subgraph "Schemas"
SU["UserCreate/UserUpdate"]
SD["DeliveryCreate/DeliveryUpdate"]
end
subgraph "DB & Config"
S["SessionLocal"]
E["Engine"]
R["Redis Client"]
CFG["Settings"]
end
B --> MU
B --> MD
B --> MA
B --> MAL
CU --> MU
CD --> MD
CA --> MA
CAL --> MAL
S --> E
R --> CFG
CFG --> E
CFG --> R
```

**Diagram sources**
- [base.py](file://app/crud/base.py#L11-L55)
- [crud_user.py](file://app/crud/crud_user.py#L8-L51)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L7-L27)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [crud_audit_log.py](file://app/crud/crud_audit_log.py#L8-L29)
- [user.py](file://app/models/user.py#L15-L24)
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [audit_log.py](file://app/models/audit_log.py#L22-L52)
- [session.py](file://app/db/session.py#L6-L15)
- [config.py](file://app/core/config.py#L23-L46)

**Section sources**
- [base.py](file://app/crud/base.py#L1-L55)
- [session.py](file://app/db/session.py#L1-L15)
- [config.py](file://app/core/config.py#L1-L55)

## Core Components
- Generic base CRUD: Provides standardized methods for retrieving single and multiple records, creating, updating, and deleting records. It uses SQLAlchemy sessions and Pydantic encoders for data conversion.
- Specialized CRUD classes: Extend the base class to add entity-specific queries, convenience methods, and validation logic tailored to each domain entity.
- Database session and Redis: Centralized session factory and Redis client configured via settings.
- Models and schemas: Strongly typed ORM models and Pydantic schemas for validation and serialization.

Key capabilities:
- Generic create/read/update/delete with optional pagination and filtering helpers in specialized classes.
- Transaction boundaries via commit/refresh semantics.
- Pre-save hashing for passwords and post-load transformations for sensitive fields.
- Audit log queries for actions, severity, recency, bias thresholds, and driver-scoped logs.

**Section sources**
- [base.py](file://app/crud/base.py#L11-L55)
- [crud_user.py](file://app/crud/crud_user.py#L8-L51)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L7-L27)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [crud_audit_log.py](file://app/crud/crud_audit_log.py#L8-L29)
- [session.py](file://app/db/session.py#L6-L15)
- [config.py](file://app/core/config.py#L23-L46)

## Architecture Overview
The data access architecture follows a layered pattern:
- API handlers depend on specialized CRUD classes.
- CRUD classes operate on SQLAlchemy models via sessions.
- Sessions are created from a shared engine and Redis client configured centrally.
- Models inherit from a declarative base that auto-generates table names.
- Schemas enforce validation and enable safe serialization.

```mermaid
sequenceDiagram
participant API as "API Handler"
participant CRUD as "CRUD Class"
participant DB as "SQLAlchemy Session"
participant Model as "ORM Model"
API->>CRUD : "create(obj_in)"
CRUD->>DB : "add(model_instance)"
DB-->>CRUD : "commit()"
CRUD->>DB : "refresh(instance)"
DB-->>CRUD : "instance"
CRUD-->>API : "instance"
API->>CRUD : "get(id)"
CRUD->>DB : "query(Model).filter(...).first()"
DB-->>CRUD : "instance or None"
CRUD-->>API : "instance or None"
```

**Diagram sources**
- [base.py](file://app/crud/base.py#L15-L29)
- [session.py](file://app/db/session.py#L6-L7)

## Detailed Component Analysis

### Generic Base CRUD Implementation
The base class encapsulates common CRUD operations:
- Retrieve by ID and paginated lists.
- Create from validated schema input.
- Update either from a dictionary or schema, excluding unset fields.
- Delete by ID.

```mermaid
classDiagram
class CRUDBase {
+get(db, id) ModelType?
+get_multi(db, skip, limit) ModelType[]
+create(db, obj_in) ModelType
+update(db, db_obj, obj_in) ModelType
+remove(db, id) ModelType
}
class User
class Delivery
class Assignment
class AuditLog
CRUDBase <|-- CRUDUser
CRUDBase <|-- CRUDDelivery
CRUDBase <|-- CRUDAssignment
CRUDBase <|-- CRUDAuditLog
CRUDUser --> User : "operates on"
CRUDDelivery --> Delivery : "operates on"
CRUDAssignment --> Assignment : "operates on"
CRUDAuditLog --> AuditLog : "operates on"
```

**Diagram sources**
- [base.py](file://app/crud/base.py#L11-L55)
- [crud_user.py](file://app/crud/crud_user.py#L8-L51)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L7-L27)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)
- [crud_audit_log.py](file://app/crud/crud_audit_log.py#L8-L29)

**Section sources**
- [base.py](file://app/crud/base.py#L11-L55)

### User CRUD: Authentication, Role Checks, and Password Hashing
- Custom retrieval by email.
- Creation with hashed password.
- Update with optional password hashing.
- Authentication helper verifies credentials against hashed passwords.
- Role checks for activity and superuser status.

```mermaid
sequenceDiagram
participant API as "API Handler"
participant UC as "CRUDUser"
participant DB as "SQLAlchemy Session"
participant SEC as "Security"
API->>UC : "authenticate(email, password)"
UC->>DB : "get_by_email(email)"
DB-->>UC : "User or None"
UC->>SEC : "verify_password(password, hashed)"
SEC-->>UC : "bool"
UC-->>API : "User or None"
```

**Diagram sources**
- [crud_user.py](file://app/crud/crud_user.py#L37-L43)
- [user.py](file://app/models/user.py#L15-L24)
- [user.py](file://app/schemas/user.py#L13-L20)

**Section sources**
- [crud_user.py](file://app/crud/crud_user.py#L8-L51)
- [user.py](file://app/models/user.py#L15-L24)
- [user.py](file://app/schemas/user.py#L13-L33)

### Delivery CRUD: Status Queries and Convenience Updates
- Retrieve pending deliveries and filter by status.
- Update status with a dedicated method.
- Pagination supported via generic get_multi.

```mermaid
flowchart TD
Start(["Update Delivery Status"]) --> Load["Load Delivery by ID"]
Load --> Exists{"Exists?"}
Exists --> |No| ReturnNone["Return None"]
Exists --> |Yes| SetStatus["Set status"]
SetStatus --> Commit["Commit transaction"]
Commit --> Refresh["Refresh instance"]
Refresh --> Done(["Return updated Delivery"])
ReturnNone --> Done
```

**Diagram sources**
- [crud_delivery.py](file://app/crud/crud_delivery.py#L16-L25)

**Section sources**
- [crud_delivery.py](file://app/crud/crud_delivery.py#L7-L27)
- [delivery.py](file://app/models/delivery.py#L24-L64)
- [delivery.py](file://app/schemas/delivery.py#L29-L44)

### Assignment CRUD: Driver and Recent Activity Queries
- Retrieve assignments by driver or delivery.
- Filter recent assignments within a time window.
- Filter active assignments by status set.
- Complete an assignment with metrics and timestamps.

```mermaid
flowchart TD
Start(["Complete Assignment"]) --> Find["Find Assignment by ID"]
Find --> Found{"Found?"}
Found --> |No| Exit["Return None"]
Found --> |Yes| Mark["Set status to COMPLETED"]
Mark --> Tstamp["Set completed_at to now"]
Tstamp --> Metrics["Set actual_duration and actual_distance"]
Metrics --> Rating{"Has driver_rating?"}
Rating --> |Yes| SetRating["Set driver_rating"]
Rating --> |No| SkipRating["Skip"]
SetRating --> Persist["Commit and refresh"]
SkipRating --> Persist
Persist --> Exit
```

**Diagram sources**
- [crud_assignment.py](file://app/crud/crud_assignment.py#L34-L54)

**Section sources**
- [crud_assignment.py](file://app/crud/crud_assignment.py#L8-L56)

### Audit Log CRUD: Filtering and Bias Tracking
- Filter by action type and severity.
- Retrieve recent logs within a configurable window.
- Retrieve bias alerts above a threshold.
- Filter by driver ID.

```mermaid
flowchart TD
Start(["Get Bias Alerts"]) --> Query["Query AuditLog with bias_score >= threshold"]
Query --> Order["Order by created_at desc"]
Order --> Limit["Limit by recency if needed"]
Limit --> Return(["Return List[AuditLog]"])
```

**Diagram sources**
- [crud_audit_log.py](file://app/crud/crud_audit_log.py#L21-L24)
- [audit_log.py](file://app/models/audit_log.py#L22-L52)

**Section sources**
- [crud_audit_log.py](file://app/crud/crud_audit_log.py#L8-L29)
- [audit_log.py](file://app/models/audit_log.py#L6-L52)

### Data Validation and Transformation
- Pre-save validation and transformation:
  - User creation hashes the password before persisting.
  - User updates hash a new password if provided.
- Post-load transformations:
  - Schemas enable ORM mode for safe serialization and deserialization.
- Schema-driven updates:
  - Update methods exclude unset fields to avoid unintended resets.

**Section sources**
- [crud_user.py](file://app/crud/crud_user.py#L12-L35)
- [user.py](file://app/schemas/user.py#L13-L33)

### Bulk Operations and Efficient Querying
- Paginated reads: The base class supports offset/limit for scalable listing.
- Entity-specific filters: Specialized classes add targeted filters (by status, recent windows, driver).
- Efficient updates: Dedicated methods update only required fields and commit once.

Note: There is no explicit bulk insert or batch update implementation in the referenced files. For high-volume writes, consider extending the base class with batch operations.

**Section sources**
- [base.py](file://app/crud/base.py#L18-L21)
- [crud_delivery.py](file://app/crud/crud_delivery.py#L8-L14)
- [crud_assignment.py](file://app/crud/crud_assignment.py#L15-L32)

### Database Session Management and Transactions
- Engine and session factory are created from settings.
- Sessions are used to execute queries and mutations.
- Transactions are committed per operation; instances are refreshed after write operations.

```mermaid
sequenceDiagram
participant Caller as "Caller"
participant Session as "SessionLocal"
participant Engine as "Engine"
participant DB as "Database"
Caller->>Session : "create session"
Session->>Engine : "bind"
Caller->>DB : "execute query/mutation"
DB-->>Caller : "result"
Caller->>DB : "commit()"
Caller->>DB : "refresh(instance)"
Caller-->>Caller : "return"
```

**Diagram sources**
- [session.py](file://app/db/session.py#L6-L7)
- [base.py](file://app/crud/base.py#L23-L29)

**Section sources**
- [session.py](file://app/db/session.py#L1-L15)
- [base.py](file://app/crud/base.py#L23-L54)

### Redis Integration for Caching
- Redis client is initialized with host, port, and db from settings.
- While the base CRUD does not implement caching, the Redis client is available for caching strategies (e.g., caching frequent reads, rate limiting, or derived metrics).

```mermaid
graph LR
CFG["Settings"] --> R["Redis Client"]
R --> APP["Application Cache Layer"]
```

**Diagram sources**
- [config.py](file://app/core/config.py#L42-L46)
- [session.py](file://app/db/session.py#L9-L15)

**Section sources**
- [config.py](file://app/core/config.py#L42-L46)
- [session.py](file://app/db/session.py#L9-L15)

### Audit Trail and Change Tracking
- AuditLog model captures actions, severity, affected entities, inputs/outputs, reasoning, bias/fairness metrics, and timestamps.
- Specialized queries support filtering by action, severity, recency, bias threshold, and driver.
- These queries enable dashboards and compliance reporting.

```mermaid
erDiagram
AUDIT_LOG {
int id PK
enum action
enum severity
int user_id
int driver_id
int delivery_id
int assignment_id
text description
json inputs
json outputs
text reasoning
float bias_score
text fairness_impact
string system_version
string model_version
string ip_address
string user_agent
timestamptz created_at
}
```

**Diagram sources**
- [audit_log.py](file://app/models/audit_log.py#L22-L52)

**Section sources**
- [audit_log.py](file://app/models/audit_log.py#L6-L52)
- [crud_audit_log.py](file://app/crud/crud_audit_log.py#L8-L29)

### Data Access Patterns by Role
- User roles include admin, dispatcher, and driver.
- Authentication and authorization are enforced at the API layer; the CRUD layer focuses on data operations.
- Role checks are exposed via helper methods on the user CRUD for downstream authorization decisions.

```mermaid
classDiagram
class UserRole {
+ADMIN
+DISPATCHER
+DRIVER
}
class User {
+role : UserRole
+is_active : bool
+is_superuser : bool
}
class CRUDUser {
+is_active(user) : bool
+is_superuser(user) : bool
}
CRUDUser --> User : "operates on"
User --> UserRole : "has"
```

**Diagram sources**
- [user.py](file://app/models/user.py#L10-L21)
- [crud_user.py](file://app/crud/crud_user.py#L45-L49)

**Section sources**
- [user.py](file://app/models/user.py#L10-L21)
- [crud_user.py](file://app/crud/crud_user.py#L45-L49)

## Dependency Analysis
The system exhibits clean separation of concerns:
- CRUD classes depend on models and schemas.
- Session factory and Redis client are injected via settings.
- Models inherit from a shared declarative base.

```mermaid
graph TB
CFG["Settings"] --> ENG["Engine"]
CFG --> REDIS["Redis Client"]
ENG --> SESS["SessionLocal"]
SESS --> CRUD["CRUD Classes"]
CRUD --> MODELS["ORM Models"]
CRUD --> SCHEMAS["Pydantic Schemas"]
```

**Diagram sources**
- [config.py](file://app/core/config.py#L23-L46)
- [session.py](file://app/db/session.py#L6-L15)
- [base.py](file://app/crud/base.py#L1-L10)

**Section sources**
- [config.py](file://app/core/config.py#L23-L46)
- [session.py](file://app/db/session.py#L6-L15)
- [base.py](file://app/crud/base.py#L1-L10)

## Performance Considerations
- Prefer filtered queries in specialized CRUD classes to reduce result sets.
- Use pagination for listing endpoints to avoid large payloads.
- Batch operations are not present; consider adding bulk insert/update methods for high-throughput scenarios.
- Leverage Redis caching for frequently accessed data to reduce database load.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Authentication failures: Verify hashed password verification and that the user exists.
- Update resets unintended fields: Ensure updates exclude unset fields and handle sensitive fields (like password) appropriately.
- Transaction errors: Confirm commits occur after adds and refreshes are called post-write.
- Missing tables: Initialize database tables using the provided initialization routine.

**Section sources**
- [crud_user.py](file://app/crud/crud_user.py#L37-L43)
- [base.py](file://app/crud/base.py#L31-L49)
- [init_db.py](file://app/db/init_db.py#L8-L27)

## Conclusion
The OmniFair AI system implements a robust, extensible CRUD layer built on SQLAlchemy and Pydantic. The generic base class ensures consistency, while specialized implementations add domain-specific queries and validations. Sessions and Redis are centrally configured, and audit logging supports compliance and fairness monitoring. Extending the base class with bulk operations and Redis caching would further improve throughput and scalability.

## Appendices

### Initialization and First Superuser
- Database initialization creates tables and seeds a first superuser if not present.

**Section sources**
- [init_db.py](file://app/db/init_db.py#L8-L27)

### Declarative Base and Table Naming
- Models inherit from a shared declarative base that auto-generates table names.

**Section sources**
- [base_class.py](file://app/db/base_class.py#L4-L12)