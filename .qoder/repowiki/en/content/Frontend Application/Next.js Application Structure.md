# Next.js Application Structure

<cite>
**Referenced Files in This Document**
- [layout.tsx](file://frontend/src/app/layout.tsx)
- [page.tsx](file://frontend/src/app/page.tsx)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx)
- [deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx)
- [deliveries/[id]/page.tsx](file://frontend/src/app/deliveries/[id]/page.tsx)
- [providers.tsx](file://frontend/src/components/providers.tsx)
- [globals.css](file://frontend/src/app/globals.css)
- [tailwind.config.js](file://frontend/tailwind.config.js)
- [postcss.config.js](file://frontend/postcss.config.js)
- [next.config.js](file://frontend/next.config.js)
- [package.json](file://frontend/package.json)
- [auth.ts](file://frontend/src/store/auth.ts)
- [api.ts](file://frontend/src/lib/api.ts)
- [dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx)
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
This document explains the Next.js application structure for the React-based frontend. It focuses on the file-based routing system, page component organization, layout hierarchy, metadata and font configuration, the Providers wrapper for context/state management, and the global CSS architecture. It also covers routing patterns for delivery management, nested routes, server-side rendering and client-side hydration, and integration with the backend API layer.

## Project Structure
The frontend is organized under the Next.js App Router convention with a strict separation of app, components, hooks, lib, store, and types. Key areas:
- App directory: pages, layouts, and metadata for the root and nested routes
- Components: reusable UI primitives and higher-order components
- Store: global state via Zustand
- Lib: API clients and shared utilities
- Styles: Tailwind CSS with a custom design system

```mermaid
graph TB
subgraph "App Router"
RootLayout["Root Layout<br/>metadata + fonts + Providers"]
HomePage["Home Page<br/>login + redirect"]
Dashboard["Dashboard Page<br/>metrics + lists"]
DeliveriesCreate["Create Delivery Page<br/>form + validation"]
DeliveryDetail["Delivery Detail Page<br/>tabs + actions"]
end
subgraph "Components"
Providers["Providers<br/>React Query + auth check"]
DashboardMetrics["Dashboard Metrics<br/>cards + icons"]
end
subgraph "State"
AuthStore["Auth Store<br/>Zustand + persistence"]
end
subgraph "Styling"
GlobalsCSS["Globals CSS<br/>Tailwind + theme vars"]
TailwindConfig["Tailwind Config<br/>design tokens + plugins"]
PostCSS["PostCSS Config<br/>plugins"]
end
subgraph "API"
APIClient["API Client<br/>Axios + interceptors"]
end
RootLayout --> Providers
Providers --> AuthStore
HomePage --> AuthStore
Dashboard --> APIClient
DeliveriesCreate --> APIClient
DeliveryDetail --> APIClient
DashboardMetrics --> APIClient
RootLayout --> GlobalsCSS
GlobalsCSS --> TailwindConfig
TailwindConfig --> PostCSS
```

**Diagram sources**
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L356)
- [deliveries/[id]/page.tsx](file://frontend/src/app/deliveries/[id]/page.tsx#L1-L501)
- [dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx#L1-L89)
- [globals.css](file://frontend/src/app/globals.css#L1-L103)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [postcss.config.js](file://frontend/postcss.config.js#L1-L6)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)

**Section sources**
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [globals.css](file://frontend/src/app/globals.css#L1-L103)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [postcss.config.js](file://frontend/postcss.config.js#L1-L6)
- [next.config.js](file://frontend/next.config.js#L1-L19)

## Core Components
- Root layout: defines metadata, loads Inter font, applies global CSS, wraps children in Providers, and renders a toast sink
- Providers: initializes React Query, sets query defaults, and performs initial auth check on app load
- Global CSS and Tailwind: establishes design tokens, dark mode support, and custom utility classes
- API client: central Axios instance with request/response interceptors and typed endpoints
- Auth store: manages user session, login/logout, and persisted auth state

Key responsibilities:
- Routing: file-based routes under app directory define pages and nested structures
- Hydration: client directive on pages enables client-side navigation and state updates
- SSR: Next.js handles server rendering; client components hydrate on the client
- Styling: Tailwind layers base/theme/components/utilities with custom design tokens

**Section sources**
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [globals.css](file://frontend/src/app/globals.css#L1-L103)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)

## Architecture Overview
The frontend follows a layered architecture:
- Presentation layer: Next.js app directory pages and components
- State layer: Zustand stores for auth and derived UI state
- Services layer: API client module encapsulating backend communication
- Styling layer: Tailwind CSS with design tokens and custom utilities

```mermaid
graph TB
Browser["Browser"]
Next["Next.js Runtime<br/>SSR + Client Hydration"]
Layout["Root Layout<br/>metadata + fonts + Providers"]
Pages["Pages<br/>home, dashboard, deliveries"]
Components["UI Components<br/>cards, buttons, forms"]
State["Zustand Stores<br/>auth, UI state"]
Services["API Client<br/>Axios + interceptors"]
Backend["Backend API"]
Browser --> Next
Next --> Layout
Layout --> Pages
Pages --> Components
Components --> State
Components --> Services
Services --> Backend
```

**Diagram sources**
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [deliveries/[id]/page.tsx](file://frontend/src/app/deliveries/[id]/page.tsx#L1-L501)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)

## Detailed Component Analysis

### Root Layout and Metadata
- Defines site metadata and Open Graph keywords
- Loads Inter font subset for Latin and applies it to the body
- Wraps children with Providers and renders a toast sink
- Ensures global CSS is imported at the root level

```mermaid
flowchart TD
Start(["Render Root Layout"]) --> Meta["Set Metadata<br/>title + description + keywords"]
Meta --> Font["Load Inter Font<br/>Latin subset"]
Font --> Body["Apply Inter to Body"]
Body --> Providers["Wrap Children in Providers"]
Providers --> Toast["Render Toast Sink"]
Toast --> End(["Layout Complete"])
```

**Diagram sources**
- [layout.tsx](file://frontend/src/app/layout.tsx#L9-L30)

**Section sources**
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)

### Providers Wrapper
- Initializes React Query with retry and refetch policies
- Performs an auth check on mount to hydrate session state
- Exposes query client to descendant components

```mermaid
sequenceDiagram
participant App as "App"
participant Providers as "Providers"
participant AuthStore as "Auth Store"
participant QueryClient as "React Query"
App->>Providers : Render
Providers->>AuthStore : checkAuth()
AuthStore-->>Providers : isAuthenticated + user
Providers->>QueryClient : initialize client
Providers-->>App : children + toast sink
```

**Diagram sources**
- [providers.tsx](file://frontend/src/components/providers.tsx#L16-L29)
- [auth.ts](file://frontend/src/store/auth.ts#L74-L89)

**Section sources**
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)

### Home Page and Authentication Flow
- Client component that redirects authenticated users based on role
- Renders a login card backed by a dedicated form component
- Uses auth store for state and router for navigation

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant Home as "Home Page"
participant Auth as "Auth Store"
participant Router as "Next Router"
Browser->>Home : Navigate to "/"
Home->>Auth : read isAuthenticated + user
alt Authenticated
Home->>Router : push("/dashboard" or "/driver")
else Not authenticated
Home-->>Browser : render login form
end
```

**Diagram sources**
- [page.tsx](file://frontend/src/app/page.tsx#L9-L30)
- [auth.ts](file://frontend/src/store/auth.ts#L14-L22)

**Section sources**
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)

### Dashboard Page
- Client page that fetches metrics, recent deliveries, and available drivers
- Role checks ensure only admins/dispatchers see the dashboard
- Displays KPI cards, recent deliveries, available drivers, and analytics

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant Dashboard as "Dashboard Page"
participant Auth as "Auth Store"
participant API as "API Client"
Browser->>Dashboard : Navigate to "/dashboard"
Dashboard->>Auth : check isAuthenticated + role
alt Not authenticated or driver
Dashboard->>Browser : redirect("/")
else Admin/Dispatcher
Dashboard->>API : getDashboard(), listDeliveries(), listDrivers()
API-->>Dashboard : metrics, deliveries, drivers
Dashboard-->>Browser : render dashboard
end
```

**Diagram sources**
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L24-L64)
- [auth.ts](file://frontend/src/store/auth.ts#L14-L22)
- [api.ts](file://frontend/src/lib/api.ts#L50-L70)

**Section sources**
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)

### Create Delivery Page
- Client page with form validation using react-hook-form and Zod
- Submits new delivery requests and navigates to the created delivery detail
- Integrates with toast notifications for feedback

```mermaid
flowchart TD
Start(["Open Create Delivery"]) --> Form["Render Form<br/>fields + validation"]
Form --> Submit{"Submit?"}
Submit --> |Yes| CallAPI["Call deliveryAPI.create()"]
CallAPI --> Success{"Success?"}
Success --> |Yes| Toast["Show success toast"]
Toast --> Navigate["Navigate to /deliveries/{id}"]
Success --> |No| ErrorToast["Show error toast"]
Submit --> |No| Back["Back to previous page"]
```

**Diagram sources**
- [deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L37-L83)
- [api.ts](file://frontend/src/lib/api.ts#L50-L58)

**Section sources**
- [deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L356)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)

### Delivery Detail Page
- Dynamic route page that loads delivery, explanation, assigned driver, and available drivers
- Supports manual assignment and status transitions
- Displays timeline, payment breakdown, and explainability tabs

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant Detail as "Delivery Detail Page"
participant API as "API Client"
Browser->>Detail : Navigate to "/deliveries/[id]"
Detail->>API : get(id), getExplanation(id), get(driver_id)
API-->>Detail : delivery, explanation, driver
alt Pending
Detail->>API : list({available_only : true})
API-->>Detail : availableDrivers
end
Detail-->>Browser : render detail + controls
```

**Diagram sources**
- [deliveries/[id]/page.tsx](file://frontend/src/app/deliveries/[id]/page.tsx#L41-L68)
- [api.ts](file://frontend/src/lib/api.ts#L50-L70)

**Section sources**
- [deliveries/[id]/page.tsx](file://frontend/src/app/deliveries/[id]/page.tsx#L1-L501)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)

### Routing Patterns and Nested Routes
- File-based routing under app defines pages and nested structures
- Dynamic segments like [id] enable dynamic routes for delivery detail
- Nested folders like deliveries/create represent nested route segments

Example patterns:
- Root: app/page.tsx
- Dashboard: app/dashboard/page.tsx
- Create delivery: app/deliveries/create/page.tsx
- Delivery detail: app/deliveries/[id]/page.tsx

These patterns map directly to URLs and enable automatic route generation.

**Section sources**
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [deliveries/create/page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L356)
- [deliveries/[id]/page.tsx](file://frontend/src/app/deliveries/[id]/page.tsx#L1-L501)

### Server-Side Rendering, Static Generation, and Hydration
- Next.js handles SSR for pages by default; pages with client directive hydrate on the client
- The home page uses client directive and redirects after hydration
- Dashboard and delivery detail pages use client directive for interactivity and state
- No explicit static generation options are configured; defaults apply

Practical implications:
- Initial page load benefits from SSR; client directive enables dynamic behavior
- Client components should guard against SSR mismatches (already handled via client directive)

**Section sources**
- [page.tsx](file://frontend/src/app/page.tsx#L1-L2)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L2)
- [deliveries/[id]/page.tsx](file://frontend/src/app/deliveries/[id]/page.tsx#L1-L2)

### Global CSS Architecture and Responsive Design
- Tailwind is configured with base/theme/components/utilities layers
- Design tokens are defined as CSS variables for light/dark themes
- Plugins include animations and form styling
- Custom utility classes for fairness/difficulty indicators
- Responsive breakpoints and container constraints are defined in Tailwind config

Responsive principles:
- Grid and flex utilities drive responsive layouts
- Container constraints and screen sizes ensure readable content on all devices

**Section sources**
- [globals.css](file://frontend/src/app/globals.css#L1-L103)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [postcss.config.js](file://frontend/postcss.config.js#L1-L6)

### Font Loading Strategy (Inter)
- Inter font is loaded via next/font-google with a Latin subset
- Applied to the entire application body through className
- Reduces FOIT and improves performance by self-hosting font subsets

**Section sources**
- [layout.tsx](file://frontend/src/app/layout.tsx#L2-L7)

### Component Composition Patterns
- Higher-order wrappers: Providers composes query client and auth initialization
- Feature-specific pages: Dashboard and delivery detail pages orchestrate multiple API calls and present structured UI
- Reusable UI: Card, Button, Badge, Tabs components compose to build complex views
- Utility-driven components: DashboardMetrics encapsulates metric cards for reuse

**Section sources**
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [deliveries/[id]/page.tsx](file://frontend/src/app/deliveries/[id]/page.tsx#L1-L501)
- [dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx#L1-L89)

### Backend API Integration
- Centralized API client with baseURL pointing to backend API version
- Request interceptor allows auth store to manage tokens
- Response interceptor handles 401 globally
- Typed endpoints for auth, deliveries, drivers, routes, and analytics

Integration highlights:
- Environment variable NEXT_PUBLIC_API_URL rewrites requests to backend
- Auth store persists token and injects Authorization header
- Pages consume typed endpoints for type-safe data fetching

**Section sources**
- [next.config.js](file://frontend/next.config.js#L5-L16)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)

## Dependency Analysis
The frontend depends on Next.js runtime, React Query for caching, Zustand for state, and Tailwind for styling. The API client depends on Axios and environment variables.

```mermaid
graph LR
Next["Next.js Runtime"]
React["React + ReactDOM"]
Query["React Query"]
Zustand["Zustand"]
Tailwind["Tailwind CSS"]
Axios["Axios"]
Env["Environment Variables"]
Next --> React
React --> Query
React --> Zustand
React --> Tailwind
Zustand --> Axios
Axios --> Env
```

**Diagram sources**
- [package.json](file://frontend/package.json#L12-L43)
- [next.config.js](file://frontend/next.config.js#L5-L16)
- [api.ts](file://frontend/src/lib/api.ts#L1-L10)

**Section sources**
- [package.json](file://frontend/package.json#L1-L50)
- [next.config.js](file://frontend/next.config.js#L1-L19)

## Performance Considerations
- Use client directive judiciously to avoid unnecessary client hydration
- Leverage React Query caching and retries to minimize network overhead
- Keep font subsets minimal (Latin) to reduce payload
- Utilize Tailwind utilities to avoid bloated custom CSS
- Prefer server rendering for initial page loads; defer heavy client work to user interaction

## Troubleshooting Guide
Common issues and resolutions:
- Authentication errors: 401 responses trigger global redirect to home; ensure auth store clears state and removes token
- API rewrites: Verify NEXT_PUBLIC_API_URL matches backend URL; confirm rewrite rules in next.config.js
- Hydration mismatch: Ensure client directive is present on pages requiring client state or effects
- Styling inconsistencies: Confirm Tailwind content paths include all components and pages

**Section sources**
- [api.ts](file://frontend/src/lib/api.ts#L24-L34)
- [next.config.js](file://frontend/next.config.js#L9-L16)
- [page.tsx](file://frontend/src/app/page.tsx#L1-L2)

## Conclusion
The Next.js application employs a clean, scalable architecture with file-based routing, a root layout managing metadata and fonts, a Providers wrapper for state and caching, and a robust API integration layer. The design system built on Tailwind ensures consistent, responsive UIs, while the routing patterns support efficient delivery management workflows from creation to detail views.