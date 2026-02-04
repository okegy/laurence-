# Frontend Architecture

<cite>
**Referenced Files in This Document**
- [layout.tsx](file://frontend/src/app/layout.tsx)
- [providers.tsx](file://frontend/src/components/providers.tsx)
- [auth.ts](file://frontend/src/store/auth.ts)
- [api.ts](file://frontend/src/lib/api.ts)
- [next.config.js](file://frontend/next.config.js)
- [page.tsx](file://frontend/src/app/page.tsx)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx)
- [tailwind.config.js](file://frontend/tailwind.config.js)
- [tsconfig.json](file://frontend/tsconfig.json)
- [package.json](file://frontend/package.json)
- [button.tsx](file://frontend/src/components/ui/button.tsx)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx)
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
This document describes the frontend architecture of the Next.js application. It covers the React component architecture with server-side rendering and static generation capabilities, the page routing system, layout hierarchy, and component composition patterns. It also documents state management using Zustand stores for authentication and global state, the UI component library built with shadcn/ui primitives and custom dialog systems, provider configuration for theme management, toast notifications, and API client setup. Finally, it addresses the build system with TailwindCSS styling, TypeScript configuration, and deployment optimizations, along with the authentication flow integration with backend JWT tokens and protected route handling.

## Project Structure
The frontend is organized under the Next.js App Router convention. Key areas:
- App shell and root layout: defines global metadata, fonts, and providers.
- Pages: route handlers under src/app for SSR/SSG and client navigation.
- Components: shared UI primitives and higher-order components.
- Store: centralized state via Zustand with persistence.
- Lib: API client and utilities.
- Hooks: reusable UI behaviors like toast notifications.
- Styles: TailwindCSS configuration and global CSS.

```mermaid
graph TB
subgraph "App Shell"
L["src/app/layout.tsx"]
end
subgraph "Providers"
P["src/components/providers.tsx"]
T["src/components/ui/toaster.tsx"]
U["src/hooks/use-toast.ts"]
end
subgraph "Pages"
H["src/app/page.tsx"]
D["src/app/dashboard/page.tsx"]
end
subgraph "Components"
LF["src/components/auth/login-form.tsx"]
BTN["src/components/ui/button.tsx"]
end
subgraph "State"
S["src/store/auth.ts"]
end
subgraph "Lib"
A["src/lib/api.ts"]
end
subgraph "Build Config"
N["next.config.js"]
TW["tailwind.config.js"]
TS["tsconfig.json"]
PKG["package.json"]
end
L --> P
L --> T
T --> U
H --> LF
D --> BTN
LF --> S
D --> S
LF --> A
D --> A
P --> S
P --> A
N --> A
PKG --> BTN
PKG --> LF
PKG --> D
TW --> BTN
TS --> H
TS --> D
```

**Diagram sources**
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L185)
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L1-L95)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [next.config.js](file://frontend/next.config.js#L1-L19)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [tsconfig.json](file://frontend/tsconfig.json#L1-L33)
- [package.json](file://frontend/package.json#L1-L50)

**Section sources**
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [next.config.js](file://frontend/next.config.js#L1-L19)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [tsconfig.json](file://frontend/tsconfig.json#L1-L33)
- [package.json](file://frontend/package.json#L1-L50)

## Core Components
- Root layout and providers: sets up global metadata, font loading, and wraps children with providers for state and notifications.
- Providers: initializes React Query client and triggers authentication checks on app load.
- Authentication store (Zustand): manages user, token, authentication state, and integrates with the API client.
- API client: central Axios instance with interceptors for auth and error handling, plus typed endpoint groups.
- UI primitives: shadcn/ui-inspired components using Radix UI and Tailwind utilities.
- Toast system: a lightweight, persistent toast manager with a provider and hook.

**Section sources**
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L185)

## Architecture Overview
The frontend follows a layered architecture:
- Presentation Layer: Next.js App Router pages and components.
- State Management: Zustand stores for authentication and derived UI state.
- Services: API client with interceptors for auth and error handling.
- UI Library: Reusable components built on Radix UI and styled with TailwindCSS.
- Infrastructure: Next.js configuration, Tailwind setup, and TypeScript paths.

```mermaid
graph TB
subgraph "Presentation"
HP["Home Page<br/>src/app/page.tsx"]
DP["Dashboard Page<br/>src/app/dashboard/page.tsx"]
LF["Login Form<br/>src/components/auth/login-form.tsx"]
end
subgraph "State"
AS["Auth Store<br/>src/store/auth.ts"]
end
subgraph "Services"
AC["API Client<br/>src/lib/api.ts"]
end
subgraph "UI"
BTN["Button<br/>src/components/ui/button.tsx"]
TST["Toaster Provider<br/>src/components/ui/toaster.tsx"]
UTS["use-toast Hook<br/>src/hooks/use-toast.ts"]
end
subgraph "Infrastructure"
RL["Root Layout<br/>src/app/layout.tsx"]
PR["Providers<br/>src/components/providers.tsx"]
NX["Next Config<br/>next.config.js"]
TW["Tailwind Config<br/>tailwind.config.js"]
TS["TypeScript Config<br/>tsconfig.json"]
end
RL --> PR
RL --> TST
PR --> AS
PR --> AC
HP --> LF
DP --> BTN
LF --> AS
LF --> AC
DP --> AS
DP --> AC
AC --> NX
BTN --> TW
LF --> BTN
DP --> BTN
RL --> TS
```

**Diagram sources**
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L1-L95)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L185)
- [next.config.js](file://frontend/next.config.js#L1-L19)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [tsconfig.json](file://frontend/tsconfig.json#L1-L33)

## Detailed Component Analysis

### Authentication Flow and Protected Routes
The authentication flow integrates JWT tokens with Zustand and the API client:
- On app load, Providers triggers a checkAuth to validate stored tokens.
- Login posts credentials to the backend and stores the JWT, updating the API client’s Authorization header.
- The API client handles 401 responses by redirecting to the home page.
- Pages enforce protection by checking authentication state and role-based redirects.

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant Providers as "Providers"
participant Store as "Auth Store"
participant API as "API Client"
participant Backend as "Backend API"
Browser->>Providers : Load app
Providers->>Store : checkAuth()
Store->>API : GET /auth/me (with Bearer)
API->>Backend : Forward request
Backend-->>API : User info or 401
API-->>Store : Response
alt Valid token
Store->>Store : Set user, isAuthenticated
else Invalid token
Store->>Store : logout() and clear headers
end
note over Browser,Providers : App ready with auth state
```

**Diagram sources**
- [providers.tsx](file://frontend/src/components/providers.tsx#L16-L29)
- [auth.ts](file://frontend/src/store/auth.ts#L74-L89)
- [api.ts](file://frontend/src/lib/api.ts#L23-L34)

**Section sources**
- [providers.tsx](file://frontend/src/components/providers.tsx#L1-L29)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L24-L44)

### Login Form and Validation
The login form uses React Hook Form with Zod for validation and communicates with the auth store and toast system:
- Validates username and password presence.
- Calls the store’s login method and displays success/error toasts.
- Disables inputs during submission.

```mermaid
flowchart TD
Start(["Form Submit"]) --> Validate["Validate Fields"]
Validate --> Valid{"Valid?"}
Valid --> |No| ShowErrors["Show field errors"]
Valid --> |Yes| CallLogin["Call store.login(username,password)"]
CallLogin --> Loading["Set loading state"]
Loading --> TryLogin["POST /auth/login"]
TryLogin --> Success{"Login OK?"}
Success --> |Yes| ToastSuccess["Show success toast"]
Success --> |No| ToastError["Show error toast"]
ToastSuccess --> Done(["Finish"])
ToastError --> Done
ShowErrors --> Done
```

**Diagram sources**
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L20-L50)
- [auth.ts](file://frontend/src/store/auth.ts#L32-L63)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L136-L163)

**Section sources**
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L1-L95)
- [auth.ts](file://frontend/src/store/auth.ts#L1-L100)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L185)

### Dashboard Page Composition
The dashboard page composes multiple UI elements and orchestrates data fetching:
- Protects the route by checking authentication and role.
- Loads metrics, recent deliveries, and available drivers concurrently.
- Renders cards, tabs, and lists using shared UI components.
- Provides navigation to delivery details and driver profiles.

```mermaid
sequenceDiagram
participant Page as "Dashboard Page"
participant Store as "Auth Store"
participant API as "API Client"
participant Analytics as "analyticsAPI"
participant Delivery as "deliveryAPI"
participant Driver as "driverAPI"
Page->>Store : Check isAuthenticated and user.role
alt Not authenticated or driver role
Page->>Page : Redirect to home/driver
else Admin/dispatcher
Page->>API : Concurrent fetch (dashboard, deliveries, drivers)
API->>Analytics : GET /analytics/dashboard
API->>Delivery : GET /deliveries?limit=10
API->>Driver : GET /drivers?available_only=true&limit=10
Analytics-->>API : Metrics
Delivery-->>API : Recent deliveries
Driver-->>API : Available drivers
API-->>Page : Data
Page->>Page : Render metrics and lists
end
```

**Diagram sources**
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L24-L64)
- [api.ts](file://frontend/src/lib/api.ts#L50-L79)

**Section sources**
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)

### UI Component Library and Theming
The UI library is built with shadcn/ui primitives using Radix UI and TailwindCSS:
- Components expose variant and size props with class merging utilities.
- TailwindCSS is configured with extended color scales, animations, and plugins.
- Global fonts and content scanning paths are defined for efficient builds.

```mermaid
classDiagram
class Button {
+variant : "default|destructive|outline|secondary|ghost|link"
+size : "default|sm|lg|icon"
+asChild : boolean
}
class CVARS {
+buttonVariants
}
class Utils {
+cn
}
Button --> CVARS : "uses variants"
Button --> Utils : "merges classes"
```

**Diagram sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L6-L33)

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)

### Toast Notification System
The toast system provides a lightweight notification mechanism:
- A hook-based API exposes toast creation and dismissal.
- A provider renders toasts with titles and descriptions.
- A queue enforces limits and auto-dismiss behavior.

```mermaid
sequenceDiagram
participant Component as "Any Component"
participant Hook as "use-toast"
participant Provider as "Toaster Provider"
Component->>Hook : toast({ title, description })
Hook->>Hook : Add toast to state
Hook-->>Provider : Notify subscribers
Provider->>Provider : Render toast list
Hook->>Hook : Auto-dismiss after delay
Provider->>Provider : Remove toast from DOM
```

**Diagram sources**
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L136-L163)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L13-L35)

**Section sources**
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L185)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)

## Dependency Analysis
The frontend relies on a focused set of libraries:
- Next.js runtime and App Router for SSR/SSG and routing.
- Zustand for state management with persistence.
- Axios for HTTP requests with interceptors.
- Radix UI primitives for accessible components.
- TailwindCSS for styling with utility-first approach.
- TypeScript for type safety and module resolution.

```mermaid
graph LR
PKG["package.json"]
NX["next.config.js"]
TW["tailwind.config.js"]
TS["tsconfig.json"]
PKG --> NX
PKG --> TW
PKG --> TS
subgraph "Runtime"
NX --> APP["Next.js App Router"]
end
subgraph "State"
PKG --> ZUS["zustand"]
end
subgraph "HTTP"
PKG --> AX["axios"]
end
subgraph "UI"
PKG --> RUI["@radix-ui/*"]
PKG --> TW
end
subgraph "Validation"
PKG --> RHF["react-hook-form"]
PKG --> ZOD["zod"]
end
```

**Diagram sources**
- [package.json](file://frontend/package.json#L12-L44)
- [next.config.js](file://frontend/next.config.js#L1-L19)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [tsconfig.json](file://frontend/tsconfig.json#L1-L33)

**Section sources**
- [package.json](file://frontend/package.json#L1-L50)
- [next.config.js](file://frontend/next.config.js#L1-L19)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [tsconfig.json](file://frontend/tsconfig.json#L1-L33)

## Performance Considerations
- Next.js optimizations: SWC minification and strict mode enabled.
- API proxying: Rewrites /api/* to backend host for simplified CORS handling.
- Client caching: React Query configured with retry and controlled refetch behavior.
- Build-time CSS: Tailwind purges unused styles based on configured content globs.
- Type-safe development: Strict TypeScript configuration prevents runtime errors.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Authentication loops or immediate redirects:
  - Verify Providers invokes checkAuth on load.
  - Confirm the auth store persists token and updates headers.
  - Check API interceptors for 401 handling.
- Toasts not appearing:
  - Ensure Toaster is rendered in the root layout.
  - Confirm use-toast hook is used within the provider scope.
- API errors or unauthorized:
  - Inspect the API client’s request/response interceptors.
  - Validate NEXT_PUBLIC_API_URL environment variable.
- Styling inconsistencies:
  - Verify Tailwind content globs include component paths.
  - Check for missing CSS imports in the root layout.

**Section sources**
- [providers.tsx](file://frontend/src/components/providers.tsx#L16-L29)
- [auth.ts](file://frontend/src/store/auth.ts#L74-L89)
- [api.ts](file://frontend/src/lib/api.ts#L23-L34)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L13-L35)
- [layout.tsx](file://frontend/src/app/layout.tsx#L22-L26)
- [next.config.js](file://frontend/next.config.js#L9-L16)
- [tailwind.config.js](file://frontend/tailwind.config.js#L4-L8)

## Conclusion
The frontend employs a clean, modular architecture leveraging Next.js App Router, Zustand for state, Radix UI primitives, and TailwindCSS for styling. Authentication is centralized with JWT handling and protected routing. The API client encapsulates HTTP concerns with interceptors, while the toast system provides unobtrusive feedback. The build system is optimized for performance and developer experience through Next.js, TypeScript, and Tailwind configurations.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Routing and Navigation
- Root layout defines the HTML shell and global providers.
- Home page conditionally renders the login form or redirects based on authentication and role.
- Dashboard page enforces role-based access and loads analytics data.

**Section sources**
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [page.tsx](file://frontend/src/app/page.tsx#L1-L68)
- [dashboard/page.tsx](file://frontend/src/app/dashboard/page.tsx#L24-L44)

### Theme and Styling Setup
- Tailwind content scanning includes pages, components, app, and src directories.
- Color palette and animations are extended for consistent design tokens.
- Plugins enable form styling and motion utilities.

**Section sources**
- [tailwind.config.js](file://frontend/tailwind.config.js#L4-L76)

### TypeScript Configuration
- Strict mode enabled with preserved JSX and bundler module resolution.
- Path aliases simplify imports across components, hooks, lib, and store.

**Section sources**
- [tsconfig.json](file://frontend/tsconfig.json#L2-L29)

### Environment and Deployment
- Next.js environment variables expose API URL and Mapbox token.
- API rewrites proxy /api/* to backend host for seamless integration.
- Package scripts support development, building, and type checking.

**Section sources**
- [next.config.js](file://frontend/next.config.js#L5-L16)
- [package.json](file://frontend/package.json#L5-L11)