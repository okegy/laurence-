# Delivery Management Interface

<cite>
**Referenced Files in This Document**
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx)
- [page.tsx](file://frontend/src/app/deliveries/[id]/page.tsx)
- [api.ts](file://frontend/src/lib/api.ts)
- [utils.ts](file://frontend/src/lib/utils.ts)
- [index.ts](file://frontend/src/types/index.ts)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx)
- [button.tsx](file://frontend/src/components/ui/button.tsx)
- [input.tsx](file://frontend/src/components/ui/input.tsx)
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py)
- [delivery.py](file://backend/app/models/delivery.py)
- [delivery.py](file://backend/app/schemas/delivery.py)
- [external_apis.py](file://backend/app/services/external_apis.py)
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
This document provides comprehensive documentation for the delivery management interface focused on delivery creation, editing, and tracking workflows. It covers the delivery creation page with form validation, location handling, and difficulty assessment visualization; the delivery detail page showing assignment status, route information, and performance metrics; and the integration with external APIs for geocoding, distance calculation, and traffic data. The documentation also addresses responsive design considerations, accessibility compliance, and workflow optimization for dispatcher efficiency.

## Project Structure
The delivery management interface spans both frontend and backend components:
- Frontend pages and components handle user interactions, form validation, and UI rendering.
- Backend API endpoints manage delivery lifecycle, assignment, and explainability.
- External services integrate traffic and weather data for route analysis.

```mermaid
graph TB
subgraph "Frontend"
CreatePage["Create Delivery Page<br/>frontend/src/app/deliveries/create/page.tsx"]
DetailPage["Delivery Detail Page<br/>frontend/src/app/deliveries/[id]/page.tsx"]
API["API Client<br/>frontend/src/lib/api.ts"]
Utils["Formatting Utilities<br/>frontend/src/lib/utils.ts"]
Types["Type Definitions<br/>frontend/src/types/index.ts"]
Toast["Toast Hook<br/>frontend/src/hooks/use-toast.ts"]
Toaster["Toaster Component<br/>frontend/src/components/ui/toaster.tsx"]
end
subgraph "Backend"
Endpoints["Delivery Endpoints<br/>backend/app/api/v1/endpoints/deliveries.py"]
Models["Delivery Model<br/>backend/app/models/delivery.py"]
Schemas["Delivery Schemas<br/>backend/app/schemas/delivery.py"]
ExternalAPIs["External APIs Service<br/>backend/app/services/external_apis.py"]
end
CreatePage --> API
DetailPage --> API
API --> Endpoints
Endpoints --> Models
Endpoints --> Schemas
Endpoints --> ExternalAPIs
CreatePage --> Utils
DetailPage --> Utils
CreatePage --> Types
DetailPage --> Types
CreatePage --> Toast
DetailPage --> Toast
Toast --> Toaster
```

**Diagram sources**
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L356)
- [page.tsx](file://frontend/src/app/deliveries/[id]/page.tsx#L1-L501)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)
- [index.ts](file://frontend/src/types/index.ts#L1-L180)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L185)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L1-L354)
- [delivery.py](file://backend/app/models/delivery.py#L1-L88)
- [delivery.py](file://backend/app/schemas/delivery.py#L1-L79)
- [external_apis.py](file://backend/app/services/external_apis.py#L1-L234)

**Section sources**
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L356)
- [page.tsx](file://frontend/src/app/deliveries/[id]/page.tsx#L1-L501)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)
- [index.ts](file://frontend/src/types/index.ts#L1-L180)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L185)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L1-L354)
- [delivery.py](file://backend/app/models/delivery.py#L1-L88)
- [delivery.py](file://backend/app/schemas/delivery.py#L1-L79)
- [external_apis.py](file://backend/app/services/external_apis.py#L1-L234)

## Core Components
- Create Delivery Page: Implements form validation, submission handling, and user feedback via toast notifications. It manages form state for pickup/delivery locations, package/customer details, and priority settings.
- Delivery Detail Page: Displays route details, package information, assignment status, payment breakdown, timeline, and explainability insights. Supports manual and auto-assignment actions.
- API Layer: Provides typed endpoints for listing, retrieving, creating, assigning, updating status, and explaining deliveries.
- Utility Functions: Format currency, distance, duration, difficulty color, and date/time for consistent UI presentation.
- External Services: Integrate traffic and weather data to compute route metrics and difficulty factors.

**Section sources**
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L19-L83)
- [page.tsx](file://frontend/src/app/deliveries/[id]/page.tsx#L28-L96)
- [api.ts](file://frontend/src/lib/api.ts#L50-L79)
- [utils.ts](file://frontend/src/lib/utils.ts#L8-L50)
- [external_apis.py](file://backend/app/services/external_apis.py#L136-L190)

## Architecture Overview
The delivery management interface follows a client-server architecture:
- Frontend Next.js pages consume REST endpoints via an Axios-based API client.
- Backend FastAPI endpoints orchestrate delivery creation, assignment, status updates, and explainability generation.
- External services fetch traffic and weather data asynchronously to enrich route analysis.

```mermaid
sequenceDiagram
participant Dispatcher as "Dispatcher UI"
participant CreatePage as "Create Delivery Page"
participant API as "API Client"
participant Endpoints as "Delivery Endpoints"
participant External as "External APIs Service"
participant DB as "Database"
Dispatcher->>CreatePage : "Fill form and submit"
CreatePage->>API : "POST /api/v1/deliveries"
API->>Endpoints : "create_delivery()"
Endpoints->>External : "get_route_info()"
External-->>Endpoints : "Route metrics (distance, duration, traffic, weather)"
Endpoints->>DB : "Insert delivery record"
Endpoints->>DB : "Update difficulty and ML predictions"
DB-->>Endpoints : "Delivery with computed fields"
Endpoints-->>API : "DeliveryResponse"
API-->>CreatePage : "DeliveryResponse"
CreatePage-->>Dispatcher : "Show success and redirect"
```

**Diagram sources**
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L63-L83)
- [api.ts](file://frontend/src/lib/api.ts#L50-L58)
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L28-L105)
- [external_apis.py](file://backend/app/services/external_apis.py#L136-L190)

**Section sources**
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L63-L83)
- [api.ts](file://frontend/src/lib/api.ts#L50-L58)
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L28-L105)
- [external_apis.py](file://backend/app/services/external_apis.py#L136-L190)

## Detailed Component Analysis

### Create Delivery Page
The create delivery page implements a comprehensive form with validation, default values, and submission handling:
- Form Validation: Zod schema enforces required fields and numeric ranges for latitude/longitude and package attributes.
- Location Handling: Latitude and longitude fields accept decimal values; default coordinates are pre-filled for demonstration.
- Priority and Auto-Assignment: Priority dropdown and auto-assign checkbox control assignment behavior.
- Submission Flow: On submit, the form posts to the backend, displays success/error via toast, and navigates to the detail page.
- Error Handling: Try/catch around submission handles network or server errors and shows user-friendly messages.

```mermaid
flowchart TD
Start(["Form Mount"]) --> Defaults["Set Default Values<br/>NYC coordinates, priority, weights"]
Defaults --> UserInput["User Fills Form"]
UserInput --> Validate{"Zod Validation Passes?"}
Validate --> |No| ShowErrors["Display Field Errors"]
Validate --> |Yes| Submit["Call deliveryAPI.create()"]
Submit --> Success{"HTTP 2xx?"}
Success --> |Yes| ToastSuccess["Show Success Toast"]
ToastSuccess --> Redirect["Navigate to Delivery Detail"]
Success --> |No| ToastError["Show Error Toast"]
ShowErrors --> UserInput
Redirect --> End(["End"])
ToastError --> End
```

**Diagram sources**
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L19-L61)
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L63-L83)

**Section sources**
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L19-L83)
- [api.ts](file://frontend/src/lib/api.ts#L50-L58)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L136-L163)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L13-L35)

### Delivery Detail Page
The delivery detail page presents a comprehensive view of a delivery:
- Data Loading: Fetches delivery, explanation, assigned driver, and available drivers for manual assignment.
- Assignment Controls: Auto-assign button triggers fairness-aware assignment; manual assignment lists available drivers.
- Status Updates: Buttons to mark delivery as in-progress and completed update timestamps accordingly.
- Explainability: Tabs display difficulty factors, pay breakdown, and ML insights.
- Timeline: Visual timeline of creation, assignment, pickup, and delivery events.

```mermaid
sequenceDiagram
participant Dispatcher as "Dispatcher"
participant DetailPage as "Delivery Detail Page"
participant API as "API Client"
participant Drivers as "Drivers API"
participant Deliveries as "Deliveries API"
Dispatcher->>DetailPage : "Open delivery detail"
DetailPage->>API : "GET /deliveries/{id}"
API-->>DetailPage : "Delivery data"
alt "Assigned"
DetailPage->>API : "GET /deliveries/{id}/explanation"
API-->>DetailPage : "Explanation"
DetailPage->>Drivers : "GET /drivers/{id}"
Drivers-->>DetailPage : "Driver info"
end
alt "Pending"
DetailPage->>Drivers : "GET /drivers?available_only=true"
Drivers-->>DetailPage : "Available drivers"
end
Dispatcher->>DetailPage : "Click Auto-Assign"
DetailPage->>Deliveries : "POST /deliveries/{id}/assign"
Deliveries-->>DetailPage : "Assignment result"
DetailPage->>API : "Reload delivery data"
```

**Diagram sources**
- [page.tsx](file://frontend/src/app/deliveries/[id]/page.tsx#L41-L96)
- [api.ts](file://frontend/src/lib/api.ts#L50-L58)
- [api.ts](file://frontend/src/lib/api.ts#L60-L70)

**Section sources**
- [page.tsx](file://frontend/src/app/deliveries/[id]/page.tsx#L28-L96)
- [api.ts](file://frontend/src/lib/api.ts#L50-L79)
- [utils.ts](file://frontend/src/lib/utils.ts#L29-L50)
- [index.ts](file://frontend/src/types/index.ts#L32-L68)

### Backend Delivery Endpoints
The backend orchestrates delivery lifecycle operations:
- Creation: Computes route metrics via external APIs, calculates difficulty and ML predictions, sets base pay, and optionally schedules auto-assignment.
- Assignment: Validates pending status, selects available drivers, applies fairness scoring, updates delivery and driver records, and logs audit events.
- Status Updates: Transitions delivery states and timestamps, adjusts driver workload upon completion.
- Explainability: Returns detailed breakdown of difficulty factors, pay computation, and ML predictions.

```mermaid
classDiagram
class DeliveryEndpoint {
+create_delivery()
+assign_delivery()
+update_delivery_status()
+get_delivery_explanation()
}
class ExternalAPIService {
+get_traffic_factor()
+get_weather_factor()
+get_route_info()
}
class FairnessEngine {
+calculate_delivery_difficulty()
+assign_delivery_fairly()
+get_driver_fairness_metrics()
}
class MLService {
+predict_delivery_effort()
}
DeliveryEndpoint --> ExternalAPIService : "uses"
DeliveryEndpoint --> FairnessEngine : "uses"
DeliveryEndpoint --> MLService : "uses"
```

**Diagram sources**
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L28-L354)
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L234)

**Section sources**
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L28-L354)
- [external_apis.py](file://backend/app/services/external_apis.py#L136-L190)

### External API Integration
The external APIs service integrates traffic and weather data:
- Traffic Factor: Uses HERE Maps routing API to compare travel time with/without traffic and returns a capped factor.
- Weather Factor: Uses OpenWeather API to derive a weather impact factor based on conditions, wind, temperature, and visibility.
- Route Info: Computes distance using the Haversine formula, estimates base duration, and aggregates traffic and weather factors.

```mermaid
flowchart TD
Start(["Route Info Request"]) --> Traffic["Fetch Traffic Factor<br/>HERE Maps"]
Start --> Weather["Fetch Weather Factor<br/>OpenWeather"]
Traffic --> Combine["Combine Factors"]
Weather --> Combine
Combine --> Distance["Calculate Distance<br/>Haversine Formula"]
Distance --> Duration["Estimate Duration<br/>Base Speed + Traffic Factor"]
Duration --> Output["Return Route Info"]
```

**Diagram sources**
- [external_apis.py](file://backend/app/services/external_apis.py#L136-L190)
- [external_apis.py](file://backend/app/services/external_apis.py#L192-L210)

**Section sources**
- [external_apis.py](file://backend/app/services/external_apis.py#L136-L190)
- [external_apis.py](file://backend/app/services/external_apis.py#L192-L234)

## Dependency Analysis
The frontend and backend components exhibit clear separation of concerns:
- Frontend depends on typed APIs, shared utilities, and UI components.
- Backend encapsulates business logic, persistence, and external integrations.
- Communication occurs via REST endpoints with JSON payloads.

```mermaid
graph TB
CreatePage["Create Delivery Page"] --> API["API Client"]
DetailPage["Delivery Detail Page"] --> API
API --> Endpoints["Delivery Endpoints"]
Endpoints --> Models["Delivery Model"]
Endpoints --> Schemas["Delivery Schemas"]
Endpoints --> ExternalAPIs["External APIs Service"]
CreatePage --> Utils["Formatting Utilities"]
DetailPage --> Utils
CreatePage --> Types["Type Definitions"]
DetailPage --> Types
CreatePage --> Toast["Toast Hook"]
DetailPage --> Toast
Toast --> Toaster["Toaster Component"]
```

**Diagram sources**
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L356)
- [page.tsx](file://frontend/src/app/deliveries/[id]/page.tsx#L1-L501)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)
- [index.ts](file://frontend/src/types/index.ts#L1-L180)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L185)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L1-L354)
- [delivery.py](file://backend/app/models/delivery.py#L1-L88)
- [delivery.py](file://backend/app/schemas/delivery.py#L1-L79)
- [external_apis.py](file://backend/app/services/external_apis.py#L1-L234)

**Section sources**
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L356)
- [page.tsx](file://frontend/src/app/deliveries/[id]/page.tsx#L1-L501)
- [api.ts](file://frontend/src/lib/api.ts#L1-L88)
- [deliveries.py](file://backend/app/api/v1/endpoints/deliveries.py#L1-L354)

## Performance Considerations
- Asynchronous External Calls: Traffic and weather data are fetched concurrently to minimize latency during delivery creation.
- Caching and Defaults: When API keys are missing, default factors are used to avoid blocking operations.
- Client-Side Validation: Zod validation prevents unnecessary submissions and reduces server load.
- Background Tasks: Auto-assignment runs as background tasks to keep the main thread responsive.
- UI Responsiveness: Loading states and disabled buttons prevent duplicate submissions and improve perceived performance.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Authentication Errors: Responses with 401 trigger automatic redirection to the login page.
- Network Failures: Toast notifications inform users of submission failures; check API connectivity and credentials.
- Validation Errors: Zod schema errors display inline; ensure numeric ranges and required fields are met.
- Assignment Failures: Verify availability of drivers and pending status before attempting assignment.
- Explainability Data: Ensure the delivery is assigned so explanation endpoints return meaningful data.

**Section sources**
- [api.ts](file://frontend/src/lib/api.ts#L23-L34)
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L74-L82)
- [page.tsx](file://frontend/src/app/deliveries/[id]/page.tsx#L70-L85)

## Conclusion
The delivery management interface provides a robust, user-friendly system for creating, assigning, and tracking deliveries. It leverages strong form validation, clear UI feedback, and comprehensive explainability to support dispatcher efficiency. Integration with external traffic and weather APIs enriches route analysis, while backend services ensure fairness and transparency in assignment decisions.