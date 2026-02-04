# Authentication Endpoints

<cite>
**Referenced Files in This Document**
- [auth.py](file://backend/app/api/v1/endpoints/auth.py)
- [auth.py](file://backend/app/schemas/auth.py)
- [token.py](file://app/schemas/token.py)
- [security.py](file://backend/app/core/security.py)
- [config.py](file://backend/app/core/config.py)
- [user.py](file://backend/app/models/user.py)
- [api.py](file://backend/app/api/v1/api.py)
- [main.py](file://backend/app/main.py)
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
This document provides API documentation for the authentication endpoints exposed by the backend service. It focuses on:
- Login endpoint for obtaining an access token
- User info endpoint for retrieving the authenticated user’s profile
- Request/response schemas, error handling, and security considerations
- Practical cURL examples and recommended client-side token handling workflows

## Project Structure
The authentication endpoints are part of the versioned API (v1) and organized under the authentication router. The main application wires the v1 router and exposes the endpoints under the /api/v1 path.

```mermaid
graph TB
Client["Client"]
API["FastAPI App"]
V1["API Router v1"]
Auth["Auth Router (/auth)"]
Login["POST /api/v1/auth/login"]
Me["GET /api/v1/auth/me"]
Client --> API
API --> V1
V1 --> Auth
Auth --> Login
Auth --> Me
```

**Diagram sources**
- [api.py](file://backend/app/api/v1/api.py#L11-L12)
- [main.py](file://backend/app/main.py#L39-L39)

**Section sources**
- [api.py](file://backend/app/api/v1/api.py#L11-L12)
- [main.py](file://backend/app/main.py#L39-L39)

## Core Components
- Authentication endpoints module: Implements login and user info retrieval.
- Schemas: Define request/response models for tokens and user profiles.
- Security utilities: JWT creation, verification, and current user extraction.
- Configuration: Token expiration and secret key management.
- User model: Defines user attributes and roles used during authentication.

Key implementation references:
- Login endpoint definition and handler
- Token schema definition
- User info endpoint and current user dependency
- JWT creation and token verification utilities
- Configuration of token expiration and secret key

**Section sources**
- [auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)
- [auth.py](file://backend/app/schemas/auth.py#L9-L12)
- [auth.py](file://backend/app/schemas/auth.py#L21-L27)
- [security.py](file://backend/app/core/security.py#L20-L35)
- [security.py](file://backend/app/core/security.py#L56-L73)
- [config.py](file://backend/app/core/config.py#L22-L27)
- [user.py](file://backend/app/models/user.py#L16-L29)

## Architecture Overview
The authentication flow integrates FastAPI routing, SQLAlchemy ORM, Pydantic models, and JWT utilities. The login endpoint authenticates the user and issues a bearer token. Subsequent requests to protected endpoints use the Authorization header with the bearer token.

```mermaid
sequenceDiagram
participant C as "Client"
participant L as "Login Endpoint"
participant DB as "Database"
participant SEC as "Security Utils"
participant CFG as "Config"
C->>L : "POST /api/v1/auth/login"
L->>DB : "Find user by username or email"
DB-->>L : "User record"
L->>SEC : "Verify password"
SEC-->>L : "Match result"
L->>CFG : "Read ACCESS_TOKEN_EXPIRE_MINUTES"
L->>SEC : "Create access token with expiry"
SEC-->>L : "JWT access token"
L-->>C : "{access_token, token_type, expires_in}"
```

**Diagram sources**
- [auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)
- [security.py](file://backend/app/core/security.py#L20-L35)
- [config.py](file://backend/app/core/config.py#L22-L27)

## Detailed Component Analysis

### Login Endpoint: POST /api/v1/auth/login
Purpose:
- Accepts username/email and password credentials
- Authenticates the user
- Returns an access token with type and expiration

Request
- Method: POST
- Path: /api/v1/auth/login
- Content-Type: application/x-www-form-urlencoded
- Form fields:
  - username: string (email or username accepted)
  - password: string

Response
- Success (200 OK):
  - Body: Token schema
    - access_token: string (JWT)
    - token_type: string ("bearer")
    - expires_in: integer (seconds until expiration)
- Error (401 Unauthorized):
  - Body: Error details indicating incorrect credentials
  - Headers: WWW-Authenticate: Bearer
- Error (400 Bad Request):
  - Body: Error details for inactive user

Behavior highlights:
- Username or email can be provided via the username field
- Password verification uses hashed passwords
- Access token expiration configured via settings
- Token payload includes subject (user identifier) and expiration

Common cURL example:
- curl -X POST "http://localhost:8000/api/v1/auth/login" -H "Content-Type: application/x-www-form-urlencoded" -d "username=john&password=secret"

```mermaid
flowchart TD
Start(["POST /api/v1/auth/login"]) --> Parse["Parse form fields<br/>username, password"]
Parse --> FindUser["Query user by username or email"]
FindUser --> Found{"User found?"}
Found --> |No| Unauthorized["401 Unauthorized<br/>Incorrect username or password"]
Found --> |Yes| Verify["Verify password hash"]
Verify --> Verified{"Password valid?"}
Verified --> |No| Unauthorized
Verified --> Active{"User is active?"}
Active --> |No| Inactive["400 Bad Request<br/>Inactive user"]
Active --> Expires["Load ACCESS_TOKEN_EXPIRE_MINUTES"]
Expires --> Create["Create access token with expiry"]
Create --> Success["200 OK<br/>Token schema"]
```

**Diagram sources**
- [auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)
- [config.py](file://backend/app/core/config.py#L22-L27)

**Section sources**
- [auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)
- [auth.py](file://backend/app/schemas/auth.py#L9-L12)
- [security.py](file://backend/app/core/security.py#L20-L35)
- [config.py](file://backend/app/core/config.py#L22-L27)

### User Info Endpoint: GET /api/v1/auth/me
Purpose:
- Retrieve the authenticated user’s profile
- Requires a valid bearer token in the Authorization header

Request
- Method: GET
- Path: /api/v1/auth/me
- Headers:
  - Authorization: Bearer <access_token>

Response
- Success (200 OK):
  - Body: UserResponse schema
    - id: integer
    - email: string
    - username: string
    - full_name: string or null
    - role: enum value ("admin", "dispatcher", "driver")
    - is_active: boolean
- Error (401 Unauthorized):
  - Body: Error details indicating invalid or missing credentials
  - Headers: WWW-Authenticate: Bearer
- Error (404 Not Found):
  - Body: Error details if the user cannot be found

Common cURL example:
- curl -X GET "http://localhost:8000/api/v1/auth/me" -H "Authorization: Bearer eyJhbGciOiJI..."

```mermaid
sequenceDiagram
participant C as "Client"
participant M as "GET /api/v1/auth/me"
participant SEC as "Security Utils"
participant DB as "Database"
C->>M : "GET /api/v1/auth/me<br/>Authorization : Bearer <token>"
M->>SEC : "get_current_user()"
SEC->>SEC : "verify_token()"
SEC-->>M : "User ID"
M->>DB : "Fetch user by ID"
DB-->>M : "User record"
M-->>C : "200 OK<br/>UserResponse"
```

**Diagram sources**
- [auth.py](file://backend/app/api/v1/endpoints/auth.py#L99-L120)
- [security.py](file://backend/app/core/security.py#L56-L73)
- [user.py](file://backend/app/models/user.py#L16-L29)

**Section sources**
- [auth.py](file://backend/app/api/v1/endpoints/auth.py#L99-L120)
- [auth.py](file://backend/app/schemas/auth.py#L21-L27)
- [security.py](file://backend/app/core/security.py#L56-L73)
- [user.py](file://backend/app/models/user.py#L16-L29)

## Dependency Analysis
Authentication relies on several modules working together:
- Endpoints depend on database sessions and security utilities
- Schemas define the contract for tokens and user responses
- Configuration supplies token expiration and secret key
- User model defines roles and attributes used during authentication

```mermaid
graph LR
Endpoints["Auth Endpoints"] --> Schemas["Auth Schemas"]
Endpoints --> Security["Security Utils"]
Endpoints --> Config["Config"]
Endpoints --> UserModel["User Model"]
Security --> Config
```

**Diagram sources**
- [auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)
- [auth.py](file://backend/app/schemas/auth.py#L9-L12)
- [security.py](file://backend/app/core/security.py#L20-L35)
- [config.py](file://backend/app/core/config.py#L22-L27)
- [user.py](file://backend/app/models/user.py#L16-L29)

**Section sources**
- [auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)
- [auth.py](file://backend/app/schemas/auth.py#L9-L12)
- [security.py](file://backend/app/core/security.py#L20-L35)
- [config.py](file://backend/app/core/config.py#L22-L27)
- [user.py](file://backend/app/models/user.py#L16-L29)

## Performance Considerations
- Token expiration: The token lifetime is set via configuration and included in the token response. Clients should refresh tokens proactively before expiration to avoid repeated authentication failures.
- Password hashing: Password verification uses a secure hashing mechanism; avoid excessive login attempts to prevent resource exhaustion.
- Database queries: Authentication performs a single lookup by username or email and verifies the hash; ensure database indexing on username and email for optimal performance.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- 401 Unauthorized on login:
  - Cause: Incorrect username or password
  - Resolution: Verify credentials; ensure the username field can accept either email or username
- 400 Bad Request for inactive user:
  - Cause: Account is not active
  - Resolution: Contact administrator to activate the account
- 401 Unauthorized on /me:
  - Cause: Invalid, expired, or missing bearer token
  - Resolution: Re-authenticate to obtain a new token; ensure Authorization header is correctly formatted
- 404 Not Found on /me:
  - Cause: User record not found
  - Resolution: Confirm the token corresponds to an existing user

**Section sources**
- [auth.py](file://backend/app/api/v1/endpoints/auth.py#L74-L85)
- [auth.py](file://backend/app/api/v1/endpoints/auth.py#L107-L111)
- [security.py](file://backend/app/core/security.py#L56-L73)

## Conclusion
The authentication system provides a straightforward OAuth2-compatible login flow and a protected user info endpoint. Tokens are issued with configurable expiration and validated using JWT. Clients should handle token acquisition, storage, and renewal according to best practices to ensure secure and reliable access to protected resources.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Definitions

- POST /api/v1/auth/login
  - Description: Obtain an access token for future authenticated requests
  - Form Fields:
    - username: string (accepts email or username)
    - password: string
  - Success Response: 200 OK with Token schema
  - Error Responses: 401 Unauthorized (incorrect credentials), 400 Bad Request (inactive user)

- GET /api/v1/auth/me
  - Description: Get the authenticated user’s profile
  - Headers:
    - Authorization: Bearer <access_token>
  - Success Response: 200 OK with UserResponse schema
  - Error Responses: 401 Unauthorized (invalid or missing credentials), 404 Not Found (user not found)

**Section sources**
- [auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)
- [auth.py](file://backend/app/api/v1/endpoints/auth.py#L99-L120)
- [auth.py](file://backend/app/schemas/auth.py#L9-L12)
- [auth.py](file://backend/app/schemas/auth.py#L21-L27)

### Security Considerations
- Secret key management: Ensure the secret key is securely configured in production.
- Token expiration: Configure appropriate expiration intervals and enforce token refresh.
- Transport security: Use HTTPS to protect tokens in transit.
- Client-side storage: Store tokens securely (e.g., httpOnly cookies or secure storage mechanisms) and avoid exposing them in logs or URLs.

**Section sources**
- [config.py](file://backend/app/core/config.py#L22-L27)
- [security.py](file://backend/app/core/security.py#L20-L35)

### Practical cURL Examples
- Login:
  - curl -X POST "http://localhost:8000/api/v1/auth/login" -H "Content-Type: application/x-www-form-urlencoded" -d "username=john&password=secret"
- Fetch user info:
  - curl -X GET "http://localhost:8000/api/v1/auth/me" -H "Authorization: Bearer eyJhbGciOiJI..."

**Section sources**
- [auth.py](file://backend/app/api/v1/endpoints/auth.py#L62-L97)
- [auth.py](file://backend/app/api/v1/endpoints/auth.py#L99-L120)