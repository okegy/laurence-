from typing import Any, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud
from app.models import user as user_model
from app.api import deps
from app.services.difficulty_engine import (
    DifficultyEngine, 
    DifficultyFactors, 
    DifficultyResult,
    TrafficLevel,
    WeatherCondition,
    evaluate_delivery_difficulty
)

router = APIRouter()


@router.post("/evaluate", response_model=DifficultyResult)
def evaluate_difficulty(
    *,
    db: Session = Depends(deps.get_db),
    factors: DifficultyFactors,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Evaluate delivery difficulty based on provided factors.
    """
    engine = DifficultyEngine()
    result = engine.calculate_difficulty(factors)
    return result


@router.post("/evaluate-delivery/{delivery_id}", response_model=DifficultyResult)
def evaluate_delivery_difficulty_endpoint(
    *,
    db: Session = Depends(deps.get_db),
    delivery_id: int,
    traffic_level: Optional[TrafficLevel] = TrafficLevel.MODERATE,
    weather_condition: Optional[WeatherCondition] = WeatherCondition.CLEAR,
    is_rush_hour: Optional[bool] = False,
    is_night_delivery: Optional[bool] = False,
    is_weekend: Optional[bool] = False,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Evaluate difficulty for an existing delivery with current conditions.
    """
    delivery = crud.delivery.get(db, id=delivery_id)
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")
    
    result = evaluate_delivery_difficulty(
        delivery,
        traffic_level=traffic_level,
        weather_condition=weather_condition,
        is_rush_hour=is_rush_hour,
        is_night_delivery=is_night_delivery,
        is_weekend=is_weekend
    )
    
    return result


@router.get("/levels")
def get_difficulty_levels(
    current_user: user_model.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get information about difficulty levels and their thresholds.
    """
    return {
        "levels": {
            "L1": {
                "name": "Easy",
                "range": "0.0 - 0.25",
                "description": "Standard deliveries with minimal challenges"
            },
            "L2": {
                "name": "Moderate", 
                "range": "0.25 - 0.50",
                "description": "Deliveries with some complexity or minor challenges"
            },
            "L3": {
                "name": "Hard",
                "range": "0.50 - 0.75", 
                "description": "Challenging deliveries requiring extra effort"
            },
            "L4": {
                "name": "Extreme",
                "range": "0.75 - 1.0",
                "description": "Very difficult deliveries with multiple challenges"
            }
        },
        "factors": {
            "package": "Package weight, size, and value (20% weight)",
            "distance": "Distance and estimated duration (25% weight)",
            "accessibility": "Building floors and elevator availability (15% weight)",
            "traffic": "Current traffic conditions (20% weight)",
            "weather": "Weather impact on delivery (15% weight)",
            "timing": "Time of day factors (5% weight)"
        }
    }


@router.get("/traffic-levels")
def get_traffic_levels(
    current_user: user_model.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get available traffic level options.
    """
    return {
        "traffic_levels": [
            {"value": "low", "description": "Light traffic, smooth roads"},
            {"value": "moderate", "description": "Normal traffic conditions"},
            {"value": "high", "description": "Heavy traffic, delays expected"},
            {"value": "severe", "description": "Severe congestion, major delays"}
        ]
    }


@router.get("/weather-conditions")
def get_weather_conditions(
    current_user: user_model.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get available weather condition options.
    """
    return {
        "weather_conditions": [
            {"value": "clear", "description": "Clear weather, no impact"},
            {"value": "light_rain", "description": "Light rain, minor impact"},
            {"value": "heavy_rain", "description": "Heavy rain, significant impact"},
            {"value": "snow", "description": "Snow conditions, major impact"},
            {"value": "storm", "description": "Storm conditions, extreme impact"}
        ]
    }