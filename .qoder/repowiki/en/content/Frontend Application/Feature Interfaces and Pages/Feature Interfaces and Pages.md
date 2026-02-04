# Feature Interfaces and Pages

<cite>
**Referenced Files in This Document**
- [frontend/src/app/dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx)
- [frontend/src/app/deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx)
- [frontend/src/components/dashboard/dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx)
- [frontend/src/components/dashboard/delivery-list.tsx](file://frontend/src/components/dashboard/delivery-list.tsx)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts)
- [frontend/src/lib/utils.ts](file://frontend/src/lib/utils.ts)
- [frontend/src/store/auth.ts](file://frontend/src/store/auth.ts)
- [frontend/src/types/index.ts](file://frontend/src/types/index.ts)
- [backend/app/api/v1/endpoints/analytics.py](file://backend/app/api/v1/endpoints/analytics.py)
- [backend/app/api/v1/endpoints/dispatch.py](file://backend/app/api/v1/endpoints/dispatch.py)
- [backend/app/api/v1/endpoints/drivers.py](file://backend/app/api/v1/endpoints/drivers.py)
- [backend/app/api/v1/endpoints/deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py)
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
This document focuses on the feature-specific interfaces and pages for the dispatcher dashboard, delivery management, and administrative functions. It explains how the dashboard page visualizes metrics, lists recent deliveries, and integrates with backend analytics. It documents the delivery creation interface with form validation, location fields, and difficulty assessment integration. It also covers dialog-based UI components for creating deliveries and managing assignments, component composition patterns, data fetching strategies, and real-time update considerations. Accessibility, responsive design, and user experience patterns are addressed, along with integration examples for Mapbox and Recharts, and authentication guards for protected routes.

## Project Structure
The feature interfaces are implemented in the frontend under Next.js app routing, with dedicated pages and shared UI components. Backend endpoints expose analytics, dispatch, drivers, and deliveries APIs. Shared types define the data contracts between frontend and backend.

```mermaid
graph TB
subgraph "Frontend"
DPage["Dashboard Page<br/>frontend/src/app/dashboard/page.tsx"]
CDPg["Create Delivery Page<br/>frontend/src/app/deliveries/create/page.tsx"]
DMComp["Dashboard Metrics Component<br/>frontend/src/components/dashboard/dashboard-metrics.tsx"]
DLComp["Delivery List Component<br/>frontend/src/components/dashboard/delivery-list.tsx"]
API["API Layer<br/>frontend/src/lib/api.ts"]
Utils["Utilities<br/>frontend/src/lib/utils.ts"]
AuthStore["Auth Store<br/>frontend/src/store/auth.ts"]
Types["Shared Types<br/>frontend/src/types/index.ts"]
end
subgraph "Backend"
Analytics["Analytics Endpoint<br/>backend/app/api/v1/endpoints/analytics.py"]
Dispatch["Dispatch Endpoint<br/>backend/app/api/v1/endpoints/dispatch.py"]
Drivers["Drivers Endpoint<br/>backend/app/api/v1/endpoints/drivers.py"]
Deliveries["Deliveries Endpoint<br/>backend/app/api/v1/endpoints/deliveries.py"]
end
DPage --> API
CDPg --> API
DMComp --> API
DLComp --> API
API --> Analytics
API --> Dispatch
API --> Drivers
API --> Deliveries
DPage --> Utils
DPage --> AuthStore
CDPg --> Utils
DLComp --> Utils
DPage --> Types
CDPg --> Types
DLComp --> Types
```

**Diagram sources**
- [frontend/src/app/dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [frontend/src/app/deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L356)
- [frontend/src/components/dashboard/dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx#L1-L89)
- [frontend/src/components/dashboard/delivery-list.tsx](file://frontend/src/components/dashboard/delivery-list.tsx#L1-L206)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [frontend/src/lib/utils.ts](file://frontend/src/lib/utils.ts#L1-L50)
- [frontend/src/store/auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [frontend/src/types/index.ts](file://frontend/src/types/index.ts#L1-L180)
- [backend/app/api/v1/endpoints/analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L1-L321)
- [backend/app/api/v1/endpoints/dispatch.py](file://backend/app/api/v1/endpoints/dispatch.py#L1-L350)
- [backend/app/api/v1/endpoints/drivers.py](file://backend/app/api/v1/endpoints/drivers.py#L1-L131)
- [backend/app/api/v1/endpoints/deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L1-L77)

**Section sources**
- [frontend/src/app/dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [frontend/src/app/deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L356)
- [frontend/src/components/dashboard/dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx#L1-L89)
- [frontend/src/components/dashboard/delivery-list.tsx](file://frontend/src/components/dashboard/delivery-list.tsx#L1-L206)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [frontend/src/lib/utils.ts](file://frontend/src/lib/utils.ts#L1-L50)
- [frontend/src/store/auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [frontend/src/types/index.ts](file://frontend/src/types/index.ts#L1-L180)
- [backend/app/api/v1/endpoints/analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L1-L321)
- [backend/app/api/v1/endpoints/dispatch.py](file://backend/app/api/v1/endpoints/dispatch.py#L1-L350)
- [backend/app/api/v1/endpoints/drivers.py](file://backend/app/api/v1/endpoints/drivers.py#L1-L131)
- [backend/app/api/v1/endpoints/deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L1-L77)

## Core Components
- Dashboard page orchestrates loading of analytics, recent deliveries, and available drivers via concurrent API calls, renders metrics cards, and provides tabs for deliveries, drivers, and analytics.
- Delivery creation page validates inputs with Zod, manages form state with React Hook Form, and submits to the backend with user feedback via toast notifications.
- Dialog-based components encapsulate reusable modals for creating deliveries and viewing details, composed with list and metrics components.
- Utilities provide currency, distance, duration formatting and color mapping for difficulty and fairness scores.
- Authentication store manages tokens, user info, and protected route guards via API interceptors and route guards.

**Section sources**
- [frontend/src/app/dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L24-L64)
- [frontend/src/app/deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L19-L83)
- [frontend/src/components/dashboard/delivery-list.tsx](file://frontend/src/components/dashboard/delivery-list.tsx#L13-L32)
- [frontend/src/lib/utils.ts](file://frontend/src/lib/utils.ts#L8-L50)
- [frontend/src/store/auth.ts](file://frontend/src/store/auth.ts#L24-L90)

## Architecture Overview
The frontend pages call the API layer, which communicates with backend endpoints. The analytics endpoint aggregates metrics, while dispatch, drivers, and deliveries endpoints support assignment and listing operations. Authentication is enforced via API interceptors and route guards.

```mermaid
sequenceDiagram
participant U as "User"
participant DP as "Dashboard Page"
participant API as "API Layer"
participant AN as "Analytics Endpoint"
participant DL as "Deliveries Endpoint"
participant DR as "Drivers Endpoint"
U->>DP : "Navigate to Dashboard"
DP->>API : "GET /analytics/dashboard"
API->>AN : "Fetch dashboard metrics"
AN-->>API : "Metrics payload"
DP->>API : "GET /deliveries?limit=10"
API->>DL : "List recent deliveries"
DL-->>API : "Deliveries list"
DP->>API : "GET /drivers?available_only=true&limit=10"
API->>DR : "List available drivers"
DR-->>API : "Drivers list"
API-->>DP : "Combined data"
DP-->>U : "Render metrics and lists"
```

**Diagram sources**
- [frontend/src/app/dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L46-L64)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts#L81-L88)
- [backend/app/api/v1/endpoints/analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L20-L90)
- [backend/app/api/v1/endpoints/deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L10-L21)
- [backend/app/api/v1/endpoints/drivers.py](file://backend/app/api/v1/endpoints/drivers.py#L71-L80)

## Detailed Component Analysis

### Dashboard Page
- Responsibilities:
  - Loads dashboard metrics, recent deliveries, and available drivers concurrently.
  - Renders metrics cards, tabs for deliveries/drivers/analytics, and navigation to delivery details.
  - Enforces authentication and role checks to redirect non-admin users appropriately.
- Data fetching strategy:
  - Uses Promise.all to parallelize three API calls.
  - Handles loading states and error logging.
- Real-time updates:
  - No polling or WebSocket integration is present in the current implementation.
  - Suggests adding periodic refetch or event-driven refresh for live updates.

```mermaid
flowchart TD
Start(["Mount Dashboard"]) --> CheckAuth["Check Auth & Role"]
CheckAuth --> IsAuth{"Authenticated and not driver?"}
IsAuth --> |No| Redirect["Redirect to home or driver page"]
IsAuth --> |Yes| FetchData["Concurrent API Calls"]
FetchData --> Metrics["Analytics Dashboard"]
FetchData --> Deliveries["Recent Deliveries"]
FetchData --> Drivers["Available Drivers"]
Metrics --> Render["Render Metrics Cards"]
Deliveries --> Render
Drivers --> Render
Render --> Tabs["Tabs: Deliveries/Drivers/Analytics"]
Tabs --> End(["Ready"])
```

**Diagram sources**
- [frontend/src/app/dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L32-L64)

**Section sources**
- [frontend/src/app/dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L24-L64)
- [backend/app/api/v1/endpoints/analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L20-L90)
- [backend/app/api/v1/endpoints/deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L10-L21)
- [backend/app/api/v1/endpoints/drivers.py](file://backend/app/api/v1/endpoints/drivers.py#L71-L80)

### Delivery Creation Interface
- Form validation:
  - Zod schema enforces address presence, coordinate ranges, weight/value bounds, and priority enumeration.
  - React Hook Form integrates with Zod resolver for client-side validation.
- Location selection:
  - Latitude/longitude fields are numeric inputs with step support for precision.
- Difficulty assessment integration:
  - The backend computes difficulty factors and final difficulty score during assignment and payment calculations.
- Submission and feedback:
  - On success, navigates to the newly created delivery’s detail page; on error, displays a toast notification.

```mermaid
sequenceDiagram
participant U as "User"
participant CD as "Create Delivery Page"
participant HF as "React Hook Form"
participant API as "API Layer"
participant DL as "Deliveries Endpoint"
U->>CD : "Fill form and submit"
CD->>HF : "Validate with Zod schema"
HF-->>CD : "Validation result"
CD->>API : "POST /deliveries"
API->>DL : "Create delivery"
DL-->>API : "Created delivery"
API-->>CD : "Response"
CD->>CD : "Toast success or error"
CD-->>U : "Navigate to delivery detail"
```

**Diagram sources**
- [frontend/src/app/deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L19-L83)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts#L50-L58)
- [backend/app/api/v1/endpoints/deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L23-L34)

**Section sources**
- [frontend/src/app/deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L19-L83)
- [backend/app/api/v1/endpoints/deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L23-L34)

### Dialog-Based UI Components
- Composition pattern:
  - DeliveryList composes CreateDeliveryDialog and DeliveryDetailsDialog.
  - Dialogs manage open/close state and propagate success/update callbacks to parent components.
- Interaction model:
  - Clicking a delivery item opens the details dialog; opening the create dialog triggers a refetch after successful creation.

```mermaid
classDiagram
class DeliveryList {
+state deliveries
+state loading
+state showCreateDialog
+state selectedDelivery
+fetchDeliveries()
+getStatusColor(status)
+getPriorityColor(priority)
}
class CreateDeliveryDialog {
+props open
+props onOpenChange
+props onSuccess
}
class DeliveryDetailsDialog {
+props delivery
+props open
+props onOpenChange
+props onUpdate
}
DeliveryList --> CreateDeliveryDialog : "renders"
DeliveryList --> DeliveryDetailsDialog : "renders"
```

**Diagram sources**
- [frontend/src/components/dashboard/delivery-list.tsx](file://frontend/src/components/dashboard/delivery-list.tsx#L13-L206)

**Section sources**
- [frontend/src/components/dashboard/delivery-list.tsx](file://frontend/src/components/dashboard/delivery-list.tsx#L13-L206)

### Dashboard Metrics Component
- Purpose:
  - Renders four KPI cards with icons and trends; falls back to skeleton loaders when data is unavailable.
- Data contract:
  - Expects a metrics object matching the shared type definition.

```mermaid
flowchart TD
Start(["Render DashboardMetrics"]) --> HasData{"Has metrics data?"}
HasData --> |No| Skeleton["Render skeleton cards"]
HasData --> |Yes| BuildMetrics["Build metrics array"]
BuildMetrics --> Loop["Loop over metrics"]
Loop --> Card["Render metric card with icon and trend"]
Card --> End(["Done"])
```

**Diagram sources**
- [frontend/src/components/dashboard/dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx#L10-L89)

**Section sources**
- [frontend/src/components/dashboard/dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx#L10-L89)
- [frontend/src/types/index.ts](file://frontend/src/types/index.ts#L122-L149)

### Data Fetching Strategies and Real-Time Updates
- Concurrent fetching:
  - Dashboard uses Promise.all to reduce latency by fetching metrics, deliveries, and drivers in parallel.
- Pagination and limits:
  - Delivery listing uses limit parameters to constrain result sets.
- Real-time updates:
  - No polling or subscription is implemented in the current code.
  - Recommendations:
    - Introduce periodic refetch intervals or WebSocket connections for live updates.
    - Cache invalidation on create/update/delete actions.

**Section sources**
- [frontend/src/app/dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L50-L54)
- [frontend/src/components/dashboard/delivery-list.tsx](file://frontend/src/components/dashboard/delivery-list.tsx#L23-L26)

### Authentication Guards and Protected Routes
- Authentication store:
  - Manages login, logout, and token persistence.
  - Sets Authorization header for API requests.
- API interceptors:
  - Automatically redirects to home on 401 responses.
- Route guards:
  - Dashboard checks authentication and role; redirects unauthorized users.
  - Backend endpoints enforce roles via dependency functions.

```mermaid
sequenceDiagram
participant U as "User"
participant AS as "Auth Store"
participant API as "API Layer"
participant BE as "Backend Endpoint"
U->>AS : "login(username, password)"
AS->>API : "POST /auth/login"
API->>BE : "Login"
BE-->>API : "Token"
API-->>AS : "Token"
AS->>API : "GET /auth/me"
API->>BE : "Get current user"
BE-->>API : "User info"
API-->>AS : "User info"
AS-->>U : "Authenticated"
```

**Diagram sources**
- [frontend/src/store/auth.ts](file://frontend/src/store/auth.ts#L32-L62)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts#L12-L34)
- [backend/app/api/v1/endpoints/dispatch.py](file://backend/app/api/v1/endpoints/dispatch.py#L45-L85)

**Section sources**
- [frontend/src/store/auth.ts](file://frontend/src/store/auth.ts#L24-L90)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts#L12-L34)
- [frontend/src/app/dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L32-L44)
- [backend/app/api/v1/endpoints/dispatch.py](file://backend/app/api/v1/endpoints/dispatch.py#L45-L85)

### Accessibility and Responsive Design
- Accessibility:
  - Semantic HTML and proper labeling for inputs and buttons.
  - Keyboard navigable forms and dialogs.
  - Toast notifications provide accessible feedback.
- Responsive design:
  - Tailwind-based responsive grids and spacing adapt to mobile/tablet/desktop.
  - Cards and tabs adjust layout based on viewport width.

**Section sources**
- [frontend/src/app/dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L103-L159)
- [frontend/src/app/deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L118-L172)

### Integration Examples
- Mapbox for route visualization:
  - Use the Mapbox GL JS library to render routes derived from delivery coordinates and driver locations.
  - Example integration steps:
    - Initialize Mapbox in a component and add source/layer for route geometry.
    - Update the route dynamically when a delivery or driver changes.
- Recharts for performance metrics:
  - Use Recharts Line or Bar components to visualize fairness scores, revenue trends, and ML model performance.
  - Example integration steps:
    - Fetch analytics data from the backend and map to chart series.
    - Render charts inside the analytics tab of the dashboard.
- Authentication guards:
  - Use the auth store and API interceptors to protect routes and enforce role-based access.

[No sources needed since this section provides general guidance]

## Dependency Analysis
The frontend components depend on shared types, utilities, and the API layer. The API layer depends on backend endpoints. The backend endpoints depend on CRUD services and domain models.

```mermaid
graph LR
Types["Types<br/>frontend/src/types/index.ts"] --> DPage["Dashboard Page"]
Types --> CDPg["Create Delivery Page"]
Types --> DLComp["Delivery List"]
Utils["Utils<br/>frontend/src/lib/utils.ts"] --> DPage
Utils --> CDPg
Utils --> DLComp
API["API Layer<br/>frontend/src/lib/api.ts"] --> Analytics["Analytics Endpoint"]
API --> Dispatch["Dispatch Endpoint"]
API --> Drivers["Drivers Endpoint"]
API --> Deliveries["Deliveries Endpoint"]
DPage --> API
CDPg --> API
DLComp --> API
```

**Diagram sources**
- [frontend/src/types/index.ts](file://frontend/src/types/index.ts#L1-L180)
- [frontend/src/lib/utils.ts](file://frontend/src/lib/utils.ts#L1-L50)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [backend/app/api/v1/endpoints/analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L1-L321)
- [backend/app/api/v1/endpoints/dispatch.py](file://backend/app/api/v1/endpoints/dispatch.py#L1-L350)
- [backend/app/api/v1/endpoints/drivers.py](file://backend/app/api/v1/endpoints/drivers.py#L1-L131)
- [backend/app/api/v1/endpoints/deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L1-L77)

**Section sources**
- [frontend/src/types/index.ts](file://frontend/src/types/index.ts#L1-L180)
- [frontend/src/lib/utils.ts](file://frontend/src/lib/utils.ts#L1-L50)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [backend/app/api/v1/endpoints/analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L1-L321)
- [backend/app/api/v1/endpoints/dispatch.py](file://backend/app/api/v1/endpoints/dispatch.py#L1-L350)
- [backend/app/api/v1/endpoints/drivers.py](file://backend/app/api/v1/endpoints/drivers.py#L1-L131)
- [backend/app/api/v1/endpoints/deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L1-L77)

## Performance Considerations
- Parallelize initial loads to minimize TTFB and improve perceived performance.
- Implement pagination or virtualization for long lists.
- Debounce search/filter inputs to avoid excessive API calls.
- Cache frequently accessed data (e.g., metrics) with short TTLs.
- Lazy-load heavy components (e.g., charts) to reduce initial bundle size.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Authentication failures:
  - Verify token presence and validity; ensure API interceptors set Authorization header.
  - On 401 responses, the interceptor redirects to the home page.
- Form validation errors:
  - Confirm Zod schema matches backend expectations for coordinates and numeric ranges.
- Network errors:
  - Check API URL configuration and CORS settings.
- Role-based access:
  - Ensure backend role checks are satisfied; dashboard redirects non-admin users.

**Section sources**
- [frontend/src/store/auth.ts](file://frontend/src/store/auth.ts#L65-L89)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts#L23-L34)
- [frontend/src/app/dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L32-L44)
- [backend/app/api/v1/endpoints/dispatch.py](file://backend/app/api/v1/endpoints/dispatch.py#L45-L85)

## Conclusion
The dispatcher dashboard and delivery management interfaces are built around clean separation of concerns: pages orchestrate data fetching, components encapsulate UI logic, and shared utilities and types ensure consistency. The backend exposes robust analytics, dispatch, drivers, and deliveries endpoints. To enhance the system, integrate real-time updates, expand dialog-based interactions, and incorporate visualization libraries for richer insights while maintaining accessibility and responsive design.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices
- Example API usage patterns:
  - Fetch dashboard metrics: analyticsAPI.getDashboard()
  - List deliveries: deliveryAPI.list({ limit })
  - Create delivery: deliveryAPI.create(payload)
  - List available drivers: driverAPI.list({ available_only: true, limit })

**Section sources**
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts#L81-L88)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts#L50-L58)
- [frontend/src/lib/api.ts](file://frontend/src/lib/api.ts#L60-L70)