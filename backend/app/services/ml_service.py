"""
Machine Learning service for effort prediction and explainability
Uses XGBoost + SHAP for transparent, explainable predictions
"""

import logging
import pickle
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
import joblib

import xgboost as xgb
import shap
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
from app.core.config import settings
from app.db.supabase_client import SupabaseClient

logger = logging.getLogger(__name__)

class MLService:
    """
    ML service for predicting delivery effort and providing explanations
    Secondary to deterministic rules - enhances but never overrides fairness
    """
    
    def __init__(self, db: SupabaseClient):
        self.db = db
        self.model = None
        self.scaler = None
        self.feature_names = []
        self.explainer = None
        self.model_version = "1.0.0"
        self.last_training = None
        
        # Try to load existing model
        self._load_model()
    
    def predict_delivery_effort(
        self, 
        delivery: Dict,
        driver: Optional[Dict],
        traffic_factor: float = 1.0,
        weather_factor: float = 1.0
    ) -> Tuple[float, float, Dict]:
        """
        Predict delivery effort deviation from average
        Returns: (effort_prediction, confidence, shap_explanation)
        """
        
        if not self.model:
            logger.warning("ML model not available, using default prediction")
            return 1.0, 0.5, {"explanation": "Model not trained yet"}
        
        try:
            # Prepare features
            features = self._prepare_features(delivery, driver, traffic_factor, weather_factor)
            features_df = pd.DataFrame([features], columns=self.feature_names)
            
            # Scale features
            features_scaled = self.scaler.transform(features_df)
            
            # Make prediction
            prediction = self.model.predict(features_scaled)[0]
            
            # Calculate confidence (simplified - could be improved with prediction intervals)
            confidence = min(0.9, max(0.1, 1.0 - abs(prediction - 1.0)))
            
            # Generate SHAP explanation
            shap_explanation = self._generate_shap_explanation(features_scaled[0])
            
            return float(prediction), float(confidence), shap_explanation
            
        except Exception as e:
            logger.error(f"ML prediction failed: {e}")
            return 1.0, 0.1, {"error": str(e)}
    
    def should_retrain_model(self) -> bool:
        """Check if model should be retrained"""
        
        if not self.model or not self.last_training:
            return True
        
        # Check if enough time has passed
        hours_since_training = (datetime.utcnow() - self.last_training).total_seconds() / 3600
        if hours_since_training > settings.MODEL_UPDATE_INTERVAL_HOURS:
            return True
        
        # Check if we have enough new data
        from datetime import datetime
        last_training_str = self.last_training.isoformat() if self.last_training else None
        if last_training_str:
            new_deliveries = self.db.client.table("delivery").select("id", count="exact").eq("status", "completed").gt("delivered_at", last_training_str).execute()
            new_count = new_deliveries.count if hasattr(new_deliveries, 'count') else len(new_deliveries.data or [])
        else:
            new_count = 0
        
        return new_count > settings.MIN_TRAINING_SAMPLES
    
    def train_model(self) -> Dict:
        """Train/retrain the XGBoost model"""
        
        logger.info("Starting ML model training...")
        
        try:
            # Prepare training data
            training_data = self._prepare_training_data()
            
            if len(training_data) < settings.MIN_TRAINING_SAMPLES:
                logger.warning(f"Insufficient training data: {len(training_data)} samples")
                return {"status": "insufficient_data", "samples": len(training_data)}
            
            # Split features and target
            X = training_data.drop(['effort_actual'], axis=1)
            y = training_data['effort_actual']
            
            # Train/test split
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            # Scale features
            self.scaler = StandardScaler()
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train XGBoost model
            self.model = xgb.XGBRegressor(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                random_state=42,
                objective='reg:squarederror'
            )
            
            self.model.fit(X_train_scaled, y_train)
            self.feature_names = list(X.columns)
            
            # Evaluate model
            y_pred = self.model.predict(X_test_scaled)
            mse = mean_squared_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)
            
            # Initialize SHAP explainer (use TreeExplainer for XGBoost for better performance)
            try:
                self.explainer = shap.TreeExplainer(self.model)
            except:
                # Fallback to regular explainer
                self.explainer = shap.Explainer(self.model, X_train_scaled[:100])
            
            # Save model
            self._save_model()
            self.last_training = datetime.utcnow()
            
            logger.info(f"Model training completed. MSE: {mse:.4f}, R²: {r2:.4f}")
            
            return {
                "status": "success",
                "samples": len(training_data),
                "mse": mse,
                "r2": r2,
                "features": len(self.feature_names)
            }
            
        except Exception as e:
            logger.error(f"Model training failed: {e}")
            return {"status": "error", "message": str(e)}
    
    def _prepare_training_data(self) -> pd.DataFrame:
        """Prepare training data from completed deliveries"""
        
        # Get completed deliveries with actual effort data from Supabase
        training_data = self.db.get_training_data(limit=5000)
        
        training_rows = []
        
        for item in training_data:
            try:
                # Extract delivery and driver data
                delivery = item.get('delivery') if isinstance(item.get('delivery'), dict) else item
                driver = item.get('driver') if isinstance(item.get('driver'), dict) else {}
                
                if not delivery:
                    continue
                
                # Calculate actual effort (actual time vs estimated time)
                delivered_at = delivery.get('delivered_at')
                picked_up_at = delivery.get('picked_up_at')
                
                if delivered_at and picked_up_at:
                    from datetime import datetime
                    if isinstance(delivered_at, str):
                        delivered_at = datetime.fromisoformat(delivered_at.replace('Z', '+00:00'))
                    if isinstance(picked_up_at, str):
                        picked_up_at = datetime.fromisoformat(picked_up_at.replace('Z', '+00:00'))
                    
                    actual_duration = (delivered_at - picked_up_at).total_seconds() / 60
                    estimated_duration = delivery.get('estimated_duration', 30)
                    effort_actual = actual_duration / estimated_duration if estimated_duration > 0 else 1.0
                else:
                    continue  # Skip if no timing data
                
                # Prepare features
                features = self._prepare_features(
                    delivery, driver, 
                    delivery.get('traffic_factor', 1.0),
                    delivery.get('weather_factor', 1.0)
                )
                features['effort_actual'] = effort_actual
                
                training_rows.append(features)
                
            except Exception as e:
                logger.warning(f"Skipping delivery item: {e}")
                continue
        
        return pd.DataFrame(training_rows)
    
    def _prepare_features(
        self, 
        delivery: Dict, 
        driver: Dict,
        traffic_factor: float,
        weather_factor: float
    ) -> Dict:
        """Prepare feature vector for ML model"""
        
        # Time-based features
        now = datetime.utcnow()
        hour_of_day = now.hour
        day_of_week = now.weekday()
        
        # Delivery features
        base_distance = delivery.get('base_distance') or delivery.get('estimated_distance', 5.0)
        priority = delivery.get('priority', 'normal')
        
        features = {
            'distance': base_distance,
            'package_weight': delivery.get('package_weight', 1.0),
            'package_value': min(delivery.get('package_value', 0.0), 1000.0),  # Cap for normalization
            'priority_low': 1 if priority == 'low' else 0,
            'priority_normal': 1 if priority == 'normal' else 0,
            'priority_high': 1 if priority == 'high' else 0,
            'priority_urgent': 1 if priority == 'urgent' else 0,
            'traffic_factor': traffic_factor,
            'weather_factor': weather_factor,
            'hour_of_day': hour_of_day,
            'day_of_week': day_of_week,
            'is_weekend': 1 if day_of_week >= 5 else 0,
            'is_rush_hour': 1 if hour_of_day in [7, 8, 9, 17, 18, 19] else 0,
        }
        
        # Driver features
        if driver:
            vehicle_type = driver.get('vehicle_type', 'car')
            features.update({
                'driver_total_deliveries': driver.get('total_deliveries', 0),
                'driver_avg_rating': driver.get('average_rating') or driver.get('rating', 5.0),
                'driver_workload_score': driver.get('current_workload_score', 0.0),
                'vehicle_bike': 1 if vehicle_type == 'bike' else 0,
                'vehicle_car': 1 if vehicle_type == 'car' else 0,
                'vehicle_truck': 1 if vehicle_type == 'truck' else 0,
                'vehicle_capacity': driver.get('vehicle_capacity', 1.0),
            })
        else:
            # Default driver features
            features.update({
                'driver_total_deliveries': 0,
                'driver_avg_rating': 5.0,
                'driver_workload_score': 0.0,
                'vehicle_bike': 0,
                'vehicle_car': 1,
                'vehicle_truck': 0,
                'vehicle_capacity': 1.0,
            })
        
        return features
    
    def _generate_shap_explanation(self, features: np.ndarray) -> Dict:
        """Generate SHAP explanation for prediction"""
        
        if not self.explainer:
            return {"explanation": "SHAP explainer not available"}
        
        try:
            # Calculate SHAP values
            shap_values = self.explainer(features.reshape(1, -1))
            
            # Handle both TreeExplainer and regular Explainer formats
            if hasattr(shap_values, 'values'):
                values = shap_values.values[0] if len(shap_values.values.shape) > 1 else shap_values.values
                base_value = shap_values.base_values[0] if hasattr(shap_values, 'base_values') else 0.0
            else:
                # TreeExplainer returns array directly
                values = shap_values[0] if len(shap_values.shape) > 1 else shap_values
                base_value = 0.0
            
            # Get top contributing features
            feature_contributions = []
            for i, (feature_name, shap_value) in enumerate(zip(self.feature_names, values)):
                feature_contributions.append({
                    'feature': feature_name,
                    'value': float(features[i]),
                    'contribution': float(shap_value),
                    'impact': 'increases' if shap_value > 0 else 'decreases'
                })
            
            # Sort by absolute contribution
            feature_contributions.sort(key=lambda x: abs(x['contribution']), reverse=True)
            
            # Generate human-readable explanation
            top_features = feature_contributions[:3]
            explanation_text = "Key factors: "
            
            for i, feat in enumerate(top_features):
                if i > 0:
                    explanation_text += ", "
                explanation_text += f"{feat['feature']} {feat['impact']} effort"
            
            return {
                'explanation': explanation_text,
                'top_features': top_features[:5],
                'base_value': float(base_value),
                'prediction': float(base_value + sum(values))
            }
            
        except Exception as e:
            logger.error(f"SHAP explanation failed: {e}")
            import traceback
            traceback.print_exc()
            return {"error": str(e), "explanation": "ML explanation unavailable"}
    
    def _save_model(self):
        """Save trained model to disk"""
        try:
            model_data = {
                'model': self.model,
                'scaler': self.scaler,
                'feature_names': self.feature_names,
                'version': self.model_version,
                'trained_at': datetime.utcnow()
            }
            
            joblib.dump(model_data, 'ml_model.pkl')
            logger.info("Model saved successfully")
            
        except Exception as e:
            logger.error(f"Failed to save model: {e}")
    
    def _load_model(self):
        """Load trained model from disk"""
        try:
            model_data = joblib.load('ml_model.pkl')
            
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.feature_names = model_data['feature_names']
            self.model_version = model_data.get('version', '1.0.0')
            self.last_training = model_data.get('trained_at')
            
            # Reinitialize SHAP explainer (can't be pickled)
            if self.model and self.scaler:
                try:
                    # Use TreeExplainer for XGBoost
                    self.explainer = shap.TreeExplainer(self.model)
                except:
                    # Fallback to regular explainer
                    dummy_data = np.zeros((10, len(self.feature_names)))
                    self.explainer = shap.Explainer(self.model, dummy_data)
            
            logger.info(f"Model loaded successfully (version: {self.model_version})")
            
        except FileNotFoundError:
            logger.info("No existing model found, will train new model")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
    
    def get_model_info(self) -> Dict:
        """Get information about the current model"""
        return {
            'model_available': self.model is not None,
            'version': self.model_version,
            'last_training': self.last_training.isoformat() if self.last_training else None,
            'feature_count': len(self.feature_names),
            'features': self.feature_names,
            'should_retrain': self.should_retrain_model()
        }