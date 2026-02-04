# Explainable AI Implementation

<cite>
**Referenced Files in This Document**
- [ml_service.py](file://backend/app/services/ml_service.py)
- [audit_log.py](file://backend/app/models/audit_log.py)
- [audit_service.py](file://backend/app/services/audit_service.py)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py)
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
This document explains the explainable AI implementation centered on SHAP-based explainability. It covers SHAP explainer initialization, SHAP value calculation, and human-readable explanation generation. It documents feature contribution analysis, impact assessment methodology, explanation formatting, top feature ranking, base value interpretation, and prediction breakdown mechanisms. It also includes concrete examples of SHAP value interpretation, feature importance visualization, and decision explanation workflows, along with integration between model predictions and explainability, confidence scoring, error handling, best practices, transparency requirements, and audit trail generation for compliance.

## Project Structure
The explainability pipeline spans three main areas:
- Machine Learning service that trains an XGBoost model, prepares features, computes predictions, and generates SHAP explanations.
- Audit logging service and model that capture decision context, ML predictions, SHAP explanations, and fairness metrics for compliance.
- Analytics endpoints that surface model performance, recent predictions, and audit trails.

```mermaid
graph TB
subgraph "ML Layer"
ML["MLService<br/>XGBoost + SHAP"]
end
subgraph "Decision Layer"
Dispatch["Dispatch Engine"]
Analytics["Analytics Endpoints"]
end
subgraph "Logging Layer"
AuditSvc["AuditService"]
AuditModel["AuditLog Model"]
end
Dispatch --> ML
Analytics --> ML
ML --> AuditSvc
AuditSvc --> AuditModel
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L27-L360)
- [audit_service.py](file://backend/app/services/audit_service.py#L133-L169)
- [audit_log.py](file://backend/app/models/audit_log.py#L21-L59)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L167-L219)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L44)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L27-L360)
- [audit_service.py](file://backend/app/services/audit_service.py#L133-L169)
- [audit_log.py](file://backend/app/models/audit_log.py#L21-L59)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L167-L219)
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L44)

## Core Components
- MLService: Trains an XGBoost regressor, scales features, predicts effort deviation, calculates confidence, and generates SHAP explanations with top features and base/prediction breakdown.
- AuditService: Logs ML predictions and SHAP explanations into the audit trail with decision context and model versions.
- AuditLog model: Stores structured fields for fairness metrics, ML features, ML predictions, and SHAP explanations for compliance.
- Analytics endpoints: Expose model performance, recent predictions, and audit trail retrieval for transparency.

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L45-L360)
- [audit_service.py](file://backend/app/services/audit_service.py#L133-L169)
- [audit_log.py](file://backend/app/models/audit_log.py#L21-L59)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L167-L219)

## Architecture Overview
The explainability architecture integrates model inference, SHAP explanation generation, and audit logging into a cohesive workflow. Predictions are computed, confidence is derived, SHAP explanations are generated, and all relevant data is persisted for compliance and auditing.

```mermaid
sequenceDiagram
participant Client as "Client"
participant Dispatch as "Dispatch Engine"
participant ML as "MLService"
participant Explainer as "SHAP Explainer"
participant Audit as "AuditService"
participant Log as "AuditLog"
Client->>Dispatch : "Assign delivery"
Dispatch->>ML : "predict_delivery_effort()"
ML->>ML : "_prepare_features()"
ML->>ML : "scale features"
ML->>ML : "model.predict()"
ML->>ML : "_generate_shap_explanation()"
ML->>Explainer : "compute SHAP values"
Explainer-->>ML : "shap_values"
ML-->>Dispatch : "prediction, confidence, explanation"
Dispatch->>Audit : "log_ml_prediction(prediction, confidence, shap_values)"
Audit->>Log : "persist decision_data, result_data, shap_values"
Log-->>Audit : "audit record"
Audit-->>Dispatch : "ack"
Dispatch-->>Client : "assignment result"
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L45-L78)
- [ml_service.py](file://backend/app/services/ml_service.py#L267-L308)
- [audit_service.py](file://backend/app/services/audit_service.py#L133-L169)
- [audit_log.py](file://backend/app/models/audit_log.py#L21-L59)

## Detailed Component Analysis

### SHAP Explainer Initialization
- The SHAP explainer is initialized after training the XGBoost model using a subset of scaled training features. This enables local explanation computation for individual predictions.
- The explainer is not persisted with the model; it is reconstructed upon loading the model using dummy data to maintain compatibility.

Key implementation references:
- SHAP explainer initialization during training: [ml_service.py](file://backend/app/services/ml_service.py#L147-L148)
- Reinitialization after loading model: [ml_service.py](file://backend/app/services/ml_service.py#L338-L342)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L147-L148)
- [ml_service.py](file://backend/app/services/ml_service.py#L338-L342)

### SHAP Value Calculation and Explanation Generation
- SHAP values are computed for the scaled feature vector of a single prediction.
- Feature contributions are collected with feature name, raw feature value, SHAP contribution, and directional impact ("increases" or "decreases").
- Contributions are sorted by absolute contribution to produce top features.
- A human-readable explanation is constructed from the top contributors, and the explanation payload includes base value and prediction breakdown.

Key implementation references:
- SHAP value computation and feature contribution collection: [ml_service.py](file://backend/app/services/ml_service.py#L274-L285)
- Top feature selection and explanation formatting: [ml_service.py](file://backend/app/services/ml_service.py#L287-L298)
- Prediction breakdown and base value inclusion: [ml_service.py](file://backend/app/services/ml_service.py#L299-L304)
- Error handling for explanation generation: [ml_service.py](file://backend/app/services/ml_service.py#L306-L308)

```mermaid
flowchart TD
Start(["Start explanation"]) --> CheckExplainer["Check explainer availability"]
CheckExplainer --> |Unavailable| ReturnNoExpl["Return 'explainer not available'"]
CheckExplainer --> |Available| ComputeSHAP["Compute SHAP values"]
ComputeSHAP --> BuildContributions["Build feature contributions<br/>with impact direction"]
BuildContributions --> SortAbs["Sort by absolute contribution"]
SortAbs --> TopFeatures["Select top N features"]
TopFeatures --> FormatText["Format human-readable explanation"]
FormatText --> Breakdown["Compute base value + sum(values)<br/>as prediction"]
Breakdown --> ReturnExpl["Return explanation payload"]
ComputeSHAP --> |Exception| LogError["Log error and return error payload"]
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L267-L308)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L267-L308)

### Feature Contribution Analysis and Impact Assessment
- Each feature contributes either positively or negatively to the prediction, indicated by the sign of the SHAP value.
- Impact is assessed by the absolute magnitude of the SHAP value to rank importance.
- Directional impact ("increases" or "decreases") is determined by the sign of the SHAP value.

Key implementation references:
- Contribution and impact computation: [ml_service.py](file://backend/app/services/ml_service.py#L278-L285)
- Ranking by absolute contribution: [ml_service.py](file://backend/app/services/ml_service.py#L287-L288)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L278-L288)

### Explanation Formatting and Top Feature Ranking
- Human-readable explanation is assembled from the top contributors.
- The explanation payload includes:
  - A concise explanation text
  - Top features (with feature name, value, contribution, and impact)
  - Base value (expected model output under baseline)
  - Prediction (base value plus sum of SHAP values)

Key implementation references:
- Explanation text construction: [ml_service.py](file://backend/app/services/ml_service.py#L291-L298)
- Payload composition: [ml_service.py](file://backend/app/services/ml_service.py#L299-L304)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L291-L304)

### Base Value Interpretation and Prediction Breakdown
- Base value represents the average model output across the background dataset used to construct the explainer.
- Prediction equals base value plus the sum of SHAP values for the given input, ensuring additive feature contributions.

Key implementation references:
- Base value and prediction calculation: [ml_service.py](file://backend/app/services/ml_service.py#L302-L303)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L302-L303)

### Confidence Scoring Mechanism
- Confidence is derived from the prediction magnitude relative to a neutral baseline (1.0), capped within a predefined range.
- This provides a simple interpretability metric alongside the SHAP explanation.

Key implementation references:
- Confidence calculation: [ml_service.py](file://backend/app/services/ml_service.py#L72-L73)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L72-L73)

### Integration Between Model Predictions and Explainability
- The prediction endpoint returns the effort prediction, confidence, and SHAP explanation.
- The explanation is logged via the audit service for compliance and traceability.

Key implementation references:
- Prediction and explanation return: [ml_service.py](file://backend/app/services/ml_service.py#L51-L78)
- Logging of ML prediction and explanation: [audit_service.py](file://backend/app/services/audit_service.py#L133-L169)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L51-L78)
- [audit_service.py](file://backend/app/services/audit_service.py#L133-L169)

### Error Handling in Explanation Generation
- If the explainer is unavailable, a fallback explanation is returned.
- Exceptions during explanation generation are caught, logged, and returned as an error payload.

Key implementation references:
- Explainer availability check: [ml_service.py](file://backend/app/services/ml_service.py#L270-L271)
- Exception handling: [ml_service.py](file://backend/app/services/ml_service.py#L306-L308)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L270-L271)
- [ml_service.py](file://backend/app/services/ml_service.py#L306-L308)

### Example Workflows

#### SHAP Value Interpretation
- Interpretation involves understanding whether a feature increases or decreases the predicted effort relative to the base value.
- Positive SHAP values increase the prediction; negative values decrease it.

References:
- Impact determination: [ml_service.py](file://backend/app/services/ml_service.py#L284)
- Prediction breakdown: [ml_service.py](file://backend/app/services/ml_service.py#L302-L303)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L284-L303)

#### Feature Importance Visualization
- Top features are ranked by absolute SHAP contribution.
- Visualization can be produced client-side using the top features list returned by the explanation payload.

References:
- Top feature selection: [ml_service.py](file://backend/app/services/ml_service.py#L287-L298)
- Explanation payload: [ml_service.py](file://backend/app/services/ml_service.py#L299-L304)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L287-L304)

#### Decision Explanation Workflow
- The dispatch engine requests a prediction and explanation.
- The explanation is logged with decision context and model versions for compliance.

References:
- Prediction call site: [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L44)
- Audit logging: [audit_service.py](file://backend/app/services/audit_service.py#L133-L169)

**Section sources**
- [dispatch.py](file://app/api/v1/endpoints/dispatch.py#L40-L44)
- [audit_service.py](file://backend/app/services/audit_service.py#L133-L169)

### Explainability Best Practices
- Keep explanations concise and grounded in top contributors.
- Always include base value and prediction breakdown for transparency.
- Log explanations and decision context for auditability.
- Reinitialize SHAP explainer after model reload to avoid serialization issues.
- Provide fallback explanations when the explainer is unavailable.

References:
- Fallback explanation: [ml_service.py](file://backend/app/services/ml_service.py#L270-L271)
- Reinitialize explainer: [ml_service.py](file://backend/app/services/ml_service.py#L338-L342)
- Audit fields for explanations: [audit_log.py](file://backend/app/models/audit_log.py#L40-L44)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L270-L271)
- [ml_service.py](file://backend/app/services/ml_service.py#L338-L342)
- [audit_log.py](file://backend/app/models/audit_log.py#L40-L44)

### Model Transparency and Compliance
- Analytics endpoints expose model performance and recent predictions for transparency.
- Audit trail retrieval supports compliance by providing decision context, ML features, predictions, and SHAP explanations.

References:
- ML performance endpoint: [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L167-L219)
- Audit trail endpoint: [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L221-L263)
- Audit log schema: [audit_log.py](file://backend/app/models/audit_log.py#L21-L59)

**Section sources**
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L167-L219)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L221-L263)
- [audit_log.py](file://backend/app/models/audit_log.py#L21-L59)

## Dependency Analysis
The ML service depends on XGBoost and SHAP for modeling and explainability, and on SQLAlchemy for persistence. The audit service persists decision context and explanations. The analytics endpoints consume model information and audit logs.

```mermaid
graph LR
ML["MLService"] --> XGB["XGBoost"]
ML --> SHAP["SHAP"]
ML --> SQL["SQLAlchemy ORM"]
AuditSvc["AuditService"] --> SQL
AuditSvc --> AuditModel["AuditLog"]
Analytics["Analytics Endpoints"] --> ML
Analytics --> AuditSvc
```

**Diagram sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L14-L18)
- [audit_service.py](file://backend/app/services/audit_service.py#L16-L21)
- [audit_log.py](file://backend/app/models/audit_log.py#L21-L59)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L16-L16)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L14-L18)
- [audit_service.py](file://backend/app/services/audit_service.py#L16-L21)
- [audit_log.py](file://backend/app/models/audit_log.py#L21-L59)
- [analytics.py](file://backend/app/api/v1/endpoints/analytics.py#L16-L16)

## Performance Considerations
- Limit the number of background samples used to initialize the SHAP explainer to balance fidelity and speed.
- Cache feature scaling and model predictions where appropriate to reduce repeated computations.
- Use top-K feature reporting to minimize explanation payload size for real-time systems.
- Monitor model staleness and retrain periodically to maintain explanation relevance.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Explainer not available: Ensure the model is trained and the explainer is initialized after training or reinitialized after model load.
- Explanation generation failures: Catch exceptions and log errors; return an error payload to the caller.
- Missing model on startup: The service gracefully falls back to default predictions and logs warnings.

References:
- Explainer availability check: [ml_service.py](file://backend/app/services/ml_service.py#L270-L271)
- Exception handling: [ml_service.py](file://backend/app/services/ml_service.py#L306-L308)
- Default prediction fallback: [ml_service.py](file://backend/app/services/ml_service.py#L57-L59)

**Section sources**
- [ml_service.py](file://backend/app/services/ml_service.py#L270-L271)
- [ml_service.py](file://backend/app/services/ml_service.py#L306-L308)
- [ml_service.py](file://backend/app/services/ml_service.py#L57-L59)

## Conclusion
The SHAP-based explainability framework integrates seamlessly with the ML pipeline, providing transparent, auditable, and interpretable decisions. By computing SHAP values, ranking top contributors, and persisting explanations with decision context, the system meets transparency and compliance requirements while maintaining performance and reliability.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Appendix A: Audit Fields for Explainability
- Decision context: inputs, outputs, and explanation text
- ML context: features, predictions, and SHAP explanations
- Compliance: timestamps, user context, and model versions

References:
- Audit log fields: [audit_log.py](file://backend/app/models/audit_log.py#L21-L59)
- Logging of explanations: [audit_service.py](file://backend/app/services/audit_service.py#L133-L169)

**Section sources**
- [audit_log.py](file://backend/app/models/audit_log.py#L21-L59)
- [audit_service.py](file://backend/app/services/audit_service.py#L133-L169)