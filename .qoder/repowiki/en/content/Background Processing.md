# Background Processing

<cite>
**Referenced Files in This Document**
- [celery_app.py](file://backend/app/celery_app.py)
- [tasks.py](file://backend/app/tasks.py)
- [config.py](file://backend/app/core/config.py)
- [database.py](file://backend/app/db/database.py)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py)
- [ml_service.py](file://backend/app/services/ml_service.py)
- [external_apis.py](file://backend/app/services/external_apis.py)
- [.env](file://backend/.env)
- [requirements.txt](file://backend/requirements.txt)
- [docker-compose.yml](file://docker-compose.yml)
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
This document explains the background processing subsystem of OmniFair AI, centered on Celery-based asynchronous task execution. It covers the task queue architecture, worker and scheduler configuration, scheduled job management, task definitions for audit-related operations, data synchronization, and periodic maintenance. It also documents serialization, error handling, retry strategies, and monitoring approaches, along with Redis integration for queuing and result storage. Finally, it provides scaling, deployment, and performance optimization guidance, plus troubleshooting tips for production environments.

## Project Structure
The background processing stack is implemented in the backend service and orchestrated via Docker Compose:
- Celery app and task definitions live under backend/app.
- Configuration is centralized in backend/app/core/config.py and environment variables in backend/.env.
- Redis is used as both broker and result backend; PostgreSQL is used for persistent data.
- Docker Compose defines three services: backend (FastAPI), celery (worker), and celery-beat (scheduler).

```mermaid
graph TB
subgraph "Backend Service"
A["FastAPI App<br/>backend/app/main.py"]
B["Celery App<br/>backend/app/celery_app.py"]
C["Tasks Module<br/>backend/app/tasks.py"]
D["Services<br/>fairness_engine.py, ml_service.py, external_apis.py"]
E["DB Engine & Redis<br/>backend/app/db/database.py"]
F["Config & Env<br/>backend/app/core/config.py, backend/.env"]
end
subgraph "Infrastructure"
R["Redis Broker/Backend"]
P["PostgreSQL"]
end
A --> B
B --> C
C --> D
C --> E
D --> E
B --> R
E --> P
F --> B
F --> E
```

**Diagram sources**
- [celery_app.py](file://backend/app/celery_app.py#L1-L28)
- [tasks.py](file://backend/app/tasks.py#L1-L237)
- [database.py](file://backend/app/db/database.py#L1-L37)
- [config.py](file://backend/app/core/config.py#L1-L63)
- [.env](file://backend/.env#L1-L14)
- [docker-compose.yml](file://docker-compose.yml#L35-L97)

**Section sources**
- [celery_app.py](file://backend/app/celery_app.py#L1-L28)
- [tasks.py](file://backend/app/tasks.py#L1-L237)
- [database.py](file://backend/app/db/database.py#L1-L37)
- [config.py](file://backend/app/core/config.py#L1-L63)
- [.env](file://backend/.env#L1-L14)
- [docker-compose.yml](file://docker-compose.yml#L35-L97)

## Core Components
- Celery app: Creates the Celery instance with Redis as both broker and result backend, sets serialization and time limits, and registers the tasks module.
- Tasks module: Defines synchronous and periodic tasks for traffic/weather updates, ML model retraining, auto-assignment of pending deliveries, and driver workload scoring.
- Services: FairnessEngine performs assignment and pay calculations; MLService handles model training and predictions; ExternalAPIService fetches traffic and weather asynchronously.
- Configuration: Centralized settings for Redis URL, database URL, and ML parameters; environment variables supply runtime secrets.
- Infrastructure: Redis and PostgreSQL managed by Docker Compose; Celery worker and scheduler run as separate containers.

Key implementation references:
- Celery app creation and configuration: [celery_app.py](file://backend/app/celery_app.py#L8-L28)
- Task definitions and periodic schedules: [tasks.py](file://backend/app/tasks.py#L23-L237)
- Service integrations: [fairness_engine.py](file://backend/app/services/fairness_engine.py#L144-L236), [ml_service.py](file://backend/app/services/ml_service.py#L103-L166), [external_apis.py](file://backend/app/services/external_apis.py#L136-L190)
- Config and environment: [config.py](file://backend/app/core/config.py#L32-L33), [.env](file://backend/.env#L5-L6)
- DB and Redis: [database.py](file://backend/app/db/database.py#L13-L25)

**Section sources**
- [celery_app.py](file://backend/app/celery_app.py#L8-L28)
- [tasks.py](file://backend/app/tasks.py#L23-L237)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L144-L236)
- [ml_service.py](file://backend/app/services/ml_service.py#L103-L166)
- [external_apis.py](file://backend/app/services/external_apis.py#L136-L190)
- [config.py](file://backend/app/core/config.py#L32-L33)
- [.env](file://backend/.env#L5-L6)
- [database.py](file://backend/app/db/database.py#L13-L25)

## Architecture Overview
The background processing architecture uses Redis for task queuing and result storage, with Celery workers consuming tasks and updating PostgreSQL-backed models. Periodic tasks are scheduled by Celery Beat and dispatched to workers.

```mermaid
graph TB
subgraph "Task Producers"
API["FastAPI Endpoints<br/>trigger tasks"]
end
subgraph "Task Queue"
Q["Redis<br/>Broker & Result Backend"]
end
subgraph "Workers"
W1["Worker: Traffic/Weather Updates"]
W2["Worker: Auto-Assignment"]
W3["Worker: Workload Scoring"]
W4["Worker: ML Retraining"]
end
subgraph "Periodic Scheduler"
S["Celery Beat<br/>Periodic Tasks"]
end
subgraph "Data Layer"
PG["PostgreSQL"]
M["Models: Delivery, Driver"]
end
API --> Q
S --> Q
Q --> W1
Q --> W2
Q --> W3
Q --> W4
W1 --> PG
W2 --> PG
W3 --> PG
W4 --> PG
PG --> M
```

**Diagram sources**
- [celery_app.py](file://backend/app/celery_app.py#L9-L14)
- [tasks.py](file://backend/app/tasks.py#L223-L237)
- [database.py](file://backend/app/db/database.py#L13-L18)

**Section sources**
- [celery_app.py](file://backend/app/celery_app.py#L9-L14)
- [tasks.py](file://backend/app/tasks.py#L223-L237)
- [database.py](file://backend/app/db/database.py#L13-L18)

## Detailed Component Analysis

### Celery App and Configuration
- Broker and backend: Redis URL from configuration.
- Serialization: JSON for tasks and results.
- Time limits: Hard and soft time limits to prevent runaway tasks.
- Prefetch and lifecycle: Single prefetch and capped tasks per child for stability.
- Includes: Registers the tasks module so tasks are discoverable.

Operational implications:
- JSON serialization ensures cross-language compatibility and predictable payloads.
- Time limits protect system resources; adjust according to task durations.
- worker_prefetch_multiplier=1 reduces worker starvation risk in shared queues.
- worker_max_tasks_per_child helps mitigate memory leaks and stale state.

**Section sources**
- [celery_app.py](file://backend/app/celery_app.py#L9-L28)
- [config.py](file://backend/app/core/config.py#L32-L33)
- [.env](file://backend/.env#L5-L6)

### Task Definitions and Responsibilities
- Traffic and Weather Update: Fetches route info and recalculates difficulty; updates delivery records and logs outcomes.
- ML Model Retraining: Checks thresholds and retrains the model; returns training metrics.
- Auto-Assignment of Pending Deliveries: Identifies stale pending deliveries, selects available drivers fairly, updates assignments and workload.
- Driver Workload Score Update: Computes weekly/monthly workload scores for drivers based on recent completed deliveries.
- Periodic Tasks: Wrapper tasks that trigger the above at fixed intervals via Celery Beat.

Error handling and transaction safety:
- Each task uses SQLAlchemy sessions, rollback on exceptions, and commit on success.
- Logging captures errors and partial results for observability.

Batching and limits:
- Auto-assignment processes a bounded number of deliveries per run to avoid long transactions.

**Section sources**
- [tasks.py](file://backend/app/tasks.py#L23-L70)
- [tasks.py](file://backend/app/tasks.py#L71-L94)
- [tasks.py](file://backend/app/tasks.py#L95-L159)
- [tasks.py](file://backend/app/tasks.py#L160-L205)
- [tasks.py](file://backend/app/tasks.py#L207-L237)

### Periodic Scheduling with Celery Beat
- Beat schedule entries define hourly and 5-minute cadence for periodic tasks.
- Each entry triggers a wrapper task that calls the corresponding synchronous task.

Operational guidance:
- Schedule intervals should align with operational SLAs and resource availability.
- Monitor Beat logs to ensure schedules are firing as expected.

**Section sources**
- [tasks.py](file://backend/app/tasks.py#L223-L237)

### Service Integrations
- FairnessEngine: Calculates difficulty, driver metrics, and performs assignment with fairness-aware scoring.
- MLService: Retrains model when thresholds are met, computes predictions, and generates SHAP explanations.
- ExternalAPIService: Asynchronously queries traffic and weather APIs and returns route info.

These services are invoked by tasks to enrich data and drive decisions.

**Section sources**
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L50-L88)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L144-L236)
- [ml_service.py](file://backend/app/services/ml_service.py#L84-L102)
- [ml_service.py](file://backend/app/services/ml_service.py#L103-L166)
- [external_apis.py](file://backend/app/services/external_apis.py#L136-L190)

### Data Access and Transactions
- SQLAlchemy engine and session factory are shared across tasks.
- Sessions are opened per-task, committed on success, rolled back on error, and closed in a finally block.

Best practices:
- Keep transactions short; batch operations when possible.
- Use read-only transactions for reads to reduce contention.

**Section sources**
- [database.py](file://backend/app/db/database.py#L13-L20)
- [tasks.py](file://backend/app/tasks.py#L27-L69)

### Task Serialization, Error Handling, and Retry Mechanisms
- Serialization: JSON for tasks and results; ensure payload fields are serializable.
- Error handling: Exceptions are caught, logged, and a structured error result is returned; database state is rolled back.
- Retry mechanisms: No explicit Celery retries are configured in the provided code; consider adding retry policies at task invocation or worker level if needed.

Recommendations:
- Add task-level retries with exponential backoff for transient failures.
- Use dead-letter exchanges or custom error handlers for irrecoverable errors.

**Section sources**
- [celery_app.py](file://backend/app/celery_app.py#L18-L20)
- [tasks.py](file://backend/app/tasks.py#L64-L67)
- [tasks.py](file://backend/app/tasks.py#L154-L157)
- [tasks.py](file://backend/app/tasks.py#L200-L203)

### Monitoring and Observability
- Logging: Tasks log successes and errors; use structured logging for correlation.
- Results: Celery stores results in Redis; retrieve results by task ID for status and outcome.
- Health checks: Use Celery inspect and control commands to monitor worker status.

Monitoring approach:
- Track task success rates, latency, and time-to-completion.
- Alert on repeated failures, stalled workers, or missing periodic runs.

**Section sources**
- [celery_app.py](file://backend/app/celery_app.py#L23-L27)
- [tasks.py](file://backend/app/tasks.py#L56-L62)
- [tasks.py](file://backend/app/tasks.py#L87-L88)

### Example Workflows

#### Traffic and Weather Update Workflow
```mermaid
sequenceDiagram
participant Caller as "Task Producer"
participant Celery as "Celery App"
participant Worker as "Worker Process"
participant Ext as "ExternalAPIService"
participant DB as "SQLAlchemy Session"
participant Store as "Redis Result Backend"
Caller->>Celery : "update_traffic_and_weather(delivery_id)"
Celery->>Worker : "Dispatch task"
Worker->>DB : "Load delivery"
Worker->>Ext : "Fetch route info"
Ext-->>Worker : "traffic/weather factors"
Worker->>DB : "Update difficulty and commit"
Worker-->>Store : "Store result"
Worker-->>Caller : "Return result"
```

**Diagram sources**
- [tasks.py](file://backend/app/tasks.py#L23-L70)
- [external_apis.py](file://backend/app/services/external_apis.py#L136-L190)
- [database.py](file://backend/app/db/database.py#L13-L20)

#### Auto-Assignment Workflow
```mermaid
sequenceDiagram
participant Beat as "Celery Beat"
participant Celery as "Celery App"
participant Worker as "Worker Process"
participant FE as "FairnessEngine"
participant DB as "SQLAlchemy Session"
Beat->>Celery : "periodic_auto_assignment()"
Celery->>Worker : "Dispatch auto_assign_pending_deliveries"
Worker->>DB : "Find stale pending deliveries"
Worker->>DB : "List available drivers"
Worker->>FE : "Assign fairly"
FE-->>Worker : "Assignment result"
Worker->>DB : "Update delivery and driver"
Worker-->>Celery : "Return summary"
```

**Diagram sources**
- [tasks.py](file://backend/app/tasks.py#L213-L217)
- [tasks.py](file://backend/app/tasks.py#L95-L159)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L144-L236)
- [database.py](file://backend/app/db/database.py#L13-L20)

#### Periodic ML Retraining Workflow
```mermaid
sequenceDiagram
participant Beat as "Celery Beat"
participant Celery as "Celery App"
participant Worker as "Worker Process"
participant ML as "MLService"
participant DB as "SQLAlchemy Session"
Beat->>Celery : "periodic_ml_model_check()"
Celery->>Worker : "Invoke retrain_ml_model"
Worker->>ML : "should_retrain_model()"
alt Needs Retraining
Worker->>ML : "train_model()"
ML->>DB : "Prepare training data"
ML-->>Worker : "Training metrics"
else Not Needed
Worker-->>Beat : "Skip"
end
```

**Diagram sources**
- [tasks.py](file://backend/app/tasks.py#L208-L211)
- [tasks.py](file://backend/app/tasks.py#L71-L94)
- [ml_service.py](file://backend/app/services/ml_service.py#L84-L102)
- [ml_service.py](file://backend/app/services/ml_service.py#L103-L166)

### Result Retrieval and Monitoring Approaches
- Retrieve task results by task ID from Redis using Celery’s result backend.
- Use Celery’s inspection commands to monitor active tasks, reserved tasks, and registered tasks.
- Integrate with external monitoring systems to track task throughput, latency, and failure rates.

[No sources needed since this section provides general guidance]

## Dependency Analysis
- Celery app depends on configuration for Redis URL and includes the tasks module.
- Tasks depend on services and SQLAlchemy engine/session factory.
- Services depend on configuration and database sessions.
- Docker Compose orchestrates Redis, PostgreSQL, backend, Celery worker, and Celery Beat.

```mermaid
graph LR
CFG["Settings<br/>config.py"] --> APP["Celery App<br/>celery_app.py"]
ENV[".env"] --> CFG
APP --> TSK["Tasks<br/>tasks.py"]
TSK --> SVC1["FairnessEngine<br/>fairness_engine.py"]
TSK --> SVC2["MLService<br/>ml_service.py"]
TSK --> SVC3["ExternalAPIService<br/>external_apis.py"]
TSK --> DB["SQLAlchemy Engine<br/>database.py"]
APP --> REDIS["Redis<br/>broker/backend"]
DB --> PG["PostgreSQL"]
```

**Diagram sources**
- [config.py](file://backend/app/core/config.py#L32-L33)
- [.env](file://backend/.env#L5-L6)
- [celery_app.py](file://backend/app/celery_app.py#L9-L14)
- [tasks.py](file://backend/app/tasks.py#L10-L16)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L44-L48)
- [ml_service.py](file://backend/app/services/ml_service.py#L33-L37)
- [external_apis.py](file://backend/app/services/external_apis.py#L18-L21)
- [database.py](file://backend/app/db/database.py#L13-L20)

**Section sources**
- [config.py](file://backend/app/core/config.py#L32-L33)
- [.env](file://backend/.env#L5-L6)
- [celery_app.py](file://backend/app/celery_app.py#L9-L14)
- [tasks.py](file://backend/app/tasks.py#L10-L16)
- [database.py](file://backend/app/db/database.py#L13-L20)

## Performance Considerations
- Time limits: Tune hard and soft time limits to match longest-running tasks.
- Prefetch and concurrency: worker_prefetch_multiplier=1 prevents starvation; adjust concurrency based on CPU and I/O.
- Task batching: Continue batching operations (as seen in auto-assignment) to keep transactions short.
- External API calls: Use asynchronous clients and consider timeouts and circuit breakers.
- Model training: Limit training data size and compute resources; schedule during off-peak hours.
- Redis sizing: Ensure adequate memory and persistence for queues and results.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and remedies:
- Workers not starting: Verify Redis connectivity and Celery import path; confirm include pattern for tasks.
- Tasks stuck or not picked up: Check prefetch settings and worker concurrency; ensure Redis is healthy.
- Periodic tasks not firing: Confirm Celery Beat is running and schedules are defined correctly.
- Task failures: Inspect task logs, validate database connectivity, and ensure sessions are properly closed.
- Serialization errors: Ensure task arguments are JSON-serializable; avoid complex objects.
- Resource exhaustion: Review time limits, worker_max_tasks_per_child, and container resource limits.

Operational checks:
- Use Celery’s inspect and control commands to diagnose worker state.
- Monitor Redis memory and queue lengths.
- Validate environment variables for API keys and database URLs.

**Section sources**
- [celery_app.py](file://backend/app/celery_app.py#L17-L28)
- [tasks.py](file://backend/app/tasks.py#L64-L69)
- [tasks.py](file://backend/app/tasks.py#L154-L159)
- [docker-compose.yml](file://docker-compose.yml#L65-L97)

## Conclusion
OmniFair AI’s background processing leverages Celery with Redis for reliable task execution and scheduling. Tasks encapsulate core operations—traffic/weather updates, ML model retraining, auto-assignment, and workload scoring—while maintaining robust error handling and transaction safety. The Docker Compose setup provides a clear separation of concerns across backend, worker, and scheduler. With careful tuning of time limits, concurrency, and periodic schedules, and by adopting strong monitoring and alerting, the system can scale reliably in production.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Deployment and Scaling Strategies
- Horizontal scaling: Run multiple Celery workers behind a single Redis instance.
- Isolation: Separate workers by task type if tasks have distinct resource profiles.
- Orchestration: Use Kubernetes or Docker Swarm to manage replicas and health checks.
- Environment isolation: Use separate Redis instances or databases for staging and production.

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L65-L97)
- [requirements.txt](file://backend/requirements.txt#L11-L13)

### Task Scheduling Examples
- Trigger a one-off task: Call the task method with delay() from a FastAPI endpoint or another task.
- Retrieve results: Use AsyncResult to fetch results from Redis by task ID.
- Monitor progress: Use task IDs to poll status and inspect task metadata.

**Section sources**
- [tasks.py](file://backend/app/tasks.py#L23-L70)
- [celery_app.py](file://backend/app/celery_app.py#L23-L27)