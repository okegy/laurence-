# Analytics and Reporting Endpoints

<cite>
**Referenced Files in This Document**
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py)
- [audit_log.py](file://app/models/audit_log.py)
- [audit_log.py](file://app/schemas/audit_log.py)
- [audit_service.py](file://backend/app/services/audit_service.py)
- [crud_audit_log.py](file://app/crud/crud_audit_log.py)
- [fairness_engine.py](file://app/services/fairness_engine.py)
- [fairness.py](file://app/api/v1/endpoints/fairness.py)
- [fairness_metric.py](file://app/models/fairness_metric.py)
- [fairness_metric.py](file://app/schemas/fairness_metric.py)
- [api.py](file://backend/app/api/v1/api.py)
- [api.py](file://app/api/v1/api.py)
- [api.ts](file://frontend/src/lib/api.ts)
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
This document provides comprehensive API documentation for analytics and reporting endpoints focused on:
- Dashboard metrics endpoint for system performance indicators
- Fairness report endpoint for team comparison metrics and bias detection results
- Audit trail endpoint for compliance logging and change tracking

It covers request parameters, response structures, and practical examples for generating compliance reports and monitoring system fairness over time.

## Project Structure
The analytics endpoints are exposed under the `/api/v1/analytics` route and integrated via the main API router. The backend analytics module includes:
- Dashboard metrics aggregation
- Fairness report generation
- ML performance metrics
- Audit trail retrieval
- Manual model retraining trigger

```mermaid
graph TB
Client["Client Application"] --> API["FastAPI Router<br/>/api/v1/analytics"]
API --> Dashboard["GET /dashboard"]
API --> FairnessReport["GET /fairness-report"]
API --> MLP["GET /ml-performance"]
API --> AuditTrail["GET /audit-trail"]
API --> Retrain["POST /retrain-model"]
subgraph "Models and Schemas"
M1["AuditLog Model"]
M2["FairnessMetric Model"]
S1["AuditLog Schema"]
S2["FairnessMetric Schema"]
end
subgraph "Services"
Svc1["AuditService"]
Svc2["FairnessEngine"]
end
Dashboard --> Svc2
FairnessReport --> Svc2
MLP --> Svc2
AuditTrail --> Svc1
Retrain --> Svc2
```

**Diagram sources**
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L1-L321)
- [audit_log.py](file://app/models/audit_log.py#L1-L52)
- [audit_log.py](file://app/schemas/audit_log.py#L1-L35)
- [audit_service.py](file://backend/app/services/audit_service.py#L1-L222)
- [fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [fairness_metric.py](file://app/models/fairness_metric.py#L1-L51)
- [fairness_metric.py](file://app/schemas/fairness_metric.py#L1-L43)
- [api.py](file://backend/app/api/v1/api.py#L1-L16)

**Section sources**
- [api.py](file://backend/app/api/v1/api.py#L1-L16)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L1-L321)

## Core Components
- Dashboard Metrics Endpoint: Aggregates delivery, driver, financial, fairness, and ML model status metrics for real-time dashboards.
- Fairness Report Endpoint: Generates team-wide fairness metrics, driver performance comparisons, and actionable recommendations.
- Audit Trail Endpoint: Retrieves compliance logs with optional filters for action type, entity type, and time window.
- ML Performance Endpoint: Provides model performance metrics and recent prediction quality indicators.
- Retrain Model Endpoint: Manually triggers model retraining for machine learning components.

**Section sources**
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L20-L90)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L92-L165)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L221-L263)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L167-L219)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L265-L278)

## Architecture Overview
The analytics endpoints integrate with domain services and persistence layers to deliver structured insights and compliance data.

```mermaid
sequenceDiagram
participant C as "Client"
participant R as "Analytics Router"
participant S as "Services"
participant D as "Database"
C->>R : GET /api/v1/analytics/dashboard
R->>S : Aggregate metrics (deliveries, drivers, finances)
S->>D : Query Delivery/Driver/ML tables
D-->>S : Results
S-->>R : Aggregated metrics
R-->>C : JSON response
C->>R : GET /api/v1/analytics/fairness-report?days=7
R->>S : Compute driver performance and fairness score
S->>D : Query Assignments/Deliveries
D-->>S : Results
S-->>R : Report with recommendations
R-->>C : JSON response
C->>R : GET /api/v1/analytics/audit-trail?days=7&limit=50
R->>S : Fetch audit logs with filters
S->>D : Query AuditLog
D-->>S : Results
S-->>R : Logs
R-->>C : JSON response
```

**Diagram sources**
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L20-L90)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L92-L165)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L221-L263)
- [audit_service.py](file://backend/app/services/audit_service.py#L204-L222)

## Detailed Component Analysis

### Dashboard Metrics Endpoint
- Path: `GET /api/v1/analytics/dashboard`
- Purpose: Provide system performance indicators including delivery counts, driver availability, revenue, fairness metrics, and ML model status.
- Authentication: Requires a current user context.
- Response fields:
  - delivery_metrics: total, pending, active, completed_today
  - driver_metrics: total, available, utilization_rate
  - financial_metrics: revenue_today, revenue_week, avg_delivery_value
  - fairness_metrics: avg_difficulty, fairness_score
  - ml_model: status, version, last_training, should_retrain

```mermaid
flowchart TD
Start(["Request: GET /analytics/dashboard"]) --> Time["Compute time windows"]
Time --> QueryDeliveries["Count Deliveries and filter statuses"]
QueryDeliveries --> QueryDrivers["Count Drivers and availability"]
QueryDrivers --> Revenue["Sum revenue for today and week"]
Revenue --> Fairness["Avg difficulty over recent deliveries"]
Fairness --> ML["Fetch ML model info"]
ML --> Build["Build metrics payload"]
Build --> End(["Response: JSON"])
```

**Diagram sources**
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L20-L90)

**Section sources**
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L20-L90)

### Fairness Report Endpoint
- Path: `GET /api/v1/analytics/fairness-report`
- Purpose: Generate a comprehensive fairness report over a specified number of days, including driver performance metrics and system-wide fairness indicators.
- Authentication: Dispatcher role required.
- Query parameters:
  - days: Number of days to analyze (default: 7)
- Response fields:
  - period: start_date, end_date, days
  - overall_fairness: score, difficulty_variance, pay_variance
  - driver_performance: per-driver metrics (driver_id, driver_name, total_deliveries, total_distance, total_pay, avg_difficulty, pay_per_hour, workload_score)
  - recommendations: list of actionable insights

```mermaid
sequenceDiagram
participant C as "Client"
participant E as "Analytics Endpoint"
participant S as "FairnessEngine"
participant DB as "Database"
C->>E : GET /analytics/fairness-report?days=7
E->>DB : Query Drivers and Completed Deliveries (time window)
DB-->>E : Driver and Delivery data
E->>S : Compute driver metrics and fairness score
S->>DB : Retrieve assignments/history
DB-->>S : Results
S-->>E : Driver reports and system fairness
E-->>C : JSON with period, overall_fairness, driver_performance, recommendations
```

**Diagram sources**
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L92-L165)
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L131)

**Section sources**
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L92-L165)
- [fairness_engine.py](file://app/services/fairness_engine.py#L93-L131)

### Audit Trail Endpoint
- Path: `GET /api/v1/analytics/audit-trail`
- Purpose: Retrieve compliance logs for transparency and auditing, with optional filters.
- Authentication: Dispatcher role required.
- Query parameters:
  - action: Filter by audit action type
  - entity_type: Filter by entity type
  - days: Days to look back (default: 7)
  - limit: Maximum number of records (default: 50)
- Response fields:
  - total_records: Count of returned logs
  - filters: Applied filters
  - audit_logs: Array of log entries with id, action, entity_type, entity_id, explanation, created_at, user_id

```mermaid
sequenceDiagram
participant C as "Client"
participant E as "Analytics Endpoint"
participant S as "AuditService"
participant DB as "Database"
C->>E : GET /analytics/audit-trail?action=&entity_type=&days=7&limit=50
E->>DB : Query AuditLog with filters and time window
DB-->>E : AuditLog rows
E-->>C : JSON with total_records, filters, audit_logs
```

**Diagram sources**
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L221-L263)
- [audit_service.py](file://backend/app/services/audit_service.py#L204-L222)
- [audit_log.py](file://app/models/audit_log.py#L1-L52)
- [audit_log.py](file://app/schemas/audit_log.py#L1-L35)

**Section sources**
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L221-L263)
- [audit_service.py](file://backend/app/services/audit_service.py#L204-L222)
- [audit_log.py](file://app/models/audit_log.py#L1-L52)
- [audit_log.py](file://app/schemas/audit_log.py#L1-L35)

### ML Performance Endpoint
- Path: `GET /api/v1/analytics/ml-performance`
- Purpose: Provide performance metrics for the ML model used in effort estimation, including recent predictions and accuracy measures.
- Authentication: Dispatcher role required.
- Response fields:
  - model_info: model availability, version, last training, should_retrain
  - performance_metrics: total_predictions, mean_absolute_error, accuracy_within_20_percent, should_retrain
  - recent_predictions: sample of recent prediction results

**Section sources**
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L167-L219)

### Retrain Model Endpoint
- Path: `POST /api/v1/analytics/retrain-model`
- Purpose: Manually trigger ML model retraining.
- Authentication: Dispatcher role required.
- Response fields:
  - message: Status message
  - result: Training initiation result

**Section sources**
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L265-L278)

## Dependency Analysis
The analytics endpoints depend on services and models for fairness and audit data. The backend analytics router integrates with the main API router under `/api/v1`.

```mermaid
graph TB
A["analytics.py"] --> FE["FairnessEngine"]
A --> AS["AuditService"]
A --> AL["AuditLog Model"]
A --> FM["FairnessMetric Model"]
subgraph "Integration"
AR["Analytics Router"] --> A
MR["Main API Router"] --> AR
end
```

**Diagram sources**
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L1-L321)
- [fairness_engine.py](file://app/services/fairness_engine.py#L1-L578)
- [audit_service.py](file://backend/app/services/audit_service.py#L1-L222)
- [audit_log.py](file://app/models/audit_log.py#L1-L52)
- [fairness_metric.py](file://app/models/fairness_metric.py#L1-L51)
- [api.py](file://backend/app/api/v1/api.py#L1-L16)
- [api.py](file://app/api/v1/api.py#L1-L13)

**Section sources**
- [api.py](file://backend/app/api/v1/api.py#L1-L16)
- [api.py](file://app/api/v1/api.py#L1-L13)

## Performance Considerations
- Time window filtering: Use the days parameter judiciously to avoid heavy queries on large datasets.
- Pagination and limits: Apply limit parameters to control response sizes for audit trails and fairness reports.
- Aggregation efficiency: Prefer indexed columns (timestamps, status) for efficient filtering and sorting.
- Background updates: Periodically update fairness metrics to reduce runtime computation overhead.

## Troubleshooting Guide
Common issues and resolutions:
- Unauthorized access: Ensure dispatcher role credentials for analytics endpoints.
- Empty results: Verify time window parameters and that sufficient data exists for the selected period.
- Slow responses: Reduce days or limit parameters; consider adding database indexes on frequently filtered columns.
- Bias detection: Use audit logs with bias_score and fairness_impact fields for compliance tracking.

**Section sources**
- [audit_log.py](file://app/models/audit_log.py#L41-L43)
- [audit_log.py](file://app/schemas/audit_log.py#L17-L18)

## Conclusion
The analytics and reporting endpoints provide a comprehensive toolkit for monitoring system performance, ensuring fairness across teams, and maintaining compliance through detailed audit trails. By leveraging the documented parameters and response structures, stakeholders can generate actionable insights and maintain transparent, auditable operations.