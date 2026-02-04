# State Management with Zustand

<cite>
**Referenced Files in This Document**
- [auth.ts](file://frontend/src/store/auth.ts)
- [api.ts](file://frontend/src/lib/api.ts)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx)
- [providers.tsx](file://frontend/src/components/providers.tsx)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx)
- [layout.tsx](file://frontend/src/app/layout.tsx)
- [page.tsx](file://frontend/src/app/page.tsx)
- [auth.py](file://app/api/v1/endpoints/auth.py)
- [token.py](file://app/schemas/token.py)
- [user.py](file://app/models/user.py)
- [index.ts](file://frontend/src/types/index.ts)
- [package.json](file://frontend/package.json)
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
This document explains the state management system built with Zustand for the frontend application. It focuses on global application state and authentication management, covering user session lifecycle, token handling, role-based access patterns, middleware usage, persistence strategies, and integration with React components. It also documents the toast notification system for user feedback, API integration patterns, error handling strategies, state hydration, server-side synchronization, debugging techniques, and advanced Zustand patterns such as selectors, computed values, and store composition.

## Project Structure
The state management system spans three main areas:
- Authentication store implemented with Zustand and persisted to storage
- Axios-based API client with interceptors for auth and error handling
- Toast notification system with a provider and UI renderer
- Provider wrapper that hydrates authentication on app load and wires React Query

```mermaid
graph TB
subgraph "Frontend"
A["Zustand Auth Store<br/>frontend/src/store/auth.ts"]
B["Axios API Client<br/>frontend/src/lib/api.ts"]
C["Toast Hook & Reducer<br/>frontend/src/hooks/use-toast.ts"]
D["Toast UI Renderer<br/>frontend/src/components/ui/toaster.tsx"]
E["App Providers<br/>frontend/src/components/providers.tsx"]
F["Login Form<br/>frontend/src/components/auth/login-form.tsx"]
G["Root Layout<br/>frontend/src/app/layout.tsx"]
H["Home Page<br/>frontend/src/app/page.tsx"]
end
subgraph "Backend"
I["Auth Endpoints<br/>app/api/v1/endpoints/auth.py"]
J["Token Schema<br/>app/schemas/token.py"]
K["User Model<br/>app/models/user.py"]
end
F --> A
A --> B
B --> I
I --> J
K --> I
E --> A
G --> D
H --> A
```

**Diagram sources**
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L185)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L1-L95)
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [auth.py](file://app/api/v1/endpoints/auth.py#L1-L41)
- [token.py](file://app/schemas/token.py#L1-L9)
- [user.py](file://app/models/user.py#L1-L24)

**Section sources**
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L185)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L1-L95)
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [auth.py](file://app/api/v1/endpoints/auth.py#L1-L41)
- [token.py](file://app/schemas/token.py#L1-L9)
- [user.py](file://app/models/user.py#L1-L24)

## Core Components
- Zustand Auth Store: Manages user identity, JWT token, authentication state, loading flags, and async actions for login, logout, and session verification. Uses the persist middleware to synchronize token and user state across browser sessions.
- Axios API Client: Centralized HTTP client with request/response interceptors. Sets Authorization header from the store and handles 401 responses by redirecting to the home page.
- Toast System: A lightweight, Redux-like reducer-driven toast manager with imperative API and React hook for consumption.
- Providers Wrapper: Initializes React Query and triggers authentication hydration on app load via the auth store’s checkAuth action.
- UI Integration: Root layout mounts the toast provider; login form consumes the auth store and toast hook to present feedback.

Key implementation references:
- Auth store definition and actions: [auth.ts](file://frontend/src/store/auth.ts#L24-L99)
- Persist middleware configuration: [auth.ts](file://frontend/src/store/auth.ts#L91-L99)
- API client and interceptors: [api.ts](file://frontend/src/lib/api.ts#L1-L34)
- Toast hook and reducer: [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L70-L121)
- Providers hydration: [providers.tsx](file://frontend/src/components/providers.tsx#L16-L22)
- Toast UI renderer: [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L13-L34)

**Section sources**
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L185)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)

## Architecture Overview
The authentication flow integrates the frontend Zustand store, Axios interceptors, and backend endpoints. On successful login, the store persists the token and user profile, sets the Authorization header, and redirects authenticated users to appropriate dashboards. On app load, the store checks the persisted token and synchronizes state server-side.

```mermaid
sequenceDiagram
participant U as "User"
participant LF as "LoginForm<br/>login-form.tsx"
participant AS as "AuthStore<br/>auth.ts"
participant AX as "Axios Client<br/>api.ts"
participant BE as "Auth Endpoint<br/>auth.py"
U->>LF : "Submit credentials"
LF->>AS : "login(username, password)"
AS->>AX : "POST /auth/login (FormData)"
AX->>BE : "HTTP Request"
BE-->>AX : "200 OK {access_token}"
AX-->>AS : "Response with token"
AS->>AX : "Set Authorization : Bearer <token>"
AS->>AX : "GET /auth/me"
AX->>BE : "HTTP Request"
BE-->>AX : "200 OK {user}"
AX-->>AS : "User profile"
AS-->>LF : "State updated (token, user, isAuthenticated)"
LF-->>U : "Toast success"
```

**Diagram sources**
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L33-L50)
- [auth.ts](file://frontend/src/store/auth.ts#L32-L62)
- [api.ts](file://frontend/src/lib/api.ts#L37-L47)
- [auth.py](file://app/api/v1/endpoints/auth.py#L14-L34)

**Section sources**
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L1-L95)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [auth.py](file://app/api/v1/endpoints/auth.py#L1-L41)

## Detailed Component Analysis

### Authentication Store (Zustand)
The auth store encapsulates:
- State: user profile, JWT token, authentication flag, and loading indicator
- Actions: login, logout, and checkAuth
- Middleware: persist to localStorage/sessionStorage with selective serialization

Implementation highlights:
- Async login composes two API calls: token retrieval followed by user profile fetch
- Token is propagated to the Axios defaults for subsequent requests
- checkAuth validates the persisted token against the backend and logs out on failure
- Persist configuration serializes only token, user, and isAuthenticated to minimize stored payload

```mermaid
flowchart TD
Start(["login(username, password)"]) --> SetLoading["Set isLoading = true"]
SetLoading --> PostLogin["POST /auth/login with FormData"]
PostLogin --> HasToken{"Has access_token?"}
HasToken --> |No| ResetLoading["Set isLoading = false"]
ResetLoading --> ThrowErr["Throw error"]
HasToken --> |Yes| SaveToken["Save token in Axios defaults"]
SaveToken --> FetchMe["GET /auth/me"]
FetchMe --> SetState["Set token, user, isAuthenticated, isLoading=false"]
SetState --> End(["Done"])
subgraph "checkAuth()"
CA1["If !token return"]
CA2["Set Authorization: Bearer token"]
CA3["GET /auth/me"]
CA4["Set user, isAuthenticated"]
CA5["On error: logout()"]
end
```

**Diagram sources**
- [auth.ts](file://frontend/src/store/auth.ts#L32-L89)

**Section sources**
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)

### API Client and Interceptors
The Axios client centralizes:
- Base URL construction from environment variable
- Request interceptor (placeholder for future token injection)
- Response interceptor handling 401 by redirecting to home
- Named API modules for auth, deliveries, drivers, routes, and analytics

Integration points:
- Auth store sets Authorization header after login
- Global 401 handler ensures consistent logout behavior

**Section sources**
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)

### Toast Notification System
The toast system provides:
- Imperative API: toast(options) returns { id, dismiss, update }
- React hook: useToast() exposes toasts array and imperative controls
- Reducer-driven state machine supporting add/update/dismiss/remove
- UI renderer mapping toasts to Radix toast components

Usage pattern:
- LoginForm triggers toast on success or error after login
- Toaster component renders toasts globally in the app layout

**Section sources**
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L185)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L33-L50)
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)

### Providers Hydration and SSR Considerations
The Providers component:
- Initializes React Query with retry and focus behavior
- Invokes checkAuth on mount to hydrate authentication state from storage
- Wraps the entire app tree

This ensures:
- Immediate restoration of authentication state on page load
- Consistent token propagation to API calls

**Section sources**
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)

### Role-Based Access Control (RBAC)
The backend defines user roles and a mock role checker for access control. The frontend recognizes role-based routing and UI behavior through the user role field in the auth store.

- Backend role model and endpoint: [user.py](file://app/models/user.py#L10-L21), [auth.py](file://app/api/v1/endpoints/auth.py#L14-L34)
- Frontend role-aware routing: [page.tsx](file://frontend/src/app/page.tsx#L13-L22)
- Types for user role: [index.ts](file://frontend/src/types/index.ts#L3-L10)

Note: The backend role checker demonstrates the intended RBAC pattern; ensure the frontend aligns with backend roles for production deployments.

**Section sources**
- [user.py](file://app/models/user.py#L1-L24)
- [auth.py](file://app/api/v1/endpoints/auth.py#L1-L41)
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [index.ts](file://frontend/src/types/index.ts#L1-L180)

### State Update Patterns, Selectors, and Computed Values
- Selectors: Components subscribe to slices of state using store selectors (e.g., checking isAuthenticated and user role)
- Async Updates: Actions orchestrate multiple async steps and update state atomically
- Computed Values: Derived data (e.g., role-based navigation) computed in components based on selected state
- Store Composition: Auth store coordinates with API client and toast system

References:
- Selector usage in LoginForm and Home page: [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L22-L23), [page.tsx](file://frontend/src/app/page.tsx#L11)
- Async login and checkAuth: [auth.ts](file://frontend/src/store/auth.ts#L32-L89)

**Section sources**
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L1-L95)
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)

### Persistence Strategies
- Persist middleware configured with a custom partializer to store only token, user, and isAuthenticated
- Storage key: omnifair-auth
- Ensures secure and minimal persistence of sensitive data

**Section sources**
- [auth.ts](file://frontend/src/store/auth.ts#L91-L99)

### Side Effects and Async State Updates
- Login side effects: network requests, header mutation, state updates, and toast notifications
- Logout side effects: header cleanup and state reset
- checkAuth side effects: server sync and automatic logout on failure

**Section sources**
- [auth.ts](file://frontend/src/store/auth.ts#L32-L89)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L33-L50)

### Debugging Techniques
- Enable Zustand Devtools in development for time-travel debugging and action inspection
- Inspect localStorage under the storage key to verify persisted auth state
- Use console logging inside store actions during development
- Verify Authorization header propagation in browser network tab

[No sources needed since this section provides general guidance]

## Dependency Analysis
External libraries and their roles:
- Zustand: state store with middleware support
- Axios: HTTP client with interceptors
- react-hook-form + zod: form validation and submission
- @radix-ui/react-toast: toast UI primitives
- react-query: caching and background sync

```mermaid
graph LR
Z["zustand"] --> S["frontend/src/store/auth.ts"]
AX["axios"] --> L["frontend/src/lib/api.ts"]
RHF["react-hook-form + zod"] --> F["frontend/src/components/auth/login-form.tsx"]
RADIX["@radix-ui/react-toast"] --> T["frontend/src/hooks/use-toast.ts"]
RADIX --> U["frontend/src/components/ui/toaster.tsx"]
RQ["react-query"] --> P["frontend/src/components/providers.tsx"]
```

**Diagram sources**
- [package.json](file://frontend/package.json#L34-L43)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L4)
- [api.ts](file://frontend/src/lib/api.ts#L1-L10)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L1-L11)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L12)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L11)
- [providers.tsx](file://frontend/src/components/providers.tsx#L4-L5)

**Section sources**
- [package.json](file://frontend/package.json#L1-L50)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L4)
- [api.ts](file://frontend/src/lib/api.ts#L1-L10)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L1-L11)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L12)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L11)
- [providers.tsx](file://frontend/src/components/providers.tsx#L4-L5)

## Performance Considerations
- Prefer narrow selectors to minimize re-renders in components
- Debounce or batch frequent state updates where applicable
- Use React Query for caching and background refetching to reduce redundant network calls
- Avoid storing large payloads in the persisted store; keep only essential fields
- Limit toast queue size to prevent UI slowdowns

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- 401 Unauthorized after login
  - Ensure the Authorization header is set in the Axios defaults after login
  - Confirm the response interceptor behavior and redirect logic
  - References: [auth.ts](file://frontend/src/store/auth.ts#L47-L48), [api.ts](file://frontend/src/lib/api.ts#L23-L34)
- Token not persisted across browser restarts
  - Verify the persist middleware configuration and storage key
  - Confirm the partialize function includes token and user fields
  - References: [auth.ts](file://frontend/src/store/auth.ts#L91-L99)
- Toasts not appearing
  - Ensure the Toaster component is mounted in the app layout
  - Verify useToast is called within a provider context
  - References: [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L13-L34), [layout.tsx](file://frontend/src/app/layout.tsx#L23-L26)
- Role-based navigation incorrect
  - Validate user role values and routing logic
  - References: [page.tsx](file://frontend/src/app/page.tsx#L13-L22), [index.ts](file://frontend/src/types/index.ts#L3-L10)

**Section sources**
- [auth.ts](file://frontend/src/store/auth.ts#L32-L89)
- [api.ts](file://frontend/src/lib/api.ts#L23-L34)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [index.ts](file://frontend/src/types/index.ts#L1-L180)

## Conclusion
The Zustand-based state management system provides a clean, scalable foundation for global state and authentication. By combining a focused auth store, robust API client with interceptors, and a lightweight toast system, the application achieves predictable state updates, consistent error handling, and excellent developer ergonomics. The persist middleware enables seamless hydration, while selectors and computed values keep components efficient and maintainable.

## Appendices

### Connecting Stores to React Components
- Subscribe to slices of state using store selectors
- Trigger async actions from event handlers
- Combine with react-hook-form for validated submissions
- Example references:
  - LoginForm selector usage: [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L22-L23)
  - Home page authentication guard: [page.tsx](file://frontend/src/app/page.tsx#L11-L22)

**Section sources**
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L1-L95)
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)

### Handling Async State Updates and Side Effects
- Encapsulate async flows in store actions
- Update loading flags around async operations
- Surface errors via toasts and rethrow for upstream handling
- Example references:
  - Async login and error handling: [auth.ts](file://frontend/src/store/auth.ts#L32-L62)
  - Toast feedback in LoginForm: [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L33-L50)

**Section sources**
- [auth.ts](file://frontend/src/store/auth.ts#L32-L62)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L33-L50)

### State Hydration and Server-Side Synchronization
- On app load, call checkAuth to validate persisted token
- On 401, automatically log out and clear persisted state
- Example references:
  - Providers hydration: [providers.tsx](file://frontend/src/components/providers.tsx#L19-L22)
  - checkAuth implementation: [auth.ts](file://frontend/src/store/auth.ts#L74-L89)

**Section sources**
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [auth.ts](file://frontend/src/store/auth.ts#L74-L89)

### Practical Examples of Selectors, Computed Values, and Store Composition
- Narrow selectors for minimal re-renders
- Computed role-based routing in Home page
- Store composition: auth store orchestrates API and toast systems
- Example references:
  - Selector usage: [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L22-L23), [page.tsx](file://frontend/src/app/page.tsx#L11)
  - Role-aware routing: [page.tsx](file://frontend/src/app/page.tsx#L13-L22)
  - Store composition: [auth.ts](file://frontend/src/store/auth.ts#L1-L4)

**Section sources**
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L1-L95)
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L4)