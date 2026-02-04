# Database Schema Design

<cite>
**Referenced Files in This Document**
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py)
- [database.py](file://backend/app/db/database.py)
- [base.py](file://backend/app/db/base.py)
- [init_db.py](file://backend/app/db/init_db.py)
- [config.py](file://backend/app/core/config.py)
- [env.py](file://backend/alembic/env.py)
- [alembic.ini](file://backend/alembic.ini)
- [user.py](file://backend/app/models/user.py)
- [driver.py](file://backend/app/models/driver.py)
- [delivery.py](file://backend/app/models/delivery.py)
- [route.py](file://backend/app/models/route.py)
- [audit_log.py](file://backend/app/models/audit_log.py)
- [session.py](file://app/db/session.py)
- [base_class.py](file://app/db/base_class.py)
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
This document provides comprehensive database schema documentation for the OmniFair AI system. It covers the complete database structure, including table definitions, column specifications, data types, and design rationale. It also documents database connection configuration, session management, connection pooling strategies, SQLAlchemy declarative base configuration, metadata handling, initialization procedures, connection string formats, environment-specific configurations, performance considerations, and schema evolution patterns using Alembic migrations.

## Project Structure
The database layer is organized around SQLAlchemy models, Alembic migrations, and configuration-driven connections. The initial schema is defined via an Alembic migration, while runtime database configuration and sessions are handled by the application’s database module. Models define entities and relationships, and Alembic manages schema evolution.

```mermaid
graph TB
subgraph "Application Layer"
CFG["Settings (config.py)"]
DBMOD["Database Module (database.py)"]
MODELS["SQLAlchemy Models<br/>user.py, driver.py, delivery.py, route.py, audit_log.py"]
BASE["Declarative Base (base.py)"]
INIT["Init Script (init_db.py)"]
end
subgraph "Alembic Migration System"
ENV["Alembic Env (env.py)"]
MIG["Initial Migration (001_initial_schema.py)"]
ALEMBICINI["Alembic Config (alembic.ini)"]
end
subgraph "External Services"
PG["PostgreSQL Database"]
RD["Redis Cache"]
end
CFG --> DBMOD
DBMOD --> PG
DBMOD --> RD
MODELS --> BASE
BASE --> DBMOD
INIT --> DBMOD
ENV --> BASE
ENV --> CFG
MIG --> ENV
ALEMBICINI --> ENV
```

**Diagram sources**
- [config.py](file://backend/app/core/config.py#L1-L63)
- [database.py](file://backend/app/db/database.py#L1-L37)
- [base.py](file://backend/app/db/base.py#L1-L12)
- [init_db.py](file://backend/app/db/init_db.py#L1-L232)
- [env.py](file://backend/alembic/env.py#L1-L86)
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L1-L178)
- [alembic.ini](file://backend/alembic.ini#L1-L113)

**Section sources**
- [config.py](file://backend/app/core/config.py#L1-L63)
- [database.py](file://backend/app/db/database.py#L1-L37)
- [base.py](file://backend/app/db/base.py#L1-L12)
- [init_db.py](file://backend/app/db/init_db.py#L1-L232)
- [env.py](file://backend/alembic/env.py#L1-L86)
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L1-L178)
- [alembic.ini](file://backend/alembic.ini#L1-L113)

## Core Components
- Initial schema definition: Defines users, drivers, routes, deliveries, and audit logs with appropriate data types, constraints, and indexes.
- Database configuration and sessions: Creates the SQLAlchemy engine, session factory, and Redis client, with connection pooling and pre-ping enabled.
- Declarative base: Centralizes model registration for Alembic detection.
- Initialization script: Seeds the database with sample users, drivers, and deliveries.
- Alembic environment: Integrates configuration and metadata for offline/online migrations.
- Environment configuration: Provides DATABASE_URL and REDIS_URL for connecting to PostgreSQL and Redis.

**Section sources**
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L19-L178)
- [database.py](file://backend/app/db/database.py#L12-L37)
- [base.py](file://backend/app/db/base.py#L7-L12)
- [init_db.py](file://backend/app/db/init_db.py#L15-L232)
- [env.py](file://backend/alembic/env.py#L32-L86)
- [config.py](file://backend/app/core/config.py#L29-L33)

## Architecture Overview
The database architecture centers on PostgreSQL for persistent storage and Redis for caching. SQLAlchemy handles ORM mapping, while Alembic manages schema evolution. Sessions are scoped per request and closed after use. The configuration module supplies connection URLs and environment-specific settings.

```mermaid
sequenceDiagram
participant App as "FastAPI App"
participant DB as "Database Module (database.py)"
participant Engine as "SQLAlchemy Engine"
participant Pool as "Connection Pool"
participant PG as "PostgreSQL"
participant Redis as "Redis Cache"
App->>DB : Request dependency (get_db())
DB->>Engine : Create session via SessionLocal()
Engine->>Pool : Acquire connection
Pool->>PG : Execute SQL
PG-->>Pool : Results
Pool-->>Engine : Return connection
Engine-->>DB : Session ready
DB-->>App : Yield session for request
App->>DB : Close session (db.close())
```

**Diagram sources**
- [database.py](file://backend/app/db/database.py#L27-L37)

**Section sources**
- [database.py](file://backend/app/db/database.py#L12-L37)

## Detailed Component Analysis

### Initial Schema Version (001_initial_schema.py)
The initial migration creates five core tables with primary keys, foreign keys, indexes, enums, timestamps, and JSON fields for flexibility. It establishes referential integrity and performance-oriented indexes.

- Users table
  - Columns: id (primary key), email (unique, indexed), username (unique, indexed), hashed_password, full_name, role (enum), is_active, is_verified, created_at, updated_at.
  - Indexes: ix_users_email, ix_users_id, ix_users_username.
  - Rationale: Supports authentication and authorization with unique identifiers and role-based access.

- Drivers table
  - Columns: id (primary key), user_id (foreign key to users), license_number (unique, indexed), vehicle_type, vehicle_capacity, metrics (total_deliveries, total_distance, total_earnings, average_rating), workload scores (current, weekly, monthly), availability, current_location_lat/lng, performance_features (JSON), fairness_adjustments (JSON), timestamps.
  - Indexes: ix_drivers_id, ix_drivers_license_number, ix_drivers_user_id (unique).
  - Rationale: Tracks driver profiles, availability, performance, and ML-related features.

- Routes table
  - Columns: id (primary key), driver_id (foreign key to drivers), name, status (enum), metrics (total_distance, estimated_duration, total_deliveries, average_difficulty, workload_score, fairness_score), optimization data (algorithm, parameters, alternative_assignments), financial totals, explanations, timestamps.
  - Indexes: ix_routes_id.
  - Rationale: Encapsulates optimized delivery routes with fairness and performance metrics.

- Deliveries table
  - Columns: id (primary key), driver_id (foreign key to drivers), route_id (foreign key to routes), locations (pickup/delivery addresses and coordinates), customer info, package details, scheduling, status/priority (enums), difficulty factors (base_distance, estimated_difficulty, traffic/weather/final_difficulty), payments (base_pay, difficulty_bonus, fairness_adjustment, total_pay), ML fields (ml_effort_prediction, ml_confidence, shap_explanation), timestamps.
  - Indexes: ix_deliveries_id.
  - Rationale: Captures end-to-end delivery details, fairness adjustments, and ML explanations.

- Audit logs table
  - Columns: id (primary key), action (enum), entity_type/entity_id, user_id (foreign key to users), user_role, decision/result JSON, explanations, fairness metrics, ML context (features, predictions, SHAP values), system parameters, metadata (IP, user agent, session_id), created_at.
  - Indexes: ix_audit_logs_id.
  - Rationale: Comprehensive audit trail for decisions, fairness, ML, and system events.

Downgrade procedure reverses creation order to maintain referential integrity.

**Section sources**
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L19-L178)

### Database Configuration and Session Management
- Connection configuration
  - PostgreSQL engine configured with DATABASE_URL from settings.
  - Connection pooling: pool_pre_ping=True ensures liveness checks; pool_recycle=300 recycles connections periodically.
  - Echo disabled for production; can be enabled for debugging.
- Session management
  - SessionLocal factory bound to the engine.
  - get_db dependency yields a session per request and closes it in a finally block.
- Redis integration
  - Redis client created from REDIS_URL for caching.

**Section sources**
- [database.py](file://backend/app/db/database.py#L12-L37)
- [config.py](file://backend/app/core/config.py#L29-L33)

### SQLAlchemy Declarative Base and Metadata
- Declarative base
  - Base class instantiated in database module.
  - Model imports included in base.py to ensure Alembic detects models.
- Metadata handling
  - Alembic env.py sets target_metadata to Base.metadata for migration generation and application.

**Section sources**
- [database.py](file://backend/app/db/database.py#L22-L22)
- [base.py](file://backend/app/db/base.py#L7-L12)
- [env.py](file://backend/alembic/env.py#L23-L25)

### Database Initialization Procedures
- init_db script
  - Initializes database with sample users, drivers, and deliveries.
  - Uses SessionLocal for transactional operations with commit/rollback semantics.
  - Logs successes and failures.
- Seed data
  - Sample users with roles (ADMIN, DISPATCHER, DRIVER).
  - Driver profiles linked to users with vehicle and location data.
  - Sample deliveries with addresses, weights, priorities, and derived metrics.

**Section sources**
- [init_db.py](file://backend/app/db/init_db.py#L15-L232)

### Connection String Formats and Environment-Specific Configurations
- DATABASE_URL format
  - PostgreSQL connection string with user, password, host, port, and database name.
- Environment loading
  - Settings loaded from .env file with UTF-8 encoding and case sensitivity.
- Alembic configuration
  - alembic.ini defines sqlalchemy.url and logging configuration.
  - env.py reads DATABASE_URL from settings for migrations.

**Section sources**
- [config.py](file://backend/app/core/config.py#L30-L30)
- [alembic.ini](file://backend/alembic.ini#L61-L61)
- [env.py](file://backend/alembic/env.py#L32-L33)

### Schema Evolution Patterns Using Alembic
- Offline/Online migrations
  - env.py supports offline mode with a URL and online mode with an Engine and connection.
  - target_metadata set to Base.metadata for model detection.
- Migration execution
  - run_migrations_offline and run_migrations_online handle transaction boundaries and run_migrations invocation.
- Version management
  - Initial migration (001) defines the baseline schema; subsequent migrations can extend it.

**Section sources**
- [env.py](file://backend/alembic/env.py#L35-L86)
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L1-L178)

### Entity Relationship Model
The following ER diagram maps the five core entities and their relationships.

```mermaid
erDiagram
USERS {
integer id PK
string email UK
string username UK
string hashed_password
string full_name
enum role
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
string entity_type
integer entity_id
integer user_id FK
string user_role
json decision_data
json result_data
string explanation
json fairness_metrics
json ml_features
json ml_predictions
json shap_values
string algorithm_version
string model_version
json system_parameters
string ip_address
string user_agent
string session_id
timestamptz created_at
}
USERS ||--o| DRIVERS : "has one driver profile"
DRIVERS ||--o{ ROUTES : "owns"
DRIVERS ||--o{ DELIVERIES : "assigns"
ROUTES ||--o{ DELIVERIES : "contains"
USERS ||--o{ AUDIT_LOGS : "involved in"
```

**Diagram sources**
- [user.py](file://backend/app/models/user.py#L16-L29)
- [driver.py](file://backend/app/models/driver.py#L11-L47)
- [route.py](file://backend/app/models/route.py#L18-L61)
- [delivery.py](file://backend/app/models/delivery.py#L25-L85)
- [audit_log.py](file://backend/app/models/audit_log.py#L21-L58)

## Dependency Analysis
This section maps dependencies among database components and highlights coupling and cohesion.

```mermaid
graph TB
CFG["Settings (config.py)"]
DBMOD["Database Module (database.py)"]
SES["Session Factory (session.py)"]
BASE["Base (base.py)"]
ENV["Alembic Env (env.py)"]
MIG["Migration 001 (001_initial_schema.py)"]
ALEMBICINI["Alembic Ini (alembic.ini)"]
CFG --> DBMOD
DBMOD --> BASE
BASE --> ENV
ENV --> MIG
ALEMBICINI --> ENV
SES --> CFG
```

**Diagram sources**
- [config.py](file://backend/app/core/config.py#L29-L33)
- [database.py](file://backend/app/db/database.py#L10-L10)
- [session.py](file://app/db/session.py#L4-L4)
- [base.py](file://backend/app/db/base.py#L5-L5)
- [env.py](file://backend/alembic/env.py#L11-L12)
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L1-L16)
- [alembic.ini](file://backend/alembic.ini#L61-L61)

**Section sources**
- [config.py](file://backend/app/core/config.py#L29-L33)
- [database.py](file://backend/app/db/database.py#L10-L10)
- [session.py](file://app/db/session.py#L4-L4)
- [base.py](file://backend/app/db/base.py#L5-L5)
- [env.py](file://backend/alembic/env.py#L11-L12)
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L1-L16)
- [alembic.ini](file://backend/alembic.ini#L61-L61)

## Performance Considerations
- Indexing strategies
  - Unique indexes on user email and username, driver license_number, and driver user_id reduce lookup costs and enforce uniqueness.
  - Generic indexes on primary keys improve join and filter performance.
- Connection pooling
  - pool_pre_ping=True prevents stale connections from being reused.
  - pool_recycle=300 ensures periodic recycling to mitigate long-lived connection issues.
- Query optimization
  - Use filtered queries with indexed columns (email, username, license_number).
  - Prefer bulk operations for seeding and batch updates.
- Connection limits
  - Tune pool_size and max_overflow in production deployments based on workload and database capacity.
- JSON fields
  - Store flexible ML and fairness data in JSON columns; consider normalized tables if frequent structured queries emerge.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Connection issues
  - Verify DATABASE_URL format and credentials.
  - Ensure PostgreSQL is reachable on the specified host/port.
- Migration errors
  - Confirm Alembic env.py reads DATABASE_URL from settings.
  - Run migrations offline or online depending on deployment mode.
- Session lifecycle
  - Ensure get_db dependency is used so sessions are closed after requests.
- Initialization failures
  - Check init_db logs for exceptions and confirm database connectivity.

**Section sources**
- [config.py](file://backend/app/core/config.py#L30-L30)
- [env.py](file://backend/alembic/env.py#L32-L33)
- [database.py](file://backend/app/db/database.py#L27-L37)
- [init_db.py](file://backend/app/db/init_db.py#L33-L36)

## Conclusion
The OmniFair AI database schema establishes a robust foundation for user management, driver tracking, route optimization, delivery orchestration, and comprehensive audit logging. The design leverages SQLAlchemy ORM, Alembic migrations, and environment-driven configuration to support scalable development and deployment. Performance is addressed through strategic indexing, connection pooling, and JSON-based flexibility for evolving ML and fairness features.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Appendix A: Model Class Relationships
```mermaid
classDiagram
class User {
+integer id
+string email
+string username
+string hashed_password
+string full_name
+UserRole role
+boolean is_active
+boolean is_verified
+timestamptz created_at
+timestamptz updated_at
}
class Driver {
+integer id
+integer user_id
+string license_number
+string vehicle_type
+float vehicle_capacity
+integer total_deliveries
+float total_distance
+float total_earnings
+float average_rating
+float current_workload_score
+float weekly_workload_score
+float monthly_workload_score
+boolean is_available
+float current_location_lat
+float current_location_lng
+json performance_features
+json fairness_adjustments
+timestamptz created_at
+timestamptz updated_at
+User user
+Delivery[] deliveries
}
class Route {
+integer id
+integer driver_id
+string name
+RouteStatus status
+float total_distance
+integer estimated_duration
+integer total_deliveries
+float average_difficulty
+float workload_score
+float fairness_score
+string optimization_algorithm
+json optimization_parameters
+json alternative_assignments
+float total_base_pay
+float total_bonuses
+float total_pay
+string assignment_explanation
+string fairness_justification
+timestamptz created_at
+timestamptz started_at
+timestamptz completed_at
+Driver driver
+Delivery[] deliveries
}
class Delivery {
+integer id
+integer driver_id
+integer route_id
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
+timestamptz requested_pickup_time
+timestamptz requested_delivery_time
+integer estimated_duration
+DeliveryStatus status
+DeliveryPriority priority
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
+timestamptz created_at
+timestamptz assigned_at
+timestamptz picked_up_at
+timestamptz delivered_at
+Driver driver
+Route route
}
class AuditLog {
+integer id
+AuditAction action
+string entity_type
+integer entity_id
+integer user_id
+string user_role
+json decision_data
+json result_data
+string explanation
+json fairness_metrics
+json ml_features
+json ml_predictions
+json shap_values
+string algorithm_version
+string model_version
+json system_parameters
+string ip_address
+string user_agent
+string session_id
+timestamptz created_at
}
User "1" <-- "1" Driver : "has one"
Driver "1" <-- "many" Delivery : "assigns"
Route "1" <-- "many" Delivery : "contains"
User "1" <-- "many" AuditLog : "involved in"
```

**Diagram sources**
- [user.py](file://backend/app/models/user.py#L16-L29)
- [driver.py](file://backend/app/models/driver.py#L11-L47)
- [route.py](file://backend/app/models/route.py#L18-L61)
- [delivery.py](file://backend/app/models/delivery.py#L25-L85)
- [audit_log.py](file://backend/app/models/audit_log.py#L21-L58)

### Appendix B: Migration Execution Flow
```mermaid
flowchart TD
Start(["Start Migration"]) --> Mode{"Offline or Online?"}
Mode --> |Offline| Offline["env.py run_migrations_offline()"]
Mode --> |Online| Online["env.py run_migrations_online()"]
Offline --> Configure["context.configure(url, target_metadata)"]
Online --> Build["engine_from_config(config)"]
Configure --> Tx["Begin Transaction"]
Build --> Conn["Connect to DB"]
Conn --> Tx
Tx --> Run["context.run_migrations()"]
Run --> End(["End"])
```

**Diagram sources**
- [env.py](file://backend/alembic/env.py#L35-L86)