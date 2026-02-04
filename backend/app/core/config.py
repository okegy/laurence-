"""
Configuration settings for OmniFair AI
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import List

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Application
    PROJECT_NAME: str = "OmniFair AI"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Security
    SECRET_KEY: str = Field(
        default="your-secret-key-change-in-production",
        alias="JWT_SECRET_KEY",
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    
    # Database - Supabase only
    SUPABASE_URL: str = Field(default="", description="Supabase project URL")
    SUPABASE_KEY: str = Field(default="", description="Supabase anon/public key")
    SUPABASE_SERVICE_ROLE_KEY: str = Field(default="", description="Supabase service role key (for admin operations)")
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # External APIs - Now using Google APIs
    GOOGLE_MAPS_API_KEY: str = ""
    GOOGLE_PLACES_API_KEY: str = ""
    OPENWEATHER_API_KEY: str = ""
    
    # CORS
    ALLOWED_HOSTS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000"
    ]
    
    # ML Model Settings
    MODEL_UPDATE_INTERVAL_HOURS: int = 24
    MIN_TRAINING_SAMPLES: int = 100
    SHAP_EXPLANATION_SAMPLES: int = 100
    
    # Fairness Parameters
    MAX_WORKLOAD_IMBALANCE: float = 0.2  # 20% max imbalance
    DIFFICULTY_WEIGHT: float = 0.7
    FAIRNESS_WEIGHT: float = 0.3
    
    # Delivery Settings
    BASE_PAY_PER_MILE: float = 2.50
    DIFFICULTY_MULTIPLIER_MAX: float = 2.0
    WEATHER_PENALTY_MAX: float = 0.5
    TRAFFIC_PENALTY_MAX: float = 0.3

settings = Settings()