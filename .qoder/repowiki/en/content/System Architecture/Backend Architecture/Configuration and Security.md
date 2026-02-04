# Configuration and Security

<cite>
**Referenced Files in This Document**
- [.env](file://.env)
- [.env.example](file://.env.example)
- [app/core/config.py](file://app/core/config.py)
- [app/core/security.py](file://app/core/security.py)
- [app/api/v1/endpoints/auth.py](file://app/api/v1/endpoints/auth.py)
- [app/api/deps.py](file://app/api/deps.py)
- [app/db/session.py](file://app/db/session.py)
- [app/schemas/token.py](file://app/schemas/token.py)
- [app/main.py](file://app/main.py)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [backend/app/core/security.py](file://backend/app/core/security.py)
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py)
- [backend/app/db/database.py](file://backend/app/db/database.py)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/schemas/auth.py](file://backend/app/schemas/auth.py)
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
This document provides comprehensive configuration and security documentation for the application. It covers environment-based configuration management, database and Redis connectivity, API key handling, CORS policies, JWT authentication, password hashing, session management, role-based access control, and deployment considerations. It also outlines best practices, vulnerability mitigations, and compliance-relevant controls.

## Project Structure
The application is split into two primary backend implementations:
- app/: A FastAPI service with Pydantic V1-style settings and SQLAlchemy/Redis configuration.
- backend/: A FastAPI service with Pydantic Settings V2, stricter environment handling, and explicit database/Redis dependencies.

Both share common concerns around environment variables, CORS, JWT, and password hashing.

```mermaid
graph TB
subgraph "App Backend (app)"
A_main["app/main.py"]
A_cfg["app/core/config.py"]
A_sec["app/core/security.py"]
A_auth_ep["app/api/v1/endpoints/auth.py"]
A_deps["app/api/deps.py"]
A_db_sess["app/db/session.py"]
A_token["app/schemas/token.py"]
end
subgraph "Backend (backend)"
B_main["backend/app/main.py"]
B_cfg["backend/app/core/config.py"]
B_sec["backend/app/core/security.py"]
B_auth_ep["backend/app/api/v1/endpoints/auth.py"]
B_db["backend/app/db/database.py"]
B_auth_shemas["backend/app/schemas/auth.py"]
end
A_main --> A_cfg
A_main --> A_auth_ep
A_auth_ep --> A_sec
A_auth_ep --> A_deps
A_deps --> A_db_sess
A_deps --> A_token
B_main --> B_cfg
B_main --> B_auth_ep
B_auth_ep --> B_sec
B_auth_ep --> B_db
B_auth_ep --> B_auth_shemas
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L36)
- [app/core/config.py](file://app/core/config.py#L1-L55)
- [app/core/security.py](file://app/core/security.py#L1-L28)
- [app/api/v1/endpoints/auth.py](file://app/api/v1/endpoints/auth.py#L1-L41)
- [app/api/deps.py](file://app/api/deps.py#L1-L77)
- [app/db/session.py](file://app/db/session.py#L1-L15)
- [app/schemas/token.py](file://app/schemas/token.py#L1-L9)
- [backend/app/main.py](file://backend/app/main.py#L1-L85)
- [backend/app/core/config.py](file://backend/app/core/config.py#L1-L63)
- [backend/app/core/security.py](file://backend/app/core/security.py#L1-L95)
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L1-L120)
- [backend/app/db/database.py](file://backend/app/db/database.py#L1-L37)
- [backend/app/schemas/auth.py](file://backend/app/schemas/auth.py#L1-L30)

**Section sources**
- [app/main.py](file://app/main.py#L1-L36)
- [backend/app/main.py](file://backend/app/main.py#L1-L85)

## Core Components
- Environment-based configuration
  - Centralized settings via Pydantic settings classes with environment file loading.
  - Database URIs, Redis URLs, API keys, CORS/hosts, and security parameters are configured here.
- Authentication and security utilities
  - JWT token creation and verification using HS256.
  - Password hashing with bcrypt via passlib.
  - HTTP bearer security dependency and token payload parsing.
- Database and Redis connectivity
  - SQLAlchemy engine and sessions for PostgreSQL.
  - Redis client for caching and session-like storage.
- CORS middleware
  - Configured per environment settings for allowed origins and headers.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L1-L55)
- [backend/app/core/config.py](file://backend/app/core/config.py#L1-L63)
- [app/core/security.py](file://app/core/security.py#L1-L28)
- [backend/app/core/security.py](file://backend/app/core/security.py#L1-L95)
- [app/db/session.py](file://app/db/session.py#L1-L15)
- [backend/app/db/database.py](file://backend/app/db/database.py#L1-L37)
- [app/main.py](file://app/main.py#L14-L22)
- [backend/app/main.py](file://backend/app/main.py#L29-L36)

## Architecture Overview
The authentication flow integrates environment-driven configuration, JWT utilities, and database-backed user validation.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Auth Endpoint (/login)"
participant DB as "Database Session"
participant Sec as "Security Utilities"
participant Cfg as "Environment Settings"
Client->>API : "POST /api/v1/auth/login"
API->>DB : "Query user by email/username"
DB-->>API : "User record (hashed password)"
API->>Sec : "verify_password(plain, hashed)"
Sec-->>API : "Verification result"
API->>Cfg : "ACCESS_TOKEN_EXPIRE_MINUTES"
API->>Sec : "create_access_token(user.id)"
Sec->>Cfg : "SECRET_KEY, ALGORITHM"
Sec-->>API : "JWT access_token"
API-->>Client : "{access_token, token_type}"
```

**Diagram sources**
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)
- [backend/app/core/security.py](file://backend/app/core/security.py#L20-L35)
- [backend/app/core/config.py](file://backend/app/core/config.py#L22-L27)
- [backend/app/db/database.py](file://backend/app/db/database.py#L27-L33)

## Detailed Component Analysis

### Environment-based Configuration Management
- Settings classes load from .env with strict case sensitivity and environment aliases.
- Database and Redis connections are constructed from environment variables or explicit URLs.
- CORS and allowed hosts are configured centrally for runtime middleware setup.
- Feature flags and fairness/pay parameters are included for operational tuning.

Key configuration areas:
- Application identity and API path
- Security keys and token expiration
- Database and Redis connectivity
- External API keys
- CORS and allowed hosts
- Operational and fairness parameters

Best practices:
- Override defaults via .env in production.
- Use environment aliases for sensitive keys (e.g., JWT_SECRET_KEY).
- Keep token expiration aligned with risk appetite and session management needs.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L5-L55)
- [backend/app/core/config.py](file://backend/app/core/config.py#L9-L63)
- [.env](file://.env#L1-L21)
- [.env.example](file://.env.example#L1-L11)

### JWT Authentication Implementation
- Token generation
  - Access tokens embed expiration and subject (user ID).
  - Algorithm HS256 is used; signing key is loaded from environment.
- Token verification
  - Decoding validates signature and expiration.
  - On failure, credentials exception is raised.
- Token payload
  - TokenPayload schema defines the subject claim.

Token lifecycle:
- Login endpoint authenticates the user and issues a signed JWT.
- Subsequent protected endpoints depend on bearer token extraction and verification.

```mermaid
flowchart TD
Start(["Login Request"]) --> FindUser["Find user by email/username"]
FindUser --> VerifyPwd["Verify password against hash"]
VerifyPwd --> PwdOK{"Password valid?"}
PwdOK --> |No| Err401["HTTP 401 Unauthorized"]
PwdOK --> |Yes| CreateToken["create_access_token(user.id)"]
CreateToken --> ReturnToken["Return {access_token, token_type}"]
```

**Diagram sources**
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)
- [backend/app/core/security.py](file://backend/app/core/security.py#L20-L35)

**Section sources**
- [backend/app/core/security.py](file://backend/app/core/security.py#L18-L46)
- [backend/app/schemas/auth.py](file://backend/app/schemas/auth.py#L9-L12)
- [app/schemas/token.py](file://app/schemas/token.py#L8-L9)

### Password Hashing and Verification
- bcrypt-based hashing via passlib context.
- Hash verification compares plain text against stored hash.
- During registration, passwords are hashed before persistence.

Operational notes:
- Never log raw passwords or hashes.
- Enforce strong password policies at the application boundary if needed.

**Section sources**
- [app/core/security.py](file://app/core/security.py#L24-L28)
- [backend/app/core/security.py](file://backend/app/core/security.py#L48-L54)
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L23-L60)

### Session Management and Dependencies
- Database sessions are created per request and closed in a finally block.
- Redis client is initialized from environment settings for caching and session-like storage.
- HTTP bearer dependency extracts Authorization header and decodes JWT.

```mermaid
sequenceDiagram
participant Client as "Client"
participant Deps as "get_current_user()"
participant JWT as "verify_token()"
participant DB as "get_db()"
participant User as "User Lookup"
Client->>Deps : "Authorization : Bearer <token>"
Deps->>JWT : "Decode token with SECRET_KEY"
JWT-->>Deps : "subject (user_id)"
Deps->>DB : "Open session"
DB-->>Deps : "Session handle"
Deps->>User : "Load user by id"
User-->>Deps : "User object"
Deps-->>Client : "Authenticated user"
```

**Diagram sources**
- [app/api/deps.py](file://app/api/deps.py#L22-L39)
- [backend/app/core/security.py](file://backend/app/core/security.py#L56-L73)
- [backend/app/db/database.py](file://backend/app/db/database.py#L27-L33)

**Section sources**
- [app/db/session.py](file://app/db/session.py#L1-L15)
- [backend/app/db/database.py](file://backend/app/db/database.py#L1-L37)
- [app/api/deps.py](file://app/api/deps.py#L15-L20)

### Role-Based Access Control (RBAC)
- RoleChecker enforces allowed roles for protected endpoints.
- Current implementation demonstrates mock roles; in production, roles should be loaded from the database and validated against the token’s subject.

Recommendations:
- Store roles in the user model and fetch during authorization.
- Use separate role checkers for admin, dispatcher, and driver scopes.

**Section sources**
- [backend/app/core/security.py](file://backend/app/core/security.py#L75-L95)

### CORS Policies
- Frontend origins are configured via environment variables.
- Middleware allows credentials, all methods, and headers for cross-origin requests.

Guidelines:
- Restrict origins to trusted domains in production.
- Align with SPA deployment origins and reverse proxy configurations.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L10-L19)
- [app/main.py](file://app/main.py#L14-L22)
- [backend/app/core/config.py](file://backend/app/core/config.py#L39-L45)
- [backend/app/main.py](file://backend/app/main.py#L29-L36)

### Input Validation Strategies
- Pydantic models define request/response schemas for authentication and user data.
- OAuth2PasswordRequestForm is used for login forms.
- TokenPayload schema ensures token claims are parsed safely.

Recommendations:
- Add field-level constraints (length, regex) for usernames and passwords.
- Sanitize and validate all inputs at boundaries.

**Section sources**
- [backend/app/schemas/auth.py](file://backend/app/schemas/auth.py#L14-L27)
- [app/schemas/token.py](file://app/schemas/token.py#L8-L9)
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)

### Environment Variable Management and Secret Handling
- Local defaults are overridden by .env; production should inject secrets via secure orchestration.
- Sensitive keys include JWT_SECRET_KEY, database passwords, and external API keys.
- Example template (.env.example) documents required variables.

Deployment recommendations:
- Use secrets managers (e.g., Vault, KMS) or container orchestrator secret stores.
- Rotate keys regularly and invalidate compromised tokens.
- Avoid committing secrets to version control.

**Section sources**
- [.env](file://.env#L1-L21)
- [.env.example](file://.env.example#L1-L11)
- [backend/app/core/config.py](file://backend/app/core/config.py#L22-L26)

### Database and Redis Connectivity
- PostgreSQL engine configured with pooling and pre-ping.
- Redis client initialized from environment settings for caching and session-like storage.
- Sessions are scoped per request and closed deterministically.

Operational tips:
- Monitor pool usage and timeouts under load.
- Use Redis for rate limiting, caching, and short-lived session storage.

**Section sources**
- [app/db/session.py](file://app/db/session.py#L1-L15)
- [backend/app/db/database.py](file://backend/app/db/database.py#L1-L37)

## Dependency Analysis
The following diagram shows key dependencies among configuration, security, endpoints, and database components.

```mermaid
graph LR
Env[".env/.env.example"] --> CfgA["app/core/config.py"]
Env --> CfgB["backend/app/core/config.py"]
CfgA --> AppMain["app/main.py"]
CfgB --> BkMain["backend/app/main.py"]
CfgA --> SecA["app/core/security.py"]
CfgB --> SecB["backend/app/core/security.py"]
AuthEP_A["app/api/v1/endpoints/auth.py"] --> SecA
AuthEP_B["backend/app/api/v1/endpoints/auth.py"] --> SecB
SecA --> DepsA["app/api/deps.py"]
SecB --> DBDep["backend/app/db/database.py"]
DepsA --> DBConnA["app/db/session.py"]
DBConnA --> DBPool["SQLAlchemy Engine"]
DBDep --> DBPool
SecB --> TokSchema["backend/app/schemas/auth.py"]
SecA --> TokSchemaA["app/schemas/token.py"]
```

**Diagram sources**
- [app/core/config.py](file://app/core/config.py#L1-L55)
- [backend/app/core/config.py](file://backend/app/core/config.py#L1-L63)
- [app/main.py](file://app/main.py#L1-L36)
- [backend/app/main.py](file://backend/app/main.py#L1-L85)
- [app/core/security.py](file://app/core/security.py#L1-L28)
- [backend/app/core/security.py](file://backend/app/core/security.py#L1-L95)
- [app/api/v1/endpoints/auth.py](file://app/api/v1/endpoints/auth.py#L1-L41)
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L1-L120)
- [app/api/deps.py](file://app/api/deps.py#L1-L77)
- [app/db/session.py](file://app/db/session.py#L1-L15)
- [backend/app/db/database.py](file://backend/app/db/database.py#L1-L37)
- [backend/app/schemas/auth.py](file://backend/app/schemas/auth.py#L1-L30)
- [app/schemas/token.py](file://app/schemas/token.py#L1-L9)

**Section sources**
- [app/core/config.py](file://app/core/config.py#L1-L55)
- [backend/app/core/config.py](file://backend/app/core/config.py#L1-L63)
- [app/core/security.py](file://app/core/security.py#L1-L28)
- [backend/app/core/security.py](file://backend/app/core/security.py#L1-L95)
- [app/api/v1/endpoints/auth.py](file://app/api/v1/endpoints/auth.py#L1-L41)
- [backend/app/api/v1/endpoints/auth.py](file://backend/app/api/v1/endpoints/auth.py#L1-L120)
- [app/api/deps.py](file://app/api/deps.py#L1-L77)
- [app/db/session.py](file://app/db/session.py#L1-L15)
- [backend/app/db/database.py](file://backend/app/db/database.py#L1-L37)
- [backend/app/schemas/auth.py](file://backend/app/schemas/auth.py#L1-L30)
- [app/schemas/token.py](file://app/schemas/token.py#L1-L9)

## Performance Considerations
- Token expiration
  - Long-lived tokens reduce server-side state but increase blast radius; balance with refresh strategies if needed.
- Database pooling
  - Pre-ping and pool recycle settings improve reliability under idle and connection churn.
- Redis usage
  - Use Redis for hot-path caching and rate limiting to reduce database load.
- CORS overhead
  - Minimize wildcard usage in production; restrict origins and headers to reduce preflight checks.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- CORS errors
  - Ensure BACKEND_CORS_ORIGINS or ALLOWED_HOSTS match the client origin.
- 401 Unauthorized on protected routes
  - Confirm Authorization header includes a valid bearer token and SECRET_KEY matches server configuration.
- 403 Forbidden on RBAC-protected routes
  - Verify user roles and ensure RoleChecker is applied correctly.
- Database connectivity failures
  - Validate DATABASE_URL or individual POSTGRES_* variables; confirm network and credentials.
- Health check failures
  - Inspect database connectivity and logs during startup/shutdown events.

**Section sources**
- [app/main.py](file://app/main.py#L14-L22)
- [backend/app/main.py](file://backend/app/main.py#L64-L81)
- [backend/app/core/security.py](file://backend/app/core/security.py#L56-L73)
- [backend/app/db/database.py](file://backend/app/db/database.py#L27-L33)

## Conclusion
The application employs environment-driven configuration, robust JWT authentication with bcrypt-based password hashing, and centralized CORS policy management. Production deployments should enforce strict secret management, tighten CORS, and integrate database/Redis monitoring. RBAC should be backed by persistent user roles for stronger access control.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Security Best Practices Checklist
- Rotate JWT_SECRET_KEY and database credentials regularly.
- Enforce HTTPS/TLS in front of the application.
- Limit token lifetimes and implement refresh token strategies if needed.
- Sanitize and validate all inputs; apply rate limiting.
- Restrict CORS to minimal necessary origins.
- Use secrets managers and avoid plaintext secrets in repositories.

[No sources needed since this section provides general guidance]