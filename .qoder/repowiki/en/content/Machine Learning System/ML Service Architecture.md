# ML Service Architecture

<cite>
**Referenced Files in This Document**
- [ml_service.py](file://backend/app/services/ml_service.py)
- [config.py](file://backend/app/core/config.py)
- [tasks.py](file://backend/app/tasks.py)
- [celery_app.py](file://backend/app/celery_app.py)
- [delivery.py](file://backend/app/models/delivery.py)
- [driver.py](file://backend/app/models/driver.py)
- [delivery.py](file://backend/app/schemas/delivery.py)
- [driver.py](file://backend/app/schemas/driver.py)
- [external_apis.py](file://backend/app/services/external_apis.py)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py)
- [dispatch_engine.py](file://app/services/dispatch_engine.py)
- [difficulty_engine.py](file://app/services/difficulty_engine.py)
- [assignment.py](file://app/models/assignment.py)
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
This document explains the machine learning service architecture with a focus on the XGBoost-based effort prediction model and the end-to-end training pipeline. It covers the MLService class structure, initialization and model lifecycle management, feature engineering pipeline, training workflow, model persistence and versioning, automatic retraining triggers, integration patterns with delivery and driver models, error handling, and fallback mechanisms when models are unavailable.

## Project Structure
The ML service resides in the backend application under services and integrates with models, schemas, tasks, and Celery for background processing. Key elements:
- MLService encapsulates model loading, training, prediction, and persistence.
- Configuration defines ML-related settings such as update intervals and thresholds.
- Tasks coordinate periodic retraining via Celery.
- External APIs supply traffic and weather features used in training and prediction.
- Fairness and dispatch engines consume ML predictions to inform assignment decisions.

```mermaid
graph TB
subgraph "Backend Services"
ML["MLService<br/>XGBoost + SHAP"]
Fair["FairnessEngine"]
Diff["DifficultyEngine"]
Ext["ExternalAPIService"]
Task["Celery Tasks"]
end
subgraph "Models & Schemas"
Dlv["Delivery Model"]
Drv["Driver Model"]
DlvSch["Delivery Schema"]
DrvSch["Driver Schema"]
Asg["Assignment Model"]
end
subgraph "Configuration"
Cfg["Settings"]
end
ML --> Dlv
ML --> Drv
Fair --> Dlv
Fair --> Drv
Diff --> Dlv
Ext --> Dlv
Task --> ML
Cfg --> ML
Cfg --> Task
Cfg --> Fair
Cfg --> Diff
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L27-L360)
- [config.py](file://backend/app/core/config.py#L47-L61)
- [tasks.py](file://backend/app/tasks.py#L71-L94)
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L234)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L38-L312)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [delivery.py](file://backend/app/models/delivery.py#L25-L86)
- [driver.py](file://backend/app/models/driver.py#L11-L50)
- [assignment.py](file://app/models/assignment.py#L25-L63)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L1-L360)
- [config.py](file://backend/app/core/config.py#L1-L63)
- [tasks.py](file://backend/app/tasks.py#L1-L237)
- [celery_app.py](file://backend/app/celery_app.py#L1-L28)

## Core Components
- MLService: Manages XGBoost model lifecycle, training, prediction, SHAP explanations, and persistence.
- Configuration: Defines ML thresholds and intervals for retraining and explainability sampling.
- Tasks: Periodic and manual triggers for model retraining using Celery.
- ExternalAPIService: Supplies traffic and weather factors used as features.
- FairnessEngine and DifficultyEngine: Provide complementary objective difficulty and fairness metrics used alongside ML predictions.
- Models and Schemas: Persist ML predictions and explanations for deliveries and drivers.

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L27-L360)
- [config.py](file://backend/app/core/config.py#L47-L61)
- [tasks.py](file://backend/app/tasks.py#L71-L94)
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L234)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L38-L312)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)
- [delivery.py](file://backend/app/models/delivery.py#L25-L86)
- [driver.py](file://backend/app/models/driver.py#L11-L50)

## Architecture Overview
The ML service follows a deterministic-first approach: fairness rules govern assignments, while ML enhances predictions and provides explainability. The training pipeline prepares features from completed deliveries, trains XGBoost with standardized features, evaluates with MSE and R², initializes SHAP for explanations, and persists the model. Background tasks periodically check for retraining eligibility and trigger training when thresholds are met.

```mermaid
sequenceDiagram
participant Celery as "Celery Beat"
participant Task as "retrain_ml_model Task"
participant ML as "MLService"
participant DB as "Database"
participant FS as "Feature Scaling"
participant XGB as "XGBoost Regressor"
participant SHAP as "SHAP Explainer"
participant Disk as "Disk Persistence"
Celery->>Task : "periodic_ml_model_check()"
Task->>ML : "should_retrain_model()"
ML-->>Task : "True/False"
alt Should Retrain
Task->>ML : "train_model()"
ML->>DB : "_prepare_training_data()"
DB-->>ML : "Training Rows"
ML->>FS : "StandardScaler.fit_transform()"
ML->>XGB : "fit(X_train_scaled, y_train)"
ML->>XGB : "predict(X_test_scaled)"
XGB-->>ML : "y_pred"
ML->>SHAP : "Explainer(model, X_train[ : N])"
ML->>Disk : "_save_model()"
ML-->>Task : "{status, mse, r2, features}"
else No Retrain
Task-->>Celery : "Not needed"
end
```

**Diagram sources**
- [tasks.py](file://backend/app/tasks.py#L208-L221)
- [tasks.py](file://backend/app/tasks.py#L71-L94)
- [ml_service.py](file://backend/app/services/ml_service.py#L103-L166)
- [ml_service.py](file://backend/app/services/ml_service.py#L168-L209)
- [ml_service.py](file://backend/app/services/ml_service.py#L125-L148)
- [ml_service.py](file://backend/app/services/ml_service.py#L310-L326)
- [ml_service.py](file://backend/app/services/ml_service.py#L327-L349)

## Detailed Component Analysis

### MLService Class
Responsibilities:
- Initialization: Loads persisted model if available; otherwise starts with no model.
- Prediction: Prepares features, scales, predicts, computes confidence, and generates SHAP explanations.
- Training: Prepares data, splits, scales, fits XGBoost, evaluates, initializes SHAP, saves model, and records training metadata.
- Retraining Trigger: Checks elapsed time and new samples against thresholds.
- Persistence: Saves model, scaler, feature names, version, and training timestamp; loads and reconstructs SHAP explainer.

Key methods and behaviors:
- Initialization and persistence: [_load_model](file://backend/app/services/ml_service.py#L327-L349), [_save_model](file://backend/app/services/ml_service.py#L310-L326)
- Prediction pipeline: [predict_delivery_effort](file://backend/app/services/ml_service.py#L45-L83), [_prepare_features](file://backend/app/services/ml_service.py#L211-L265), [_generate_shap_explanation](file://backend/app/services/ml_service.py#L267-L308)
- Training pipeline: [train_model](file://backend/app/services/ml_service.py#L103-L166), [_prepare_training_data](file://backend/app/services/ml_service.py#L168-L209)
- Retraining decision: [should_retrain_model](file://backend/app/services/ml_service.py#L84-L101)

```mermaid
classDiagram
class MLService {
+db : Session
+model : XGBRegressor
+scaler : StandardScaler
+feature_names : List[str]
+explainer : Explainer
+model_version : str
+last_training : datetime
+__init__(db)
+predict_delivery_effort(delivery, driver, traffic_factor, weather_factor) Tuple
+should_retrain_model() bool
+train_model() Dict
-_prepare_training_data() DataFrame
-_prepare_features(delivery, driver, traffic_factor, weather_factor) Dict
-_generate_shap_explanation(features) Dict
-_save_model() void
-_load_model() void
+get_model_info() Dict
}
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L27-L360)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L27-L360)

### Feature Engineering Pipeline
Features prepared for each delivery-driver pair:
- Time-based: hour of day, day of week, weekend indicator, rush hour indicator.
- Delivery: distance, package weight, package value (capped), priority one-hot encoded.
- Traffic and weather: traffic_factor, weather_factor.
- Driver: total deliveries, average rating, current workload score, vehicle type one-hot, vehicle capacity.

Default driver features are used when driver is absent.

```mermaid
flowchart TD
Start(["Start Feature Preparation"]) --> Time["Compute time-based features"]
Time --> Delivery["Collect delivery features<br/>distance, weight, value, priority"]
Delivery --> Traffic["Add traffic_factor"]
Traffic --> Weather["Add weather_factor"]
Weather --> Driver["Collect driver features<br/>deliveries, rating, workload, vehicle, capacity"]
Driver --> Defaults{"Driver exists?"}
Defaults --> |Yes| Merge["Merge driver features"]
Defaults --> |No| UseDefaults["Use default driver features"]
UseDefaults --> Merge
Merge --> Output["Return feature dictionary"]
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L211-L265)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L211-L265)

### Training Workflow
End-to-end training steps:
- Data preparation: Select completed deliveries with timing and effort calculation, extract features, and build a DataFrame.
- Validation: Ensure sufficient samples before training.
- Split: Random train/test split.
- Scaling: Fit StandardScaler on training features and transform both sets.
- Model: Initialize XGBoost regressor with fixed hyperparameters and fit.
- Evaluation: Compute MSE and R² on test set.
- Explainability: Initialize SHAP explainer on a subset of training features.
- Persistence: Save model, scaler, feature names, version, and training timestamp.

```mermaid
flowchart TD
TStart(["Training Entry"]) --> Prep["Prepare Training Data"]
Prep --> Samples{"Enough samples?"}
Samples --> |No| Insufficient["Return insufficient_data"]
Samples --> |Yes| Split["Split Train/Test"]
Split --> Scale["Fit/Transform Features"]
Scale --> Fit["Fit XGBoost"]
Fit --> Eval["Evaluate (MSE, R²)"]
Eval --> SHAPInit["Initialize SHAP Explainer"]
SHAPInit --> Save["Persist Model"]
Save --> TEnd(["Training Complete"])
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L103-L166)
- [ml_service.py](file://backend/app/services/ml_service.py#L168-L209)
- [ml_service.py](file://backend/app/services/ml_service.py#L125-L148)
- [ml_service.py](file://backend/app/services/ml_service.py#L310-L326)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L103-L166)
- [ml_service.py](file://backend/app/services/ml_service.py#L168-L209)

### Model Persistence and Versioning
- Persistence: The model, scaler, feature names, version, and training timestamp are serialized to disk.
- Loading: On startup, the service attempts to load the persisted model and reconstructs the SHAP explainer with dummy data.
- Versioning: A model version string is tracked and returned with model info.

Fallback behavior:
- If no persisted model exists, training is triggered automatically when needed.
- If loading fails, errors are logged and the service continues with default predictions.

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L310-L349)

### Automatic Retraining Triggers
Triggers evaluated by should_retrain_model:
- Time threshold: Hours since last training exceed configured interval.
- Data threshold: New completed deliveries since last training exceed minimum samples.

Periodic checks are orchestrated by Celery beat tasks.

```mermaid
flowchart TD
CheckStart(["should_retrain_model"]) --> HasModel{"Model exists<br/>and last_training set?"}
HasModel --> |No| Retrain["Retrain Needed"]
HasModel --> |Yes| TimeCheck["Hours since last training > threshold?"]
TimeCheck --> |Yes| Retrain
TimeCheck --> |No| Samples["Count new completed deliveries > threshold?"]
Samples --> |Yes| Retrain
Samples --> |No| NoRetrain["No Retrain"]
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L84-L101)
- [config.py](file://backend/app/core/config.py#L47-L50)
- [tasks.py](file://backend/app/tasks.py#L208-L221)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L84-L101)
- [config.py](file://backend/app/core/config.py#L47-L50)
- [tasks.py](file://backend/app/tasks.py#L208-L221)

### Integration Patterns with Delivery and Driver Models
- Delivery model stores ML effort prediction, confidence, and SHAP explanation for explainability.
- Driver model includes performance and fairness adjustment fields for broader ML insights.
- External APIs feed traffic and weather factors used in both training and prediction.
- Fairness and Difficulty engines complement ML predictions in assignment decisions.

```mermaid
erDiagram
DELIVERY {
int id PK
float base_distance
float estimated_difficulty
float traffic_factor
float weather_factor
float ml_effort_prediction
float ml_confidence
json shap_explanation
}
DRIVER {
int id PK
string vehicle_type
float average_rating
float current_workload_score
float vehicle_capacity
}
ASSIGNMENT {
int id PK
int driver_id FK
int delivery_id FK
float difficulty_score
float fairness_score
float final_pay
}
DELIVERY ||--o{ ASSIGNMENT : "has"
DRIVER ||--o{ ASSIGNMENT : "has"
```

**Diagram sources**
- [delivery.py](file://backend/app/models/delivery.py#L25-L86)
- [driver.py](file://backend/app/models/driver.py#L11-L50)
- [assignment.py](file://app/models/assignment.py#L25-L63)

**Section sources**
- [delivery.py](file://backend/app/models/delivery.py#L25-L86)
- [driver.py](file://backend/app/models/driver.py#L11-L50)
- [assignment.py](file://app/models/assignment.py#L25-L63)
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L234)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L38-L312)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L379)

### Error Handling and Fallback Mechanisms
- Prediction fallback: If no model is available, returns default effort prediction and logs a warning.
- Prediction error handling: Exceptions during prediction are caught, logged, and return conservative defaults.
- Training error handling: Exceptions during training are caught, logged, and reported with status/error.
- Model loading failure: Missing or invalid persisted model is handled gracefully; training proceeds as needed.

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L57-L82)
- [ml_service.py](file://backend/app/services/ml_service.py#L164-L166)
- [ml_service.py](file://backend/app/services/ml_service.py#L346-L349)

## Dependency Analysis
- MLService depends on:
  - SQLAlchemy Session for data access.
  - XGBoost for regression and SHAP for explanations.
  - Scikit-learn StandardScaler for feature scaling.
  - Pandas and NumPy for data manipulation.
- Configuration drives thresholds and intervals.
- Tasks coordinate periodic retraining via Celery.
- External APIs supply traffic and weather features.
- Fairness and Difficulty engines provide complementary metrics.

```mermaid
graph LR
ML["MLService"] --> CFG["Settings"]
ML --> XGB["XGBoost"]
ML --> SK["Scikit-learn"]
ML --> SH["SHAP"]
ML --> DB["SQLAlchemy Session"]
ML --> EXT["ExternalAPIService"]
ML --> TASK["Celery Tasks"]
FAIR["FairnessEngine"] --> CFG
DIFF["DifficultyEngine"] --> CFG
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L10-L25)
- [config.py](file://backend/app/core/config.py#L47-L61)
- [tasks.py](file://backend/app/tasks.py#L71-L94)
- [external_apis.py](file://backend/app/services/external_apis.py#L15-L234)
- [fairness_engine.py](file://backend/app/services/fairness_engine.py#L38-L50)
- [difficulty_engine.py](file://app/services/difficulty_engine.py#L75-L96)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L10-L25)
- [config.py](file://backend/app/core/config.py#L47-L61)
- [tasks.py](file://backend/app/tasks.py#L71-L94)

## Performance Considerations
- Data limits: Training data is capped to balance performance and freshness.
- Scaling: StandardScaler ensures stable gradient-based optimization and comparable feature magnitudes.
- Explainability sampling: SHAP explainer is initialized on a subset of training features to reduce overhead.
- Background processing: Retraining runs asynchronously via Celery to avoid blocking request threads.
- Configuration tuning: Thresholds for retraining (sample count and time) can be adjusted to balance responsiveness and stability.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Model not loaded: Verify persisted model file exists and is readable; check logs for load failures.
- Insufficient training data: Ensure sufficient completed deliveries with timing and effort calculation; adjust MIN_TRAINING_SAMPLES if needed.
- Prediction failures: Confirm model is trained and features match training schema; inspect SHAP explainer initialization.
- Retraining not triggering: Check MODEL_UPDATE_INTERVAL_HOURS and MIN_TRAINING_SAMPLES; confirm Celery beat is running and periodic task scheduled.

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L346-L349)
- [ml_service.py](file://backend/app/services/ml_service.py#L112-L114)
- [tasks.py](file://backend/app/tasks.py#L208-L221)
- [celery_app.py](file://backend/app/celery_app.py#L17-L28)

## Conclusion
The ML service architecture integrates XGBoost-based effort prediction with SHAP explainability, robust persistence and versioning, and automated retraining. It complements fairness and difficulty engines to produce transparent, fairness-aware dispatch decisions. Configuration-driven thresholds and Celery-based scheduling ensure the model remains fresh and responsive to changing conditions.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Configuration Parameters for ML
- MODEL_UPDATE_INTERVAL_HOURS: Hours since last training to trigger retraining.
- MIN_TRAINING_SAMPLES: Minimum number of new completed deliveries to justify retraining.
- SHAP_EXPLANATION_SAMPLES: Number of training samples used to initialize SHAP explainer.

**Section sources**
- [config.py](file://backend/app/core/config.py#L47-L50)

### Example Training Data Preparation
- Completed deliveries with timing and effort calculation.
- Feature extraction includes distance, package characteristics, priority, traffic/weather factors, and driver attributes.
- Target variable is the ratio of actual to estimated duration.

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L168-L209)

### Model Configuration Parameters
- XGBoost regressor parameters include number of estimators, max depth, learning rate, and objective.
- These parameters are set at training time and persist with the model.

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L131-L137)

### Performance Monitoring
- Training metrics: MSE and R² are computed and logged upon successful training.
- Model info endpoint exposes availability, version, last training timestamp, feature count, and retraining readiness.

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L143-L145)
- [ml_service.py](file://backend/app/services/ml_service.py#L351-L360)