# Machine Learning System

<cite>
**Referenced Files in This Document**
- [ml_service.py](file://backend/app/services/ml_service.py)
- [external_apis.py](file://backend/app/services/external_apis.py)
- [config.py](file://backend/app/core/config.py)
- [delivery.py](file://backend/app/models/delivery.py)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py)
- [tasks.py](file://backend/app/tasks.py)
- [audit_service.py](file://backend/app/services/audit_service.py)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py)
- [difficulty_engine.py](file://app/services/difficulty_engine.py)
- [dispatch_engine.py](file://app/services/dispatch_engine.py)
- [DEPLOYMENT_GUIDE.md](file://DEPLOYMENT_GUIDE.md)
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
This document describes the machine learning system for explainable AI in delivery dispatch, centered on an XGBoost + SHAP implementation. The system predicts delivery effort, integrates with external traffic and weather APIs, and provides human-readable explanations of model decisions. It also covers model training, feature engineering, model versioning, retraining automation, deployment strategies, and operational maintenance including bias monitoring and continuous learning.

## Project Structure
The ML system spans backend services, API endpoints, Celery tasks, and persistence models:
- ML inference and training: backend/app/services/ml_service.py
- External API integrations: backend/app/services/external_apis.py
- Configuration: backend/app/core/config.py
- Delivery model with ML fields: backend/app/models/delivery.py
- Analytics and model management endpoints: backend/app/api/v1/endpoints/analytics.py
- Background tasks: backend/app/tasks.py
- Audit logging: backend/app/services/audit_service.py
- Fairness engine: backend/app/services/fairness_engine.py
- Difficulty scoring (non-ML): app/services/difficulty_engine.py
- Dispatch engine (ML augmentation): app/services/dispatch_engine.py

```mermaid
graph TB
subgraph "API Layer"
API["Analytics Endpoints<br/>analytics.py"]
end
subgraph "Services"
ML["MLService<br/>ml_service.py"]
Ext["ExternalAPIService<br/>external_apis.py"]
Fair["FairnessEngine<br/>fairness_engine.py"]
Diff["DifficultyEngine<br/>difficulty_engine.py"]
Aud["AuditService<br/>audit_service.py"]
end
subgraph "Background Tasks"
Celery["Celery Tasks<br/>tasks.py"]
end
subgraph "Persistence"
Model["Delivery Model<br/>delivery.py"]
Config["Settings<br/>config.py"]
end
API --> ML
API --> Aud
ML --> Ext
ML --> Model
ML --> Config
Celery --> ML
Aud --> Model
Fair --> Model
Diff --> Model
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L27-L360)
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L234)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L1-L321)
- [tasks.py](file://backend/app/tasks.py#L73-L237)
- [delivery.py](file://backend/app/models/delivery.py#L25-L88)
- [config.py](file://backend/app/core/config.py#L9-L63)
- [audit_service.py](file://backend/app/services/audit_service.py#L16-L222)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L38-L312)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L1-L360)
- [external_apis.py](file://backend/app/services/external_apis.py#L1-L234)
- [config.py](file://backend/app/core/config.py#L1-L63)
- [delivery.py](file://backend/app/models/delivery.py#L1-L88)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L1-L321)
- [tasks.py](file://backend/app/tasks.py#L73-L237)
- [audit_service.py](file://backend/app/services/audit_service.py#L1-L222)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L1-L312)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L1-L379)

## Core Components
- MLService: Implements XGBoost regression for effort prediction, SHAP-based explanations, training orchestration, and persistence/loading of models.
- ExternalAPIService: Integrates with HERE Maps and OpenWeather to compute traffic and weather factors used as ML features.
- Analytics endpoints: Expose model status, manual retraining, and ML performance metrics.
- Celery tasks: Periodically check and trigger model retraining.
- Delivery model: Stores ML predictions, confidence, and SHAP explanations alongside core delivery attributes.
- AuditService: Logs ML decisions and explanations for compliance and bias monitoring.
- FairnessEngine and DifficultyEngine: Provide complementary objective assessments used in broader dispatch/pay logic.

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L27-L360)
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L234)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L167-L219)
- [tasks.py](file://backend/app/tasks.py#L73-L237)
- [delivery.py](file://backend/app/models/delivery.py#L25-L88)
- [audit_service.py](file://backend/app/services/audit_service.py#L133-L169)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L38-L312)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)

## Architecture Overview
The ML system augments dispatch and fairness logic with explainable predictions:
- Feature engineering from Delivery and Driver models plus external factors from ExternalAPIService.
- XGBoost model trained on historical completed deliveries with actual effort derived from timing data.
- SHAP explainer generates human-readable explanations of feature contributions.
- Predictions are persisted to the Delivery model and exposed via analytics endpoints.
- Background tasks automate periodic retraining based on time and data thresholds.

```mermaid
sequenceDiagram
participant Client as "Admin Dashboard"
participant API as "Analytics Endpoint<br/>analytics.py"
participant ML as "MLService<br/>ml_service.py"
participant Ext as "ExternalAPIService<br/>external_apis.py"
participant DB as "Delivery Model<br/>delivery.py"
Client->>API : GET /analytics/ml-performance
API->>ML : get_model_info()
ML-->>API : model_info
API-->>Client : model_info + performance metrics
Client->>API : POST /analytics/retrain-model
API->>ML : train_model()
ML->>Ext : fetch traffic/weather factors (async)
Ext-->>ML : factors
ML->>ML : prepare_training_data()
ML->>ML : fit XGBoost + StandardScaler
ML->>ML : initialize SHAP explainer
ML->>DB : persist model artifacts
ML-->>API : training result
API-->>Client : retrain result
```

**Diagram sources**
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L167-L219)
- [ml_service.py](file://backend/app/services/ml_service.py#L103-L166)
- [external_apis.py](file://backend/app/services/external_apis.py#L22-L134)
- [delivery.py](file://backend/app/models/delivery.py#L25-L88)

## Detailed Component Analysis

### MLService: XGBoost + SHAP Effort Prediction
- Purpose: Predict delivery effort deviation from average and provide SHAP-based explanations.
- Training data preparation: Extracts completed deliveries with actual effort computed from delivered_at and picked_up_at versus estimated_duration.
- Features: Distance, package characteristics, priority, time-of-day, weekend/rush indicators, driver profile, and external traffic/weather factors.
- Scaling and modeling: Uses StandardScaler and XGBRegressor with squarederror objective.
- Evaluation: Computes MSE and R² on held-out test split.
- SHAP explanations: Calculates SHAP values, ranks top contributors, and generates concise explanations.
- Persistence: Saves model, scaler, feature names, and version; reloads and reconstructs explainer.

```mermaid
classDiagram
class MLService {
+predict_delivery_effort(delivery, driver, traffic_factor, weather_factor)
+should_retrain_model()
+train_model()
+get_model_info()
-_prepare_training_data()
-_prepare_features()
-_generate_shap_explanation()
-_save_model()
-_load_model()
-model
-scaler
-explainer
-feature_names
-model_version
-last_training
}
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L27-L360)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L45-L166)
- [ml_service.py](file://backend/app/services/ml_service.py#L168-L266)
- [ml_service.py](file://backend/app/services/ml_service.py#L267-L308)
- [ml_service.py](file://backend/app/services/ml_service.py#L310-L350)

### External API Integration: Traffic and Weather
- Traffic factor: Ratio of travel time with traffic to base travel time via HERE Maps routing API.
- Weather factor: Aggregates rain/snow/thunderstorm, wind speed, temperature extremes, and visibility penalties from OpenWeather API.
- Concurrent retrieval: Uses async HTTPX to fetch traffic and weather concurrently.
- Route info: Provides distance, base/estimated duration, and human-readable conditions.

```mermaid
sequenceDiagram
participant ML as "MLService"
participant Ext as "ExternalAPIService"
participant HERE as "HERE Maps API"
participant OW as "OpenWeather API"
ML->>Ext : get_traffic_factor(pickup_lat, pickup_lng, delivery_lat, delivery_lng)
Ext->>HERE : GET routes
HERE-->>Ext : travelSummary
Ext-->>ML : traffic_factor
ML->>Ext : get_weather_factor(lat, lng)
Ext->>OW : GET weather
OW-->>Ext : weather/wind/temp/visibility
Ext-->>ML : weather_factor
```

**Diagram sources**
- [external_apis.py](file://backend/app/services/external_apis.py#L22-L134)

**Section sources**
- [external_apis.py](file://backend/app/services/external_apis.py#L22-L134)

### Feature Engineering Pipeline
- Historical features: Derived from Delivery and Driver models, including base_distance, package_weight/value, priority, pickup/delivery floors, and driver stats.
- Temporal features: Hour of day, day of week, weekend indicator, rush hour flag.
- External factors: traffic_factor and weather_factor from ExternalAPIService.
- Target variable: effort_actual = actual_duration / estimated_duration for completed deliveries with timing data.

```mermaid
flowchart TD
Start(["Collect Completed Deliveries"]) --> Extract["Extract timing and attributes"]
Extract --> ComputeEffort["Compute effort_actual = actual_duration / estimated_duration"]
ComputeEffort --> BuildFeatures["Build feature vector:<br/>distance, package, priority,<br/>time-of-day, driver profile,<br/>traffic_factor, weather_factor"]
BuildFeatures --> Persist["Persist features + effort_actual"]
Persist --> End(["Ready for training"])
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L168-L210)
- [ml_service.py](file://backend/app/services/ml_service.py#L211-L266)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L168-L266)

### SHAP-Based Explainability Framework
- SHAP explainer: Initialized with a subset of training data; computes SHAP values for single predictions.
- Contribution analysis: Ranks features by absolute SHAP value; classifies impact as increases or decreases effort.
- Human-readable explanation: Summarizes top three contributors into a concise sentence.

```mermaid
flowchart TD
PredStart(["Prediction Request"]) --> Prep["Prepare scaled feature vector"]
Prep --> SHAP["Compute SHAP values"]
SHAP --> Rank["Rank features by |contribution|"]
Rank --> Top3["Select top 3 features"]
Top3 --> Generate["Generate human-readable explanation"]
Generate --> PredEnd(["Return explanation + metadata"])
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L267-L308)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L267-L308)

### Model Versioning and Retraining Processes
- Versioning: Tracks model_version and last_training timestamp; persists model artifacts with joblib.
- Retraining triggers:
  - Time-based: MODEL_UPDATE_INTERVAL_HOURS threshold.
  - Data-driven: MIN_TRAINING_SAMPLES count of new completed deliveries since last training.
- Manual trigger: POST /analytics/retrain-model endpoint.
- Automation: Celery periodic task checks and triggers retraining hourly.

```mermaid
flowchart TD
Check(["should_retrain_model()"]) --> Time{"Hours since last training > threshold?"}
Time --> |Yes| Retrain["Trigger retrain"]
Time --> |No| Data{"New completed deliveries > MIN_TRAINING_SAMPLES?"}
Data --> |Yes| Retrain
Data --> |No| Noop["Skip retrain"]
Retrain --> Train["train_model(): prepare data, scale, fit, evaluate, save"]
Train --> Done(["Updated model + explainer"])
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L84-L101)
- [ml_service.py](file://backend/app/services/ml_service.py#L103-L166)
- [tasks.py](file://backend/app/tasks.py#L73-L94)
- [config.py](file://backend/app/core/config.py#L47-L50)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L84-L101)
- [ml_service.py](file://backend/app/services/ml_service.py#L103-L166)
- [tasks.py](file://backend/app/tasks.py#L73-L94)
- [config.py](file://backend/app/core/config.py#L47-L50)

### Integration with Dispatch and Pay Systems
- DispatchEngine uses DifficultyEngine and FairnessEngine for assignment costs and pay calculations; MLService predictions can augment these deterministically biased systems.
- FairnessEngine and DifficultyEngine provide objective measures used in broader dispatch/pay logic.
- AuditService logs ML predictions and explanations for transparency and bias monitoring.

```mermaid
graph LR
Dispatch["DispatchEngine<br/>dispatch_engine.py"] --> Diff["DifficultyEngine<br/>difficulty_engine.py"]
Dispatch --> Fair["FairnessEngine<br/>fairness_engine.py"]
Dispatch --> ML["MLService<br/>ml_service.py"]
ML --> Aud["AuditService<br/>audit_service.py"]
Dispatch --> Aud
Fair --> Aud
```

**Diagram sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L38-L312)
- [ml_service.py](file://backend/app/services/ml_service.py#L27-L360)
- [audit_service.py](file://backend/app/services/audit_service.py#L16-L222)

**Section sources**
- [dispatch_engine.py](file://app/services/dispatch_engine.py#L83-L596)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L38-L312)
- [audit_service.py](file://backend/app/services/audit_service.py#L133-L169)

### Data Model for ML Fields
The Delivery model stores ML-related fields for explainability and auditing:
- ml_effort_prediction: Model’s predicted effort factor.
- ml_confidence: Confidence metric for the prediction.
- shap_explanation: JSON containing top features and base/prediction values.

```mermaid
erDiagram
DELIVERY {
integer id PK
float base_distance
float estimated_duration
float traffic_factor
float weather_factor
float ml_effort_prediction
float ml_confidence
json shap_explanation
datetime delivered_at
datetime picked_up_at
}
```

**Diagram sources**
- [delivery.py](file://backend/app/models/delivery.py#L25-L88)

**Section sources**
- [delivery.py](file://backend/app/models/delivery.py#L25-L88)

### API Endpoints for ML Management
- GET /analytics/dashboard: Includes ML model status and should_retrain flag.
- GET /analytics/ml-performance: Returns model_info, performance metrics, and recent predictions.
- POST /analytics/retrain-model: Manually triggers model retraining.

```mermaid
sequenceDiagram
participant Admin as "Admin"
participant API as "Analytics Endpoints"
participant ML as "MLService"
Admin->>API : GET /analytics/dashboard
API->>ML : get_model_info()
ML-->>API : model_info
API-->>Admin : metrics with model status
Admin->>API : GET /analytics/ml-performance
API-->>Admin : performance metrics + recent predictions
Admin->>API : POST /analytics/retrain-model
API->>ML : train_model()
ML-->>API : result
API-->>Admin : retrain result
```

**Diagram sources**
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L20-L90)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L167-L219)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L265-L278)

**Section sources**
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L20-L90)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L167-L219)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L265-L278)

## Dependency Analysis
- Coupling: MLService depends on SQLAlchemy models, ExternalAPIService, and configuration settings. It is decoupled from business logic via explicit feature preparation and prediction interfaces.
- External dependencies: XGBoost, SHAP, scikit-learn, httpx, joblib.
- Persistence: joblib for model serialization; SQLAlchemy for training data extraction and model metadata storage.
- Configuration: Centralized via Settings for model update intervals, training thresholds, and feature limits.

```mermaid
graph TB
ML["MLService"] --> Ext["ExternalAPIService"]
ML --> DB["SQLAlchemy Models"]
ML --> Conf["Settings"]
ML --> SK["scikit-learn"]
Ext --> HTTPX["httpx"]
ML --> Joblib["joblib"]
ML --> SHAP["shap"]
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L14-L25)
- [external_apis.py](file://backend/app/services/external_apis.py#L5-L11)
- [config.py](file://backend/app/core/config.py#L9-L63)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L14-L25)
- [external_apis.py](file://backend/app/services/external_apis.py#L5-L11)
- [config.py](file://backend/app/core/config.py#L9-L63)

## Performance Considerations
- Training data sampling: Limits rows processed for performance during training data preparation.
- Async external API calls: Reduces latency by fetching traffic and weather concurrently.
- Model persistence: Uses joblib for efficient serialization; SHAP explainer reconstructed after load.
- Retraining cadence: Configurable hourly checks prevent unnecessary training runs.
- Feature scaling: StandardScaler applied to mitigate feature magnitude differences.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Model not available: predict_delivery_effort returns default values and explanation when no model is loaded.
- Insufficient training data: train_model logs insufficient samples and returns status with sample count.
- SHAP explanation failures: _generate_shap_explanation catches exceptions and returns error payload.
- External API errors: ExternalAPIService logs warnings and falls back to neutral factors when keys are missing or API calls fail.
- Retraining not triggered: should_retrain_model evaluates both time and data thresholds; verify configuration and completed deliveries count.

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L56-L82)
- [ml_service.py](file://backend/app/services/ml_service.py#L112-L114)
- [ml_service.py](file://backend/app/services/ml_service.py#L306-L308)
- [external_apis.py](file://backend/app/services/external_apis.py#L69-L134)
- [ml_service.py](file://backend/app/services/ml_service.py#L84-L101)

## Conclusion
The XGBoost + SHAP implementation delivers explainable, data-driven effort predictions integrated into the broader dispatch and fairness ecosystem. It supports automated retraining, robust external API integration, and comprehensive audit logging for transparency and bias monitoring. The modular design enables safe augmentation of deterministic dispatch logic while maintaining fairness guarantees.