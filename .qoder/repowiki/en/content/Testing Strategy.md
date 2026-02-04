# Testing Strategy

<cite>
**Referenced Files in This Document**
- [docker-compose.yml](file://docker-compose.yml)
- [requirements.txt](file://requirements.txt)
- [backend/requirements.txt](file://backend/requirements.txt)
- [tests/test_difficulty_engine.py](file://tests/test_difficulty_engine.py)
- [test-system.py](file://test-system.py)
- [backend/test_system.py](file://backend/test_system.py)
- [scripts/seed_data.py](file://scripts/seed_data.py)
- [backend/app/services/fairness_engine.py](file://backend/app/services/fairness_engine.py)
- [frontend/package.json](file://frontend/package.json)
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
This document defines a comprehensive testing strategy for OmniFair AI, covering unit, integration, and system testing across the backend, frontend, and ML components. It outlines methodologies for the difficulty engine, dispatch/pay fairness engine, and machine learning services, and provides practical guidance for test case design, mock data generation, assertion strategies, and continuous integration. It also covers performance, load, and regression testing approaches, along with coverage, debugging, and quality metrics.

## Project Structure
OmniFair AI comprises:
- Backend (FastAPI) with services for fairness, ML, and external APIs
- Frontend (Next.js) with TypeScript and React
- Shared and backend-specific requirements
- Docker Compose orchestration for local development and testing
- Seed data generator for realistic datasets
- Dedicated test suites for unit and system verification

```mermaid
graph TB
subgraph "Backend"
BE["FastAPI Backend"]
FE["Frontend (Next.js)"]
DB["PostgreSQL"]
RC["Redis"]
CEL["Celery Worker/Beat"]
end
subgraph "Testing Infrastructure"
DC["Docker Compose"]
SD["Seed Data Script"]
UT["Unit Tests (pytest)"]
IT["Integration Tests (pytest)"]
ST["System Tests (pytest)"]
end
DC --> BE
DC --> FE
DC --> DB
DC --> RC
DC --> CEL
SD --> DB
UT --> BE
IT --> BE
IT --> DB
IT --> RC
ST --> BE
ST --> FE
```

**Diagram sources**
- [docker-compose.yml](file://docker-compose.yml#L1-L116)
- [scripts/seed_data.py](file://scripts/seed_data.py#L1-L180)
- [backend/requirements.txt](file://backend/requirements.txt#L1-L43)
- [requirements.txt](file://requirements.txt#L1-L15)

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L1-L116)
- [requirements.txt](file://requirements.txt#L1-L15)
- [backend/requirements.txt](file://backend/requirements.txt#L1-L43)
- [scripts/seed_data.py](file://scripts/seed_data.py#L1-L180)

## Core Components
- Difficulty scoring engine: Unit-tested for deterministic difficulty levels and factor breakdowns
- Fairness-aware dispatch and pay engine: Tested for assignment logic, fairness metrics, and pay calculations
- ML service and external APIs: Verified via system tests and integration checks
- Frontend: React/Next.js components and pages validated through end-to-end scenarios

Key testing artifacts:
- Unit tests for difficulty engine
- System tests for backend structure, ML components, fairness features, and API structure
- Backend-specific system tests validating database connectivity, fairness engine, ML service, external APIs, and sample data
- Seed data generator for realistic datasets

**Section sources**
- [tests/test_difficulty_engine.py](file://tests/test_difficulty_engine.py#L1-L293)
- [test-system.py](file://test-system.py#L1-L307)
- [backend/test_system.py](file://backend/test_system.py#L1-L159)
- [backend/app/services/fairness_engine.py](file://backend/app/services/fairness_engine.py#L1-L312)
- [scripts/seed_data.py](file://scripts/seed_data.py#L1-L180)

## Architecture Overview
The testing strategy spans three layers:
- Unit tests: Validate isolated logic (e.g., difficulty scoring, fairness metrics)
- Integration tests: Validate service interactions (database, Redis, external APIs)
- System tests: Validate end-to-end workflows across backend and frontend

```mermaid
sequenceDiagram
participant UT as "Unit Tests (pytest)"
participant BE as "Backend Services"
participant DB as "PostgreSQL"
participant RC as "Redis"
participant FE as "Frontend (Next.js)"
participant SYS as "System Tests"
UT->>BE : "Run difficulty engine tests"
BE->>DB : "Read/write test data"
BE->>RC : "Cache operations"
SYS->>BE : "Fairness engine + ML service"
SYS->>FE : "Frontend availability"
SYS->>BE : "API structure and endpoints"
```

**Diagram sources**
- [tests/test_difficulty_engine.py](file://tests/test_difficulty_engine.py#L1-L293)
- [backend/test_system.py](file://backend/test_system.py#L1-L159)
- [test-system.py](file://test-system.py#L1-L307)
- [docker-compose.yml](file://docker-compose.yml#L1-L116)

## Detailed Component Analysis

### Difficulty Engine Testing
- Objective: Verify difficulty scoring logic and level classification
- Methodology:
  - Parameterized scenarios for easy/moderate/hard/extreme deliveries
  - Factor impact tests (weight, floors, traffic, weather, rush hour)
  - Score bounds and factor breakdown completeness
  - Explanation generation validation
- Assertions:
  - Difficulty level matches expected tier
  - Score within [0.0, 1.0]
  - Factor breakdown includes expected components
  - Explanation contains relevant keywords

```mermaid
flowchart TD
Start(["Unit Test Entry"]) --> BuildFactors["Build DifficultyFactors"]
BuildFactors --> Calc["engine.calculate_difficulty()"]
Calc --> CheckLevel{"Level Matches?"}
CheckLevel --> |Yes| CheckScore["Score in [0.0, 1.0]"]
CheckLevel --> |No| Fail["Fail Test"]
CheckScore --> ScoreRange{"Within Range?"}
ScoreRange --> |Yes| Breakdown["Validate Factor Breakdown"]
ScoreRange --> |No| Fail
Breakdown --> Explain["Validate Explanation"]
Explain --> Pass["Pass Test"]
```

**Diagram sources**
- [tests/test_difficulty_engine.py](file://tests/test_difficulty_engine.py#L22-L106)

**Section sources**
- [tests/test_difficulty_engine.py](file://tests/test_difficulty_engine.py#L1-L293)

### Dispatch and Pay Fairness Engine Testing
- Objective: Validate fairness-aware assignment and pay calculation
- Methodology:
  - Difficulty calculation with traffic/weather factors
  - Driver fairness metrics computation
  - Assignment scoring combining efficiency and fairness
  - Pay calculation with difficulty and fairness adjustments
- Assertions:
  - Difficulty within expected bounds
  - Metrics and explanations are meaningful
  - Assignment prioritizes best driver with alternatives
  - Pay respects minimum and caps

```mermaid
sequenceDiagram
participant Test as "Test Case"
participant FE as "FairnessEngine"
participant DB as "Database"
participant Ext as "External Factors"
Test->>FE : "calculate_delivery_difficulty()"
FE->>Ext : "traffic_factor, weather_factor"
FE-->>Test : "difficulty float"
Test->>FE : "get_driver_fairness_metrics(driver)"
FE->>DB : "query recent deliveries"
FE-->>Test : "FairnessMetrics"
Test->>FE : "assign_delivery_fairly()"
FE->>DB : "query available drivers"
FE-->>Test : "AssignmentResult with pay and alternatives"
```

**Diagram sources**
- [backend/app/services/fairness_engine.py](file://backend/app/services/fairness_engine.py#L50-L312)

**Section sources**
- [backend/app/services/fairness_engine.py](file://backend/app/services/fairness_engine.py#L1-L312)

### Machine Learning and External API Testing
- Objective: Validate ML service structure and external API integration
- Methodology:
  - ML components presence check and package requirements
  - External API route info retrieval (distance, traffic, weather factors)
  - Fairness engine method presence
- Assertions:
  - ML service returns model info
  - Route info contains expected keys
  - Required fairness methods exist

**Section sources**
- [test-system.py](file://test-system.py#L182-L213)
- [backend/test_system.py](file://backend/test_system.py#L60-L98)

### Frontend Testing Guidance
- Tools: Jest and React Testing Library are commonly used in Next.js projects
- Coverage:
  - Unit tests for React components and hooks
  - Integration tests for page flows and API interactions
  - E2E tests for critical user journeys
- Setup:
  - Configure Jest with TypeScript support
  - Use React Testing Library for component testing
  - Mock API endpoints for predictable assertions

Note: The frontend package.json lists Next.js and related dependencies but does not include explicit test frameworks. Add Jest and React Testing Library to the devDependencies for comprehensive frontend testing.

**Section sources**
- [frontend/package.json](file://frontend/package.json#L1-L50)

## Dependency Analysis
Testing dependencies and runtime dependencies are separated to isolate test environments:
- Backend requirements include pytest and pytest-asyncio for async-friendly tests
- Root requirements include pytest for general backend tests
- Docker Compose provisions Postgres, Redis, backend, Celery, and frontend services

```mermaid
graph LR
R["Root requirements.txt"] --> Pytest["pytest"]
BR["Backend requirements.txt"] --> PytestAsync["pytest-asyncio"]
BR --> ML["scikit-learn/xgboost/shap"]
DC["docker-compose.yml"] --> BE["Backend Service"]
DC --> FE["Frontend Service"]
DC --> DB["PostgreSQL"]
DC --> RC["Redis"]
```

**Diagram sources**
- [requirements.txt](file://requirements.txt#L1-L15)
- [backend/requirements.txt](file://backend/requirements.txt#L1-L43)
- [docker-compose.yml](file://docker-compose.yml#L1-L116)

**Section sources**
- [requirements.txt](file://requirements.txt#L1-L15)
- [backend/requirements.txt](file://backend/requirements.txt#L1-L43)
- [docker-compose.yml](file://docker-compose.yml#L1-L116)

## Performance Considerations
- Unit tests: Keep fixtures minimal; avoid heavy computations
- Integration tests: Use in-memory databases or lightweight containers for speed
- System tests: Parallelize independent suites; reuse seeded data where possible
- Load testing: Use Locust or k6 against backend endpoints after container startup
- Regression testing: Run unit and integration suites on every commit; schedule nightly system tests

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Database connectivity failures:
  - Ensure Postgres service healthcheck passes and migrations run before tests
  - Confirm DATABASE_URL environment variable alignment with docker-compose
- Missing ML packages:
  - Verify ML packages in backend requirements
  - Rebuild backend image after adding new packages
- External API errors:
  - Use demo keys for route/weather APIs in local tests
  - Mock external calls in unit tests to avoid flakiness
- Frontend test failures:
  - Add Jest and React Testing Library to frontend devDependencies
  - Mock API endpoints and environment variables

**Section sources**
- [docker-compose.yml](file://docker-compose.yml#L40-L62)
- [backend/requirements.txt](file://backend/requirements.txt#L24-L29)
- [test-system.py](file://test-system.py#L188-L206)

## Conclusion
OmniFair AI’s testing strategy leverages a layered approach: robust unit tests for core logic, integration tests for service interactions, and comprehensive system tests for end-to-end workflows. By combining deterministic fixtures, realistic seed data, and Docker-based orchestration, teams can maintain high confidence in correctness, fairness, and performance across components.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Test Case Design Examples
- Difficulty engine:
  - Scenario: Easy delivery → expect L1 difficulty and low score
  - Scenario: Heavy package → difficulty score increases proportionally
  - Scenario: Stairs vs. elevator → stairs increase accessibility cost
- Fairness engine:
  - Scenario: Driver with low pay per hour → fairness adjustment increases assignment likelihood
  - Scenario: Closest driver with balanced workload → preferred assignment
- ML and external APIs:
  - Scenario: ML service returns model info
  - Scenario: External API returns distance and traffic/weather factors

**Section sources**
- [tests/test_difficulty_engine.py](file://tests/test_difficulty_engine.py#L22-L106)
- [backend/app/services/fairness_engine.py](file://backend/app/services/fairness_engine.py#L144-L236)
- [backend/test_system.py](file://backend/test_system.py#L60-L98)

### Mock Data Generation
- Seed data script creates:
  - Admin and dispatcher users
  - Drivers with varied vehicles and ratings
  - Deliveries with realistic coordinates, weights, and priorities
- Use seed data for integration and system tests to simulate real-world scenarios

**Section sources**
- [scripts/seed_data.py](file://scripts/seed_data.py#L20-L151)

### Continuous Integration and Automated Pipelines
- Suggested pipeline stages:
  - Install dependencies (root and backend)
  - Run unit tests (pytest)
  - Run backend system tests (pytest)
  - Build and start services with Docker Compose
  - Run frontend tests (Jest)
  - Run system tests (pytest) against running stack
- Artifacts:
  - Test reports and coverage (pytest-html or coverage)
  - Container logs for debugging

**Section sources**
- [requirements.txt](file://requirements.txt#L1-L15)
- [backend/requirements.txt](file://backend/requirements.txt#L39-L43)
- [docker-compose.yml](file://docker-compose.yml#L1-L116)

### Quality Metrics and Coverage
- Target coverage:
  - Unit tests: ≥80%
  - Integration tests: Focus on critical paths
  - System tests: ≥95% pass rate on scheduled runs
- Metrics:
  - Test execution time per suite
  - Flaky test detection and remediation
  - Regression detection via diff-based test runs

[No sources needed since this section provides general guidance]