# Authentication and Security

<cite>
**Referenced Files in This Document**
- [security.py](file://app/core/security.py)
- [auth.py](file://app/api/v1/endpoints/auth.py)
- [token.py](file://app/schemas/token.py)
- [crud_user.py](file://app/crud/crud_user.py)
- [user.py](file://app/models/user.py)
- [config.py](file://app/core/config.py)
- [deps.py](file://app/api/deps.py)
- [user.py](file://app/schemas/user.py)
- [auth.py](file://backend/app/api/v1/endpoints/auth.py)
- [security.py](file://backend/app/core/security.py)
- [api.ts](file://frontend/src/lib/api.ts)
- [auth.ts](file://frontend/src/store/auth.ts)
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
This document explains the authentication and security architecture of OmniFair AI with a focus on JWT-based authentication and authorization. It covers password hashing, token generation and validation, role-based access control (RBAC), and the end-to-end authentication flow from registration and login to protected endpoint access. It also documents token expiration handling, logout procedures, security headers configuration, best practices, vulnerability prevention, compliance considerations, and troubleshooting guidance.

## Project Structure
The authentication system spans three layers:
- Backend API and security utilities
- Database models and persistence
- Frontend client integration and state management

Key modules involved:
- Backend security utilities and token handling
- Authentication endpoints for registration and login
- Dependency injection for current user and RBAC helpers
- User model and role definitions
- Frontend API client and auth store

```mermaid
graph TB
subgraph "Backend"
SEC["app/core/security.py"]
CFG["app/core/config.py"]
AUTH["app/api/v1/endpoints/auth.py"]
DEPS["app/api/deps.py"]
USER_MODEL["app/models/user.py"]
USER_CRUD["app/crud/crud_user.py"]
TOKEN_SCHEMA["app/schemas/token.py"]
USER_SCHEMA["app/schemas/user.py"]
end
subgraph "Frontend"
API_TS["frontend/src/lib/api.ts"]
AUTH_STORE["frontend/src/store/auth.ts"]
end
API_TS --> AUTH
AUTH_STORE --> API_TS
AUTH --> USER_CRUD
USER_CRUD --> USER_MODEL
AUTH --> SEC
SEC --> CFG
DEPS --> SEC
DEPS --> USER_CRUD
AUTH --> TOKEN_SCHEMA
AUTH --> USER_SCHEMA
```

**Diagram sources**
- [security.py](file://app/core/security.py#L1-L28)
- [config.py](file://app/core/config.py#L1-L55)
- [auth.py](file://app/api/v1/endpoints/auth.py#L1-L41)
- [deps.py](file://app/api/deps.py#L1-L77)
- [user.py](file://app/models/user.py#L1-L24)
- [crud_user.py](file://app/crud/crud_user.py#L1-L51)
- [token.py](file://app/schemas/token.py#L1-L9)
- [user.py](file://app/schemas/user.py#L1-L33)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)

**Section sources**
- [security.py](file://app/core/security.py#L1-L28)
- [config.py](file://app/core/config.py#L1-L55)
- [auth.py](file://app/api/v1/endpoints/auth.py#L1-L41)
- [deps.py](file://app/api/deps.py#L1-L77)
- [user.py](file://app/models/user.py#L1-L24)
- [crud_user.py](file://app/crud/crud_user.py#L1-L51)
- [token.py](file://app/schemas/token.py#L1-L9)
- [user.py](file://app/schemas/user.py#L1-L33)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)

## Core Components
- Password hashing and verification: bcrypt-based hashing and verification utilities.
- JWT token generation and validation: HS256-signed tokens with configurable expiry.
- Authentication endpoints: login and user info retrieval.
- Dependency injection: bearer token extraction, user identity resolution, and active/inactive/superuser checks.
- Role-based access control: role-checking helpers for admin/dispatcher/driver.
- Frontend integration: Axios client configuration, auth store, and token lifecycle.

Implementation highlights:
- Password hashing and verification are centralized in the security module.
- Tokens carry a subject (user ID) and expiration; decoded payload is validated against the configured secret and algorithm.
- Endpoints enforce active user checks and return typed token models.
- Frontend stores the Bearer token in HTTP headers and handles 401 responses.

**Section sources**
- [security.py](file://app/core/security.py#L1-L28)
- [auth.py](file://app/api/v1/endpoints/auth.py#L14-L34)
- [deps.py](file://app/api/deps.py#L22-L55)
- [user.py](file://app/models/user.py#L10-L21)
- [api.ts](file://frontend/src/lib/api.ts#L13-L34)
- [auth.ts](file://frontend/src/store/auth.ts#L32-L89)

## Architecture Overview
The authentication flow consists of:
- Registration: frontend posts user data; backend hashes password and persists user.
- Login: frontend submits credentials; backend verifies and issues a signed JWT.
- Protected access: frontend includes Authorization header; backend validates token and resolves current user.
- RBAC: endpoints depend on role-specific dependency injectors to enforce permissions.

```mermaid
sequenceDiagram
participant FE as "Frontend Client"
participant API as "Backend Auth API"
participant SEC as "Security Utilities"
participant DB as "Database"
FE->>API : "POST /api/v1/auth/register"
API->>SEC : "Hash password"
API->>DB : "Persist user record"
DB-->>API : "User created"
API-->>FE : "UserResponse"
FE->>API : "POST /api/v1/auth/login"
API->>DB : "Lookup user by email/username"
API->>SEC : "Verify password"
SEC-->>API : "Match result"
API->>SEC : "Create access token"
SEC-->>API : "JWT"
API-->>FE : "{access_token, token_type}"
FE->>API : "GET /api/v1/auth/me (Authorization : Bearer)"
API->>SEC : "Decode and validate JWT"
SEC-->>API : "User ID"
API->>DB : "Load user"
DB-->>API : "User"
API-->>FE : "UserResponse"
```

**Diagram sources**
- [auth.py](file://app/api/v1/endpoints/auth.py#L14-L34)
- [security.py](file://app/core/security.py#L11-L22)
- [crud_user.py](file://app/crud/crud_user.py#L37-L43)
- [user.py](file://app/models/user.py#L15-L21)
- [api.ts](file://frontend/src/lib/api.ts#L37-L47)
- [auth.ts](file://frontend/src/store/auth.ts#L32-L58)

## Detailed Component Analysis

### JWT Security Utilities
Responsibilities:
- Hash passwords using bcrypt.
- Verify plaintext passwords against stored hashes.
- Generate HS256-signed JWT access tokens with configurable expiry.
- Decode and validate JWTs for incoming requests.

Key behaviors:
- Token payload includes an expiration and a subject (user identifier).
- Validation uses the configured secret and algorithm; failures raise forbidden errors.

```mermaid
flowchart TD
Start(["create_access_token"]) --> CheckDelta["Use provided delta or settings expiry"]
CheckDelta --> BuildPayload["Build payload with exp and sub"]
BuildPayload --> Encode["Encode with SECRET_KEY and HS256"]
Encode --> ReturnToken["Return JWT string"]
VerifyStart(["verify_password"]) --> VerifyCall["Verify plain vs hashed"]
VerifyCall --> ReturnBool["Return boolean match"]
```

**Diagram sources**
- [security.py](file://app/core/security.py#L11-L22)
- [security.py](file://app/core/security.py#L24-L28)

**Section sources**
- [security.py](file://app/core/security.py#L1-L28)
- [config.py](file://app/core/config.py#L7-L8)

### Authentication Endpoints
Endpoints:
- POST /api/v1/auth/login: Accepts OAuth2 form-encoded credentials, authenticates user, enforces active status, and returns a JWT.
- GET /api/v1/auth/test-token: Validates token and returns current user (used for testing).

Behavior:
- Uses dependency injection to extract DB session and credentials.
- Calls the user CRUD authenticate method and creates a token with configured expiry.
- Returns a typed token model with token type and bearer scheme.

```mermaid
sequenceDiagram
participant Client as "Client"
participant Router as "Auth Router"
participant Deps as "deps.get_current_user"
participant Sec as "security"
participant DB as "DB Session"
Client->>Router : "POST /api/v1/auth/login"
Router->>DB : "Lookup user by email"
Router->>Sec : "verify_password()"
Sec-->>Router : "Match?"
Router->>Sec : "create_access_token()"
Sec-->>Router : "JWT"
Router-->>Client : "{access_token, token_type}"
Client->>Router : "GET /api/v1/auth/test-token"
Router->>Deps : "get_current_user()"
Deps->>Sec : "decode JWT"
Sec-->>Deps : "User ID"
Deps->>DB : "Load user"
DB-->>Deps : "User"
Deps-->>Router : "User"
Router-->>Client : "User"
```

**Diagram sources**
- [auth.py](file://app/api/v1/endpoints/auth.py#L14-L34)
- [deps.py](file://app/api/deps.py#L22-L39)
- [security.py](file://app/core/security.py#L11-L22)
- [crud_user.py](file://app/crud/crud_user.py#L37-L43)

**Section sources**
- [auth.py](file://app/api/v1/endpoints/auth.py#L14-L34)
- [token.py](file://app/schemas/token.py#L4-L6)
- [deps.py](file://app/api/deps.py#L22-L39)

### User Model and Roles
User model fields:
- Unique email, hashed password, activity flag, superuser flag, and role enumeration.
- Role enumeration supports admin, dispatcher, and driver.

Role enforcement:
- Active user check ensures only enabled users can authenticate.
- Role-based dependency injectors restrict access to authorized roles.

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
class UserRole {
+ADMIN
+DISPATCHER
+DRIVER
}
User --> UserRole : "has role"
```

**Diagram sources**
- [user.py](file://app/models/user.py#L15-L21)
- [user.py](file://app/models/user.py#L10-L13)

**Section sources**
- [user.py](file://app/models/user.py#L10-L21)
- [user.py](file://app/schemas/user.py#L6-L10)
- [deps.py](file://app/api/deps.py#L48-L77)

### Dependency Injection and Current User Resolution
Mechanisms:
- HTTPBearer security scheme extracts Authorization header.
- Decodes JWT using the configured secret and algorithm.
- Loads user from DB by ID extracted from token payload.
- Enforces active user and superuser checks via dedicated dependencies.

```mermaid
flowchart TD
A["HTTP Bearer Header"] --> B["Decode JWT"]
B --> C{"Valid and unexpired?"}
C --> |No| D["403 Could not validate credentials"]
C --> |Yes| E["Extract sub (user ID)"]
E --> F["Load user from DB"]
F --> G{"Exists and active?"}
G --> |No| H["400/404 error"]
G --> |Yes| I["Provide resolved user"]
```

**Diagram sources**
- [deps.py](file://app/api/deps.py#L22-L39)
- [security.py](file://app/core/security.py#L27-L35)

**Section sources**
- [deps.py](file://app/api/deps.py#L13-L55)
- [security.py](file://app/core/security.py#L27-L35)

### Frontend Authentication Integration
Frontend responsibilities:
- Axios client configured with base URL and JSON headers.
- Request interceptor attaches Authorization header when token is present.
- Response interceptor handles 401 by redirecting to login.
- Auth store manages token persistence, login/logout, and user info retrieval.

```mermaid
sequenceDiagram
participant Store as "Auth Store"
participant API as "Axios Client"
participant BE as "Backend"
Store->>API : "POST /auth/login (FormData)"
API->>BE : "POST /api/v1/auth/login"
BE-->>API : "{access_token}"
API-->>Store : "Response"
Store->>API : "Set Authorization : Bearer"
Store->>API : "GET /auth/me"
API->>BE : "GET /api/v1/auth/me"
BE-->>API : "UserResponse"
API-->>Store : "User"
Note over Store,API : "On 401, logout and redirect"
```

**Diagram sources**
- [api.ts](file://frontend/src/lib/api.ts#L37-L47)
- [auth.ts](file://frontend/src/store/auth.ts#L32-L89)

**Section sources**
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)

## Dependency Analysis
High-level dependencies:
- Endpoints depend on security utilities for token creation and password verification.
- User CRUD depends on security utilities for hashing and verification.
- Dependency injectors depend on security utilities for JWT decoding and on DB for user lookup.
- Frontend depends on backend endpoints for auth operations.

```mermaid
graph LR
AUTH_EP["app/api/v1/endpoints/auth.py"] --> SEC_UTIL["app/core/security.py"]
AUTH_EP --> USER_CRUD["app/crud/crud_user.py"]
USER_CRUD --> SEC_UTIL
DEPS_UTIL["app/api/deps.py"] --> SEC_UTIL
DEPS_UTIL --> USER_CRUD
FRONT_API["frontend/src/lib/api.ts"] --> AUTH_EP
FRONT_STORE["frontend/src/store/auth.ts"] --> FRONT_API
```

**Diagram sources**
- [auth.py](file://app/api/v1/endpoints/auth.py#L1-L41)
- [security.py](file://app/core/security.py#L1-L28)
- [crud_user.py](file://app/crud/crud_user.py#L1-L51)
- [deps.py](file://app/api/deps.py#L1-L77)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)

**Section sources**
- [auth.py](file://app/api/v1/endpoints/auth.py#L1-L41)
- [security.py](file://app/core/security.py#L1-L28)
- [crud_user.py](file://app/crud/crud_user.py#L1-L51)
- [deps.py](file://app/api/deps.py#L1-L77)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)

## Performance Considerations
- Token expiry: Access tokens are long-lived by default; consider shorter expirations and refresh strategies for higher security.
- Password hashing cost: bcrypt cost can be tuned for balancing security and performance.
- Database queries: Authentication performs a single lookup by email/username; ensure indexes on these fields.
- Token validation: Keep decoding lightweight; avoid heavy operations in middleware.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- 401 Unauthorized on login:
  - Verify credentials and that the user account is active.
  - Confirm the backend secret key and algorithm alignment.
- 403 Forbidden on protected endpoints:
  - Ensure the Authorization header is present and correctly formatted (Bearer).
  - Check that the token is unexpired and was issued by the same secret.
- 404 Not Found for current user:
  - The token subject may reference a deleted user; re-authenticate.
- Frontend redirects to login after 401:
  - The auth store clears the token and navigates to the home page; re-login to continue.

**Section sources**
- [auth.py](file://app/api/v1/endpoints/auth.py#L24-L27)
- [deps.py](file://app/api/deps.py#L31-L38)
- [api.ts](file://frontend/src/lib/api.ts#L27-L31)
- [auth.ts](file://frontend/src/store/auth.ts#L85-L88)

## Conclusion
OmniFair AI implements a straightforward, secure JWT-based authentication system with bcrypt password hashing, bearer token validation, and role-based access control. The backend enforces active user checks and provides typed token responses, while the frontend manages token lifecycle and integrates seamlessly with protected endpoints. For production, consider shortening token lifetimes, implementing refresh tokens, adding rate limiting, and enabling HTTPS and secure cookies.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Security Best Practices
- Use HTTPS in production to protect tokens in transit.
- Store the secret key securely and rotate periodically.
- Limit token lifetimes and implement refresh token rotation.
- Add rate limiting on login attempts and consider multi-factor authentication.
- Sanitize and validate all inputs; enforce strong password policies.
- Log authentication events for auditing and monitoring.

[No sources needed since this section provides general guidance]

### Compliance Considerations
- Protect personal data according to applicable privacy regulations.
- Implement data retention and deletion policies.
- Ensure audit logs capture authentication events without storing sensitive data unnecessarily.

[No sources needed since this section provides general guidance]

### Logout Procedures
- Remove the Authorization header from the client.
- Clear local storage/session for tokens and user data.
- Optionally invalidate the token server-side if refresh tokens are used.

**Section sources**
- [auth.ts](file://frontend/src/store/auth.ts#L65-L72)

### Token Expiration Handling
- Access tokens are generated with a fixed expiry from settings.
- On expiration, subsequent requests will fail; the frontend should detect 401 and prompt re-authentication.

**Section sources**
- [security.py](file://app/core/security.py#L17-L19)
- [config.py](file://app/core/config.py#L8-L8)
- [auth.py](file://app/api/v1/endpoints/auth.py#L28-L34)

### Security Headers Configuration
- Configure CORS origins appropriately.
- Enforce HTTPS and secure cookie flags in deployment.
- Consider adding HSTS and Content Security Policy headers at the reverse proxy level.

**Section sources**
- [config.py](file://app/core/config.py#L10-L19)