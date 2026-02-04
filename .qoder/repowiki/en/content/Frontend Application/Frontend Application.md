# Frontend Application

<cite>
**Referenced Files in This Document**
- [layout.tsx](file://frontend/src/app/layout.tsx)
- [page.tsx](file://frontend/src/app/page.tsx)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx)
- [deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx)
- [providers.tsx](file://frontend/src/components/providers.tsx)
- [auth.ts](file://frontend/src/store/auth.ts)
- [api.ts](file://frontend/src/lib/api.ts)
- [button.tsx](file://frontend/src/components/ui/button.tsx)
- [card.tsx](file://frontend/src/components/ui/card.tsx)
- [input.tsx](file://frontend/src/components/ui/input.tsx)
- [select.tsx](file://frontend/src/components/ui/select.tsx)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx)
- [utils.ts](file://frontend/src/lib/utils.ts)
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
This document describes the Next.js frontend application for OmniFair AI, focusing on the React-based user interface. It covers component architecture, page routing, state management with Zustand, provider configuration for authentication and global state, and reusable UI components. It also documents the dispatcher dashboard, delivery management interface, and analytics visualization components. Guidance is included for integrating with backend APIs, composing components, and ensuring responsive design, accessibility, and cross-browser compatibility.

## Project Structure
The frontend is organized as a Next.js App Router application with a clear separation of concerns:
- Pages under app define routes and server/client behavior
- Components under components provide shared UI building blocks
- Store under store manages global state with Zustand
- Lib under lib centralizes API clients and utilities
- Types under types define shared TypeScript interfaces

```mermaid
graph TB
subgraph "App Router"
L["layout.tsx"]
H["page.tsx"]
D["dashboard/page.tsx"]
C["deliveries/create/page.tsx"]
end
subgraph "Providers"
P["providers.tsx"]
end
subgraph "State (Zustand)"
S["store/auth.ts"]
end
subgraph "UI Library"
B["components/ui/button.tsx"]
K["components/ui/card.tsx"]
I["components/ui/input.tsx"]
SE["components/ui/select.tsx"]
BA["components/ui/badge.tsx"]
end
subgraph "Lib"
A["lib/api.ts"]
U["lib/utils.ts"]
end
L --> P
P --> H
P --> D
P --> C
H --> S
D --> S
D --> A
C --> A
D --> U
C --> U
D --> B
D --> K
D --> BA
C --> B
C --> I
C --> SE
A --> U
```

**Diagram sources**
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L356)
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [card.tsx](file://frontend/src/components/ui/card.tsx#L1-L70)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L157)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L1-L35)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)

**Section sources**
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L356)
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [card.tsx](file://frontend/src/components/ui/card.tsx#L1-L70)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L157)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L1-L35)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)

## Core Components
- Authentication state and API integration via Zustand store
- Global providers for React Query and authentication initialization
- Centralized API client with interceptors and typed endpoints
- Reusable UI primitives (Button, Card, Input, Select, Badge) with Tailwind-based styling
- Utility functions for formatting and color mapping

Key responsibilities:
- Root layout composes Providers and global Toaster
- Home page handles redirect logic based on user role
- Dashboard aggregates metrics, recent deliveries, and available drivers
- Delivery creation form validates inputs and posts to backend
- Utilities provide consistent formatting and color classes

**Section sources**
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L356)
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)

## Architecture Overview
The frontend follows a layered architecture:
- Presentation layer: Next.js pages and shared components
- State layer: Zustand stores for authentication and derived UI state
- Services layer: Axios-based API client with interceptors
- Utilities layer: Formatting helpers and Tailwind class composition

```mermaid
graph TB
subgraph "Presentation"
HP["Home Page (page.tsx)"]
DP["Dashboard (dashboard/page.tsx)"]
CP["Create Delivery (deliveries/create/page.tsx)"]
end
subgraph "State"
AS["Auth Store (store/auth.ts)"]
end
subgraph "Services"
AX["Axios Client (lib/api.ts)"]
end
subgraph "Utilities"
UT["Utils (lib/utils.ts)"]
UI["UI Library (components/ui/*)"]
end
subgraph "Providers"
PR["Providers (components/providers.tsx)"]
end
PR --> HP
PR --> DP
PR --> CP
HP --> AS
DP --> AS
DP --> AX
CP --> AX
DP --> UT
CP --> UT
DP --> UI
CP --> UI
```

**Diagram sources**
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L356)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [card.tsx](file://frontend/src/components/ui/card.tsx#L1-L70)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L157)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L1-L35)

## Detailed Component Analysis

### Authentication and Providers
- Providers initializes React Query and runs authentication check on app load
- Auth store persists token and user info, exposes login/logout/checkAuth, and sets Authorization header on API client
- API client defines base URL, request/response interceptors, and typed endpoints for auth, deliveries, drivers, routes, and analytics

```mermaid
sequenceDiagram
participant R as "Root Layout"
participant PR as "Providers"
participant AS as "Auth Store"
participant AX as "API Client"
R->>PR : Render children
PR->>AS : checkAuth()
AS->>AX : GET /auth/me
AX-->>AS : User info or 401
AS-->>PR : isAuthenticated flag
PR-->>R : App ready
```

**Diagram sources**
- [layout.tsx](file://frontend/src/app/layout.tsx#L15-L30)
- [providers.tsx](file://frontend/src/components/providers.tsx#L16-L29)
- [auth.ts](file://frontend/src/store/auth.ts#L74-L89)
- [api.ts](file://frontend/src/lib/api.ts#L24-L34)

**Section sources**
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)

### Dashboard Interface for Dispatchers
- Loads dashboard metrics, recent deliveries, and available drivers concurrently
- Renders metrics cards, recent deliveries list, available drivers list, and analytics panels
- Uses utility functions for formatting and color mapping
- Provides navigation to delivery details and driver profiles

```mermaid
sequenceDiagram
participant DP as "Dashboard Page"
participant AS as "Auth Store"
participant AX as "API Client"
participant AN as "Analytics API"
participant DL as "Delivery API"
participant DR as "Driver API"
DP->>AS : Check auth and user role
DP->>AX : Parallel calls
AX->>AN : getDashboard()
AX->>DL : list({limit})
AX->>DR : list({available_only, limit})
AN-->>DP : Metrics
DL-->>DP : Recent deliveries
DR-->>DP : Available drivers
DP-->>DP : Render metrics and lists
```

**Diagram sources**
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L24-L64)
- [auth.ts](file://frontend/src/store/auth.ts#L14-L22)
- [api.ts](file://frontend/src/lib/api.ts#L50-L70)

**Section sources**
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [utils.ts](file://frontend/src/lib/utils.ts#L8-L50)

### Delivery Management Interface
- Create delivery form uses react-hook-form with Zod validation
- Submits to delivery endpoint and navigates to delivery details
- Displays validation errors and success/error toasts

```mermaid
flowchart TD
Start(["Form Submit"]) --> Validate["Validate with Zod"]
Validate --> Valid{"Valid?"}
Valid --> |No| ShowErrors["Render field errors"]
Valid --> |Yes| CallAPI["POST /deliveries"]
CallAPI --> Success{"HTTP 2xx?"}
Success --> |Yes| ToastSuccess["Show success toast"]
Success --> |Yes| Navigate["Navigate to delivery details"]
Success --> |No| ToastError["Show error toast"]
ShowErrors --> End(["Idle"])
ToastSuccess --> End
Navigate --> End
ToastError --> End
```

**Diagram sources**
- [deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L37-L83)
- [api.ts](file://frontend/src/lib/api.ts#L50-L58)

**Section sources**
- [deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L356)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)

### Analytics Visualization Components
- Dashboard aggregates system health and ML model status
- Metrics cards present key indicators with icons and trends
- Lists of recent deliveries and available drivers support quick actions

Note: Visualization libraries such as Recharts are not present in the current codebase. The dashboard currently renders static metrics and lists without charts.

**Section sources**
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L279-L347)
- [dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx#L1-L89)

### Reusable Component Library
- Button: Variants (default, destructive, outline, secondary, ghost, link) and sizes (default, sm, lg, icon)
- Card: Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter
- Input: Standard input with Tailwind classes
- Select: Radix UI powered select with scroll areas and item indicators
- Badge: Variants (default, secondary, destructive, outline)

Composition patterns:
- Use Button with variant/size props for consistent affordances
- Compose Card with header/content/footer sections for structured layouts
- Use Select for controlled dropdowns and Checkbox for toggles
- Apply Badge for status and severity indicators

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [card.tsx](file://frontend/src/components/ui/card.tsx#L1-L70)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L157)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L1-L35)

### Provider Configuration and Global State
- Providers wraps the app with React Query client and triggers authentication check
- Auth store persists token and user info, sets Authorization header, and handles logout
- API client centralizes baseURL, interceptors, and endpoint groups

Integration points:
- Auth store updates axios defaults for automatic Authorization header
- React Query configured with retry and refetch policies
- Toaster is rendered globally for notifications

**Section sources**
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)

### Routing and Navigation
- App Router pages define routes and client/server boundaries
- Next.js navigation is used for redirects and programmatic navigation
- Role-based routing ensures dispatchers and drivers land on appropriate dashboards

Patterns:
- Use client directive for interactive pages
- Redirect unauthenticated users to home
- Redirect based on user role to dashboard or driver route

**Section sources**
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L24-L44)

### Integration with Backend APIs
- API module exports typed endpoints for auth, deliveries, drivers, routes, and analytics
- Interceptors handle auth token injection and 401 responses
- Form submissions and list operations use these endpoints

Example patterns:
- Fetch multiple resources concurrently
- Handle submission errors with toasts
- Use endpoint-specific payloads and query params

**Section sources**
- [api.ts](file://frontend/src/lib/api.ts#L36-L88)
- [deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L63-L83)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L50-L64)

### Real-time Data Updates
- No explicit WebSocket or polling logic is present in the current codebase
- Consider adding polling intervals or subscriptions for live updates (e.g., delivery statuses, driver locations)
- For now, data is fetched on demand or on page load

[No sources needed since this section provides general guidance]

### Responsive Design Principles
- Grid layouts adapt columns based on screen size (e.g., metrics grid)
- Cards and forms use padding and spacing utilities for consistent spacing
- Typography scales appropriately across breakpoints

**Section sources**
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L103-L159)
- [deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L100-L116)

### Accessibility Compliance
- Semantic HTML elements (headings, paragraphs, labels)
- Focus-visible outlines and keyboard navigable components
- Proper labeling for form controls and buttons
- Color contrast maintained via Tailwind color roles

Recommendations:
- Ensure all interactive elements have visible focus styles
- Provide ARIA attributes where custom components are used
- Test with screen readers and keyboard-only navigation

[No sources needed since this section provides general guidance]

### Cross-browser Compatibility
- Uses modern JavaScript and React features compatible with latest browsers
- Tailwind CSS provides consistent rendering across environments
- Axios and React Query offer broad browser support

[No sources needed since this section provides general guidance]

## Dependency Analysis
```mermaid
graph LR
HP["page.tsx"] --> AS["store/auth.ts"]
DP["dashboard/page.tsx"] --> AS
DP --> AX["lib/api.ts"]
CP["deliveries/create/page.tsx"] --> AX
PR["components/providers.tsx"] --> AS
PR --> AX
DP --> UT["lib/utils.ts"]
CP --> UT
DP --> UI["components/ui/*"]
CP --> UI
```

**Diagram sources**
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L356)
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [card.tsx](file://frontend/src/components/ui/card.tsx#L1-L70)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L157)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L1-L35)

**Section sources**
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L356)
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)

## Performance Considerations
- Concurrent data fetching reduces total loading time
- Persisted auth store avoids redundant auth checks
- Minimal re-renders through component composition and local state
- Consider pagination for long lists and caching strategies for repeated queries

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Authentication failures: Verify token presence and 401 handling; ensure Authorization header is set
- Network errors: Inspect API interceptors and error toasts; confirm baseURL and endpoint paths
- Form validation errors: Review Zod schema and react-hook-form registration
- UI inconsistencies: Confirm Tailwind classes and component prop usage

**Section sources**
- [auth.ts](file://frontend/src/store/auth.ts#L59-L62)
- [api.ts](file://frontend/src/lib/api.ts#L24-L34)
- [deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L138-L140)

## Conclusion
The frontend implements a clean, modular architecture with clear separation between presentation, state, services, and utilities. Zustand manages authentication state efficiently, while React Query and Axios provide robust data fetching and error handling. The UI library offers consistent, accessible components. The dashboard and delivery management interfaces demonstrate practical patterns for role-based navigation, form validation, and data visualization. Future enhancements could include real-time updates, charting libraries for analytics, and expanded accessibility testing.

## Appendices
- Practical examples:
  - Auth login flow: see [login action](file://frontend/src/store/auth.ts#L32-L63)
  - Dashboard data loading: see [loadDashboardData](file://frontend/src/app/dashboard/page.tsx#L46-L64)
  - Create delivery submission: see [onSubmit](file://frontend/src/app/deliveries/create/page.tsx#L63-L83)
  - Button variants: see [buttonVariants](file://frontend/src/components/ui/button.tsx#L6-L33)
  - Card composition: see [Card parts](file://frontend/src/components/ui/card.tsx#L4-L69)
  - Input and Select usage: see [input](file://frontend/src/components/ui/input.tsx#L7-L21), [select](file://frontend/src/components/ui/select.tsx#L12-L29)
  - Badge usage: see [badgeVariants](file://frontend/src/components/ui/badge.tsx#L5-L23)
  - Formatting utilities: see [formatCurrency](file://frontend/src/lib/utils.ts#L8-L13), [formatDistance](file://frontend/src/lib/utils.ts#L15-L17), [getDifficultyColor](file://frontend/src/lib/utils.ts#L29-L34)