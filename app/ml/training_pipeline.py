"""
ML Training Data Pipeline for OmniFair AI
This module handles data collection, preprocessing, and model training using Supabase
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple, Optional
import json
import joblib
from sklearn.ensemble import RandomForestRegressor, IsolationForest
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import warnings
warnings.filterwarnings('ignore')

class MLTrainingPipeline:
    def __init__(self, supabase_client):
        self.client = supabase_client
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.models = {}
        
    def collect_training_data(self, days_back: int = 30) -> pd.DataFrame:
        """Collect comprehensive training data from Supabase"""
        try:
            print(f"📊 Collecting training data from last {days_back} days...")
            
            # Get assignments with delivery and driver data
            cutoff_date = (datetime.utcnow() - timedelta(days=days_back)).isoformat()
            
            assignments = self.client.table("assignment").select("""
                *,
                delivery(pickup_latitude, pickup_longitude, delivery_latitude, delivery_longitude,
                        package_weight, package_value, estimated_distance, estimated_duration,
                        pickup_floor, delivery_floor, has_elevator_pickup, has_elevator_delivery,
                        priority),
                driver(vehicle_type, rating, total_deliveries)
            """).gte("assigned_at", cutoff_date).execute()
            
            if not assignments.data:
                print("⚠️  No assignment data found for training period")
                return pd.DataFrame()
            
            # Convert to DataFrame
            df = pd.DataFrame(assignments.data)
            
            # Extract nested data
            df['pickup_lat'] = df['delivery'].apply(lambda x: x['pickup_latitude'] if x else None)
            df['pickup_lng'] = df['delivery'].apply(lambda x: x['pickup_longitude'] if x else None)
            df['delivery_lat'] = df['delivery'].apply(lambda x: x['delivery_latitude'] if x else None)
            df['delivery_lng'] = df['delivery'].apply(lambda x: x['delivery_longitude'] if x else None)
            df['package_weight'] = df['delivery'].apply(lambda x: x['package_weight'] if x else None)
            df['package_value'] = df['delivery'].apply(lambda x: x['package_value'] if x else None)
            df['estimated_distance'] = df['delivery'].apply(lambda x: x['estimated_distance'] if x else None)
            df['estimated_duration'] = df['delivery'].apply(lambda x: x['estimated_duration'] if x else None)
            df['pickup_floor'] = df['delivery'].apply(lambda x: x['pickup_floor'] if x else 0)
            df['delivery_floor'] = df['delivery'].apply(lambda x: x['delivery_floor'] if x else 0)
            df['has_elevator_pickup'] = df['delivery'].apply(lambda x: x['has_elevator_pickup'] if x else True)
            df['has_elevator_delivery'] = df['delivery'].apply(lambda x: x['has_elevator_delivery'] if x else True)
            df['priority'] = df['delivery'].apply(lambda x: x['priority'] if x else 'normal')
            
            df['vehicle_type'] = df['driver'].apply(lambda x: x['vehicle_type'] if x else 'car')
            df['driver_rating'] = df['driver'].apply(lambda x: x['rating'] if x else 5.0)
            df['driver_total_deliveries'] = df['driver'].apply(lambda x: x['total_deliveries'] if x else 0)
            
            # Clean up columns
            df = df.drop(['delivery', 'driver'], axis=1)
            
            print(f"✅ Collected {len(df)} assignment records for training")
            return df
            
        except Exception as e:
            print(f"❌ Error collecting training data: {e}")
            return pd.DataFrame()
    
    def preprocess_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series, pd.Series]:
        """Preprocess data for ML training"""
        try:
            print("🔄 Preprocessing training data...")
            
            # Handle missing values
            df = df.fillna({
                'package_value': df['package_value'].median(),
                'driver_rating': 5.0,
                'driver_total_deliveries': 0
            })
            
            # Feature engineering
            df_processed = df.copy()
            
            # Time-based features
            df_processed['assigned_hour'] = pd.to_datetime(df_processed['assigned_at']).dt.hour
            df_processed['assigned_dayofweek'] = pd.to_datetime(df_processed['assigned_at']).dt.dayofweek
            df_processed['is_weekend'] = df_processed['assigned_dayofweek'].isin([5, 6]).astype(int)
            
            # Distance and duration ratios
            df_processed['distance_ratio'] = df_processed['actual_distance'] / (df_processed['estimated_distance'] + 1e-8)
            df_processed['duration_ratio'] = df_processed['actual_duration'] / (df_processed['estimated_duration'] + 1e-8)
            
            # Driver experience features
            df_processed['experience_level'] = pd.cut(df_processed['driver_total_deliveries'], 
                                                    bins=[0, 50, 200, 500, float('inf')], 
                                                    labels=['novice', 'intermediate', 'experienced', 'expert'])
            
            # Priority encoding
            priority_mapping = {'low': 1, 'normal': 2, 'high': 3, 'urgent': 4}
            df_processed['priority_numeric'] = df_processed['priority'].map(priority_mapping)
            
            # Select features for training
            feature_columns = [
                'package_weight', 'package_value', 'estimated_distance', 'estimated_duration',
                'pickup_floor', 'delivery_floor', 'has_elevator_pickup', 'has_elevator_delivery',
                'pickup_lat', 'pickup_lng', 'delivery_lat', 'delivery_lng',
                'driver_rating', 'driver_total_deliveries', 'priority_numeric',
                'assigned_hour', 'assigned_dayofweek', 'is_weekend',
                'distance_ratio', 'duration_ratio'
            ]
            
            # Encode categorical variables
            categorical_features = ['vehicle_type', 'experience_level']
            for feature in categorical_features:
                if feature in df_processed.columns:
                    if feature not in self.label_encoders:
                        self.label_encoders[feature] = LabelEncoder()
                        df_processed[feature] = self.label_encoders[feature].fit_transform(df_processed[feature].astype(str))
                    else:
                        # Handle unseen categories
                        df_processed[feature] = df_processed[feature].astype(str)
                        known_categories = set(self.label_encoders[feature].classes_)
                        df_processed[feature] = df_processed[feature].apply(
                            lambda x: x if x in known_categories else list(known_categories)[0]
                        )
                        df_processed[feature] = self.label_encoders[feature].transform(df_processed[feature])
                    feature_columns.append(feature)
            
            # Prepare target variables
            X = df_processed[feature_columns].copy()
            y_difficulty = df_processed['difficulty_score']
            y_fairness = df_processed['fairness_score']
            
            # Scale features
            X_scaled = pd.DataFrame(
                self.scaler.fit_transform(X),
                columns=X.columns,
                index=X.index
            )
            
            print(f"✅ Preprocessed data with {X_scaled.shape[1]} features")
            return X_scaled, y_difficulty, y_fairness
            
        except Exception as e:
            print(f"❌ Error preprocessing data: {e}")
            return pd.DataFrame(), pd.Series(), pd.Series()
    
    def train_models(self, X: pd.DataFrame, y_difficulty: pd.Series, y_fairness: pd.Series) -> Dict[str, Any]:
        """Train ML models for difficulty prediction and fairness scoring"""
        try:
            print("🤖 Training ML models...")
            
            # Split data
            X_train, X_test, y_diff_train, y_diff_test, y_fair_train, y_fair_test = train_test_split(
                X, y_difficulty, y_fairness, test_size=0.2, random_state=42
            )
            
            # Train difficulty prediction model
            print("   Training difficulty prediction model...")
            difficulty_model = RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                min_samples_split=5,
                random_state=42
            )
            difficulty_model.fit(X_train, y_diff_train)
            
            # Train fairness scoring model
            print("   Training fairness scoring model...")
            fairness_model = RandomForestRegressor(
                n_estimators=100,
                max_depth=8,
                min_samples_split=5,
                random_state=42
            )
            fairness_model.fit(X_train, y_fair_train)
            
            # Evaluate models
            diff_pred = difficulty_model.predict(X_test)
            fair_pred = fairness_model.predict(X_test)
            
            diff_rmse = np.sqrt(mean_squared_error(y_diff_test, diff_pred))
            diff_r2 = r2_score(y_diff_test, diff_pred)
            
            fair_rmse = np.sqrt(mean_squared_error(y_fair_test, fair_pred))
            fair_r2 = r2_score(y_fair_test, fair_pred)
            
            # Store models
            self.models = {
                'difficulty_model': difficulty_model,
                'fairness_model': fairness_model
            }
            
            results = {
                'difficulty_model_metrics': {
                    'rmse': diff_rmse,
                    'r2_score': diff_r2
                },
                'fairness_model_metrics': {
                    'rmse': fair_rmse,
                    'r2_score': fair_r2
                },
                'training_samples': len(X_train),
                'test_samples': len(X_test),
                'features_used': list(X.columns),
                'trained_at': datetime.utcnow().isoformat()
            }
            
            print(f"✅ Models trained successfully!")
            print(f"   Difficulty Model - RMSE: {diff_rmse:.4f}, R²: {diff_r2:.4f}")
            print(f"   Fairness Model - RMSE: {fair_rmse:.4f}, R²: {fair_r2:.4f}")
            
            return results
            
        except Exception as e:
            print(f"❌ Error training models: {e}")
            return {}
    
    def detect_bias_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Detect potential bias patterns in the data"""
        try:
            print("🔍 Analyzing for bias patterns...")
            
            bias_analysis = {}
            
            # Check for demographic bias (using vehicle type as proxy)
            if 'vehicle_type' in df.columns and 'difficulty_score' in df.columns:
                vehicle_bias = df.groupby('vehicle_type')['difficulty_score'].agg(['mean', 'std', 'count'])
                bias_analysis['vehicle_type_bias'] = vehicle_bias.to_dict()
            
            # Check for temporal bias
            if 'assigned_hour' in df.columns and 'difficulty_score' in df.columns:
                hourly_bias = df.groupby('assigned_hour')['difficulty_score'].agg(['mean', 'std'])
                bias_analysis['hourly_bias'] = hourly_bias.to_dict()
            
            # Check for outlier patterns using Isolation Forest
            if len(df) > 50:
                numerical_cols = df.select_dtypes(include=[np.number]).columns
                X_numeric = df[numerical_cols].fillna(0)
                
                iso_forest = IsolationForest(contamination=0.1, random_state=42)
                outlier_scores = iso_forest.fit_predict(X_numeric)
                
                bias_analysis['outlier_detection'] = {
                    'outliers_found': int(sum(outlier_scores == -1)),
                    'outlier_percentage': float(sum(outlier_scores == -1) / len(outlier_scores) * 100)
                }
            
            print(f"✅ Bias analysis completed")
            return bias_analysis
            
        except Exception as e:
            print(f"❌ Error in bias detection: {e}")
            return {}
    
    def save_models(self, filepath: str = "ml_models"):
        """Save trained models and preprocessing objects"""
        try:
            import os
            os.makedirs(filepath, exist_ok=True)
            
            # Save models
            joblib.dump(self.models, f"{filepath}/models.pkl")
            joblib.dump(self.scaler, f"{filepath}/scaler.pkl")
            joblib.dump(self.label_encoders, f"{filepath}/label_encoders.pkl")
            
            print(f"✅ Models saved to {filepath}/")
            return True
            
        except Exception as e:
            print(f"❌ Error saving models: {e}")
            return False
    
    def load_models(self, filepath: str = "ml_models"):
        """Load trained models and preprocessing objects"""
        try:
            # Load models
            self.models = joblib.load(f"{filepath}/models.pkl")
            self.scaler = joblib.load(f"{filepath}/scaler.pkl")
            self.label_encoders = joblib.load(f"{filepath}/label_encoders.pkl")
            
            print(f"✅ Models loaded from {filepath}/")
            return True
            
        except Exception as e:
            print(f"❌ Error loading models: {e}")
            return False
    
    def predict_difficulty_and_fairness(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Make predictions using trained models"""
        try:
            if not self.models:
                raise ValueError("Models not trained or loaded")
            
            # Convert features to DataFrame
            df = pd.DataFrame([features])
            
            # Apply same preprocessing
            # Encode categorical variables
            for feature, encoder in self.label_encoders.items():
                if feature in df.columns:
                    df[feature] = df[feature].astype(str)
                    known_categories = set(encoder.classes_)
                    df[feature] = df[feature].apply(
                        lambda x: x if x in known_categories else list(known_categories)[0]
                    )
                    df[feature] = encoder.transform(df[feature])
            
            # Scale features
            X_scaled = pd.DataFrame(
                self.scaler.transform(df),
                columns=df.columns,
                index=df.index
            )
            
            # Make predictions
            difficulty_pred = self.models['difficulty_model'].predict(X_scaled)[0]
            fairness_pred = self.models['fairness_model'].predict(X_scaled)[0]
            
            # Determine difficulty level
            if difficulty_pred <= 0.25:
                level = "L1"
            elif difficulty_pred <= 0.5:
                level = "L2"
            elif difficulty_pred <= 0.75:
                level = "L3"
            else:
                level = "L4"
            
            return {
                'difficulty_score': float(difficulty_pred),
                'difficulty_level': level,
                'fairness_score': float(fairness_pred),
                'confidence': 0.85  # Placeholder confidence score
            }
            
        except Exception as e:
            print(f"❌ Error making predictions: {e}")
            return {}

# Global pipeline instance
ml_pipeline = None

def get_ml_pipeline(supabase_client):
    """Get or create ML pipeline instance"""
    global ml_pipeline
    if ml_pipeline is None:
        ml_pipeline = MLTrainingPipeline(supabase_client)
    return ml_pipeline

def run_full_training_cycle(supabase_client, days_back: int = 30):
    """Run complete ML training cycle"""
    try:
        print("🚀 Starting full ML training cycle...")
        
        pipeline = get_ml_pipeline(supabase_client)
        
        # 1. Collect data
        df = pipeline.collect_training_data(days_back)
        if df.empty:
            print("❌ No data available for training")
            return False
        
        # 2. Preprocess data
        X, y_difficulty, y_fairness = pipeline.preprocess_data(df)
        if X.empty:
            print("❌ Failed to preprocess data")
            return False
        
        # 3. Train models
        results = pipeline.train_models(X, y_difficulty, y_fairness)
        
        # 4. Detect bias
        bias_results = pipeline.detect_bias_patterns(df)
        results['bias_analysis'] = bias_results
        
        # 5. Save models
        pipeline.save_models()
        
        print("🎉 Full training cycle completed successfully!")
        return results
        
    except Exception as e:
        print(f"❌ Error in training cycle: {e}")
        return False