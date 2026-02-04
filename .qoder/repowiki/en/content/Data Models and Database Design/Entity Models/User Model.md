# User Model

<cite>
**Referenced Files in This Document**
- [user.py](file://app/models/user.py)
- [driver.py](file://app/models/driver.py)
- [user.py](file://app/schemas/user.py)
- [token.py](file://app/schemas/token.py)
- [crud_user.py](file://app/crud/crud_user.py)
- [auth.py](file://app/api/v1/endpoints/auth.py)
- [users.py](file://app/api/v1/endpoints/users.py)
- [deps.py](file://app/api/deps.py)
- [security.py](file://app/core/security.py)
- [config.py](file://app/core/config.py)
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
This document describes the User model and its supporting infrastructure for authentication and authorization in the OmniFair AI system. It covers user attributes, role-based access control (RBAC), the relationship with the Driver model, password hashing, JWT token generation, validation rules, and operational flows such as registration and session management. It also outlines permissions per role and provides examples of user creation and authentication workflows.

## Project Structure
The User model and related components are organized across models, schemas, CRUD, API endpoints, dependencies, and security utilities. The database schema is defined in the initial migration.

```mermaid
graph TB
subgraph "Models"
M_User["app/models/user.py<br/>User, UserRole"]
M_Driver["app/models/driver.py<br/>Driver (FK user_id)"]
end
subgraph "Schemas"
S_User["app/schemas/user.py<br/>UserBase, UserCreate, User, UserInDB"]
S_Token["app/schemas/token.py<br/>Token, TokenPayload"]
end
subgraph "CRUD"
C_User["app/crud/crud_user.py<br/>CRUDUser"]
end
subgraph "API"
E_Auth["app/api/v1/endpoints/auth.py<br/>login, test-token"]
E_Users["app/api/v1/endpoints/users.py<br/>CRUD endpoints"]
D_Deps["app/api/deps.py<br/>get_current_* helpers"]
end
subgraph "Security & Config"
Sec["app/core/security.py<br/>hash/verify, JWT"]
Cfg["app/core/config.py<br/>SECRET_KEY, expiry"]
end
M_User --> M_Driver
S_User --> C_User
S_Token --> E_Auth
C_User --> E_Auth
C_User --> E_Users
D_Deps --> E_Auth
D_Deps --> E_Users
Sec --> E_Auth
Sec --> D_Deps
Cfg --> Sec
```

**Diagram sources**
- [user.py](file://app/models/user.py#L15-L24)
- [driver.py](file://app/models/driver.py#L25-L44)
- [user.py](file://app/schemas/user.py#L6-L33)
- [token.py](file://app/schemas/token.py#L4-L9)
- [crud_user.py](file://app/crud/crud_user.py#L8-L51)
- [auth.py](file://app/api/v1/endpoints/auth.py#L14-L41)
- [users.py](file://app/api/v1/endpoints/users.py#L10-L87)
- [deps.py](file://app/api/deps.py#L22-L77)
- [security.py](file://app/core/security.py#L11-L28)
- [config.py](file://app/core/config.py#L7-L8)

**Section sources**
- [user.py](file://app/models/user.py#L15-L24)
- [driver.py](file://app/models/driver.py#L25-L44)
- [user.py](file://app/schemas/user.py#L6-L33)
- [token.py](file://app/schemas/token.py#L4-L9)
- [crud_user.py](file://app/crud/crud_user.py#L8-L51)
- [auth.py](file://app/api/v1/endpoints/auth.py#L14-L41)
- [users.py](file://app/api/v1/endpoints/users.py#L10-L87)
- [deps.py](file://app/api/deps.py#L22-L77)
- [security.py](file://app/core/security.py#L11-L28)
- [config.py](file://app/core/config.py#L7-L8)

## Core Components
- User model: Defines identity, authentication, activity, and role.
- Driver model: One-to-one relationship with User via user_id foreign key.
- Schemas: Pydantic models for request/response validation and ORM mapping.
- CRUD: User persistence and authentication utilities.
- Security: Password hashing/verification and JWT token lifecycle.
- API: Authentication and user management endpoints.
- Dependencies: Current user resolution and role checks.

Key attributes and constraints:
- Identity: email (unique, indexed), optional username in backend schema.
- Authentication: hashed_password stored; plain passwords never persisted.
- Activity: is_active flag; is_superuser flag for elevated access.
- Role: enum UserRole with values admin, dispatcher, driver.
- Relationship: Driver.user is back-populated; Driver.user_id is unique.

**Section sources**
- [user.py](file://app/models/user.py#L15-L24)
- [driver.py](file://app/models/driver.py#L25-L44)
- [user.py](file://app/schemas/user.py#L6-L33)
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L21-L36)

## Architecture Overview
The authentication and authorization pipeline integrates FastAPI dependencies, JWT decoding, and SQLAlchemy models.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Auth Endpoint"
participant DB as "Database"
participant Sec as "Security"
participant Deps as "Dependencies"
Client->>API : POST /api/v1/auth/login {username, password}
API->>DB : authenticate(email, password)
DB-->>API : User or None
API->>Sec : create_access_token(user.id, expiry)
Sec-->>API : JWT access_token
API-->>Client : {access_token, token_type}
Client->>Deps : Authorization : Bearer <token>
Deps->>Sec : decode(token, SECRET_KEY, HS256)
Sec-->>Deps : TokenPayload(sub=user.id)
Deps->>DB : get(user.id)
DB-->>Deps : User
Deps-->>Client : Authorized request processed
```

**Diagram sources**
- [auth.py](file://app/api/v1/endpoints/auth.py#L14-L34)
- [crud_user.py](file://app/crud/crud_user.py#L37-L43)
- [security.py](file://app/core/security.py#L11-L22)
- [deps.py](file://app/api/deps.py#L22-L39)

## Detailed Component Analysis

### User Model and Schema
- Model fields:
  - id: integer, primary key
  - email: string, unique, indexed
  - hashed_password: string
  - is_active: boolean, default true
  - is_superuser: boolean, default false
  - role: enum UserRole, default driver
  - driver: one-to-one relationship to Driver via back_populates
- Schemas:
  - UserBase: shared fields including role, is_active, is_superuser
  - UserCreate: requires email and password
  - UserUpdate: optional password; others optional
  - User/UserInDB: ORM mapping and hashed_password storage

Validation and constraints:
- Unique constraints enforced at DB level (email).
- Role enum restricts values to admin, dispatcher, driver.
- Passwords are hashed before storage; verification uses bcrypt.

**Section sources**
- [user.py](file://app/models/user.py#L15-L24)
- [user.py](file://app/schemas/user.py#L6-L33)
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L21-L36)

### Driver Model Relationship
- Driver has a unique foreign key user_id referencing user.id.
- Driver.user back-populates to User.driver.
- This enforces a one-to-one association between User and Driver.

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
string phone
enum vehicle_type
string license_plate
float current_latitude
float current_longitude
enum status
boolean is_verified
float rating
int total_deliveries
timestamp created_at
timestamp updated_at
}
USER ||--o| DRIVER : "one-to-one via user_id"
```

**Diagram sources**
- [user.py](file://app/models/user.py#L15-L24)
- [driver.py](file://app/models/driver.py#L25-L44)
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L21-L63)

**Section sources**
- [driver.py](file://app/models/driver.py#L25-L44)
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L21-L63)

### Authentication Flow
- Login endpoint accepts OAuth2 form fields (username/password).
- Backend authenticates against DB using email and verifies hashed password.
- On success, creates a signed JWT with expiration configured by settings.
- Subsequent protected endpoints use bearer token to resolve current user.

```mermaid
sequenceDiagram
participant Client as "Client"
participant Auth as "POST /api/v1/auth/login"
participant UserCRUD as "CRUDUser.authenticate"
participant Sec as "security.create_access_token"
participant Cfg as "settings"
Client->>Auth : credentials
Auth->>UserCRUD : authenticate(email, password)
UserCRUD-->>Auth : User or None
Auth->>Cfg : ACCESS_TOKEN_EXPIRE_MINUTES
Auth->>Sec : create_access_token(user.id, expires_delta)
Sec-->>Auth : JWT
Auth-->>Client : {access_token, token_type}
```

**Diagram sources**
- [auth.py](file://app/api/v1/endpoints/auth.py#L14-L34)
- [crud_user.py](file://app/crud/crud_user.py#L37-L43)
- [security.py](file://app/core/security.py#L11-L22)
- [config.py](file://app/core/config.py#L7-L8)

**Section sources**
- [auth.py](file://app/api/v1/endpoints/auth.py#L14-L34)
- [crud_user.py](file://app/crud/crud_user.py#L37-L43)
- [security.py](file://app/core/security.py#L11-L22)
- [config.py](file://app/core/config.py#L7-L8)

### Password Hashing Mechanism
- Hashing: bcrypt via passlib CryptContext.
- Verification: compare plain password against stored hash.
- Storage: only hashed_password is persisted.

```mermaid
flowchart TD
Start(["Password Received"]) --> Hash["Hash with bcrypt"]
Hash --> Store["Store hashed_password"]
VerifyReq["Verify Request"] --> Compare["Compare plain vs stored hash"]
Compare --> Result{"Match?"}
Result --> |Yes| Allow["Allow Access"]
Result --> |No| Deny["Deny Access"]
```

**Diagram sources**
- [security.py](file://app/core/security.py#L24-L28)
- [crud_user.py](file://app/crud/crud_user.py#L12-L22)
- [crud_user.py](file://app/crud/crud_user.py#L31-L35)

**Section sources**
- [security.py](file://app/core/security.py#L24-L28)
- [crud_user.py](file://app/crud/crud_user.py#L12-L22)
- [crud_user.py](file://app/crud/crud_user.py#L31-L35)

### JWT Token Generation and Validation
- Token payload includes subject (user id) and expiration.
- Algorithm: HS256 using SECRET_KEY from settings.
- Decoding validates signature and extracts user id for session resolution.

```mermaid
sequenceDiagram
participant API as "Auth Endpoint"
participant Sec as "security.create_access_token"
participant Cfg as "settings"
participant Deps as "get_current_user"
participant DB as "Database"
API->>Cfg : ACCESS_TOKEN_EXPIRE_MINUTES
API->>Sec : encode({sub, exp}, SECRET_KEY, HS256)
Sec-->>API : JWT
API-->>Client : JWT
Client->>Deps : Authorization : Bearer JWT
Deps->>Sec : decode(JWT, SECRET_KEY, HS256)
Sec-->>Deps : TokenPayload(sub)
Deps->>DB : get(user.id)
DB-->>Deps : User
Deps-->>Client : Authorized
```

**Diagram sources**
- [security.py](file://app/core/security.py#L11-L22)
- [config.py](file://app/core/config.py#L7-L8)
- [deps.py](file://app/api/deps.py#L22-L39)

**Section sources**
- [security.py](file://app/core/security.py#L11-L22)
- [config.py](file://app/core/config.py#L7-L8)
- [deps.py](file://app/api/deps.py#L22-L39)

### User Roles and Permissions
- Role enum: admin, dispatcher, driver.
- RBAC enforcement:
  - Superuser: read all users, create users.
  - Dispatcher/Admin: access to administrative endpoints.
  - Driver: access limited to driver-specific operations; resolved via get_current_driver helper.

```mermaid
flowchart TD
A["get_current_active_user"] --> B{"is_active?"}
B --> |No| E["HTTP 400: Inactive user"]
B --> |Yes| C["get_current_active_superuser"]
C --> D{"is_superuser?"}
D --> |No| F["HTTP 400: Insufficient privileges"]
D --> |Yes| G["Authorized"]
H["get_current_driver"] --> I{"role == DRIVER?"}
I --> |No| J["HTTP 400: Not a driver"]
I --> |Yes| K["Load Driver by user_id"]
K --> L{"Driver exists?"}
L --> |No| M["HTTP 404: Driver profile not found"]
L --> |Yes| N["Authorized"]
```

**Diagram sources**
- [deps.py](file://app/api/deps.py#L41-L77)
- [driver.py](file://app/models/driver.py#L25-L44)

**Section sources**
- [user.py](file://app/models/user.py#L10-L13)
- [deps.py](file://app/api/deps.py#L41-L77)
- [driver.py](file://app/models/driver.py#L25-L44)

### User Registration Process
- Endpoint: POST /api/v1/users/
- Requires current user to be active superuser.
- Validates uniqueness of email.
- Hashes password and persists user with default role driver.

```mermaid
sequenceDiagram
participant Admin as "Superuser"
participant Users as "POST /api/v1/users/"
participant DB as "Database"
participant Sec as "security.get_password_hash"
Admin->>Users : Create User payload
Users->>DB : Check unique email
DB-->>Users : OK
Users->>Sec : hash(password)
Sec-->>Users : hashed_password
Users->>DB : Persist User
DB-->>Users : User
Users-->>Admin : Created User
```

**Diagram sources**
- [users.py](file://app/api/v1/endpoints/users.py#L23-L40)
- [crud_user.py](file://app/crud/crud_user.py#L12-L22)
- [security.py](file://app/core/security.py#L27-L28)

**Section sources**
- [users.py](file://app/api/v1/endpoints/users.py#L23-L40)
- [crud_user.py](file://app/crud/crud_user.py#L12-L22)
- [security.py](file://app/core/security.py#L27-L28)

### Password Reset Functionality
- No dedicated password reset endpoint is present in the analyzed files.
- Password updates occur via user update endpoints; hashed passwords are computed server-side.

**Section sources**
- [users.py](file://app/api/v1/endpoints/users.py#L52-L69)
- [crud_user.py](file://app/crud/crud_user.py#L24-L35)

### Session Management
- Sessions are stateless via JWT bearer tokens.
- Token expiration is configurable; decoded tokens carry user identity.
- Protected routes enforce active status and role checks.

**Section sources**
- [auth.py](file://app/api/v1/endpoints/auth.py#L14-L34)
- [deps.py](file://app/api/deps.py#L22-L55)
- [config.py](file://app/core/config.py#L7-L8)

## Dependency Analysis
- Model-layer dependencies:
  - User depends on Base for declarative mapping.
  - Driver depends on Base and User for relationship.
- Schema-layer dependencies:
  - User schemas depend on UserRole enum.
  - Token schemas define payload and response models.
- CRUD-layer dependencies:
  - CRUDUser depends on security utilities for hashing/verification.
- API-layer dependencies:
  - Auth endpoints depend on CRUDUser and security.
  - User endpoints depend on CRUDUser and dependency helpers.
- Dependency helpers:
  - get_current_user decodes JWT and loads User.
  - get_current_active_user and get_current_active_superuser enforce status and privilege checks.
  - get_current_driver resolves driver profile for driver role.

```mermaid
graph LR
M_User["models.user.User"] --> M_Driver["models.driver.Driver"]
S_User["schemas.user.*"] --> C_User["crud.crud_user.CRUDUser"]
S_Token["schemas.token.*"] --> E_Auth["api.v1.endpoints.auth"]
C_User --> E_Auth
C_User --> E_Users["api.v1.endpoints.users"]
D_Deps["api.deps"] --> E_Auth
D_Deps --> E_Users
Sec["core.security"] --> E_Auth
Sec --> D_Deps
Cfg["core.config"] --> Sec
```

**Diagram sources**
- [user.py](file://app/models/user.py#L15-L24)
- [driver.py](file://app/models/driver.py#L25-L44)
- [user.py](file://app/schemas/user.py#L6-L33)
- [token.py](file://app/schemas/token.py#L4-L9)
- [crud_user.py](file://app/crud/crud_user.py#L8-L51)
- [auth.py](file://app/api/v1/endpoints/auth.py#L14-L41)
- [users.py](file://app/api/v1/endpoints/users.py#L10-L87)
- [deps.py](file://app/api/deps.py#L22-L77)
- [security.py](file://app/core/security.py#L11-L28)
- [config.py](file://app/core/config.py#L7-L8)

**Section sources**
- [user.py](file://app/models/user.py#L15-L24)
- [driver.py](file://app/models/driver.py#L25-L44)
- [user.py](file://app/schemas/user.py#L6-L33)
- [token.py](file://app/schemas/token.py#L4-L9)
- [crud_user.py](file://app/crud/crud_user.py#L8-L51)
- [auth.py](file://app/api/v1/endpoints/auth.py#L14-L41)
- [users.py](file://app/api/v1/endpoints/users.py#L10-L87)
- [deps.py](file://app/api/deps.py#L22-L77)
- [security.py](file://app/core/security.py#L11-L28)
- [config.py](file://app/core/config.py#L7-L8)

## Performance Considerations
- Indexes on email and id improve lookup performance for authentication and user retrieval.
- bcrypt hashing is computationally intensive; avoid excessive re-hashing and batch operations.
- Token expiration should balance security and client refresh overhead.
- One-to-one relationship ensures efficient joins between User and Driver.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Incorrect credentials: authentication returns None; login endpoint raises HTTP 400 with a descriptive message.
- Inactive user: protected endpoints reject requests from users with is_active set to false.
- Insufficient privileges: attempts by non-superusers to manage users or non-admin/dispatcher roles to administrative actions fail.
- Driver profile not found: driver-only endpoints require a linked Driver record; absence yields HTTP 404.

**Section sources**
- [auth.py](file://app/api/v1/endpoints/auth.py#L21-L27)
- [deps.py](file://app/api/deps.py#L41-L77)
- [users.py](file://app/api/v1/endpoints/users.py#L33-L38)
- [users.py](file://app/api/v1/endpoints/users.py#L83-L86)

## Conclusion
The User model in OmniFair AI provides a robust foundation for identity and access control. It enforces secure password handling, supports role-based permissions, and integrates seamlessly with JWT-based session management. The one-to-one relationship with the Driver model enables clear separation of concerns while maintaining strong referential integrity.

## Appendices

### Field Validation Rules and Uniqueness Constraints
- email: required, unique, indexed.
- username: present in backend schema; unique in initial migration.
- hashed_password: required; plain passwords are never stored.
- role: enum restricted to admin, dispatcher, driver.
- is_active: defaults to true; blocks access when false.
- is_superuser: grants administrative capabilities.

**Section sources**
- [user.py](file://app/schemas/user.py#L13-L19)
- [user.py](file://app/models/user.py#L17-L21)
- [001_initial_schema.py](file://backend/alembic/versions/001_initial_schema.py#L21-L36)

### Examples

- Example: User creation
  - Endpoint: POST /api/v1/users/
  - Requires: active superuser context.
  - Behavior: validates unique email, hashes password, assigns default role driver.

  **Section sources**
  - [users.py](file://app/api/v1/endpoints/users.py#L23-L40)
  - [crud_user.py](file://app/crud/crud_user.py#L12-L22)

- Example: Authentication workflow
  - Endpoint: POST /api/v1/auth/login
  - Behavior: verifies credentials, checks is_active, issues JWT with configured expiration.

  **Section sources**
  - [auth.py](file://app/api/v1/endpoints/auth.py#L14-L34)
  - [crud_user.py](file://app/crud/crud_user.py#L37-L43)
  - [config.py](file://app/core/config.py#L7-L8)

- Example: Role-based access pattern
  - Superuser-only endpoint: GET /api/v1/users/ requires active superuser.
  - Driver-only access: get_current_driver enforces role and profile existence.

  **Section sources**
  - [users.py](file://app/api/v1/endpoints/users.py#L10-L21)
  - [deps.py](file://app/api/deps.py#L48-L68)