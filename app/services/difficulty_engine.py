"""
Difficulty Scoring Engine

Measures objective delivery difficulty based on multiple factors:
- Package weight and dimensions
- Distance and estimated duration
- Traffic severity
- Weather conditions
- Building accessibility (stairs, elevators)
- Time of day factors

Returns normalized difficulty score (0.0 to 1.0) and difficulty level (L1-L4)
"""

from typing import Dict, Any, Optional, Tuple
from datetime import datetime
import math
from enum import Enum
from pydantic import BaseModel

from app.models.assignment import DifficultyLevel
from app.models.delivery import Delivery


class WeatherCondition(str, Enum):
    CLEAR = "clear"
    LIGHT_RAIN = "light_rain"
    HEAVY_RAIN = "heavy_rain"
    SNOW = "snow"
    STORM = "storm"


class TrafficLevel(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    SEVERE = "severe"


class DifficultyFactors(BaseModel):
    """Input factors for difficulty calculation"""
    # Package factors
    package_weight: float  # kg
    package_dimensions: Optional[Dict[str, float]] = None  # length, width, height in cm
    package_value: Optional[float] = None  # monetary value
    
    # Distance and time factors
    distance: float  # km
    estimated_duration: int  # minutes
    
    # Building accessibility
    pickup_floor: int = 0
    delivery_floor: int = 0
    has_elevator_pickup: bool = True
    has_elevator_delivery: bool = True
    
    # External conditions
    traffic_level: TrafficLevel = TrafficLevel.MODERATE
    weather_condition: WeatherCondition = WeatherCondition.CLEAR
    
    # Time factors
    is_rush_hour: bool = False
    is_night_delivery: bool = False
    is_weekend: bool = False


class DifficultyResult(BaseModel):
    """Result of difficulty calculation"""
    difficulty_score: float  # 0.0 to 1.0
    difficulty_level: DifficultyLevel  # L1, L2, L3, L4
    factor_breakdown: Dict[str, float]  # Individual factor contributions
    explanation: str  # Human-readable explanation


class DifficultyEngine:
    """
    Core difficulty scoring engine
    """
    
    # Weight configuration for different factors
    WEIGHTS = {
        "package": 0.20,      # Package weight and size
        "distance": 0.25,     # Distance and duration
        "accessibility": 0.15, # Stairs, elevators
        "traffic": 0.20,      # Traffic conditions
        "weather": 0.15,      # Weather impact
        "timing": 0.05        # Time of day factors
    }
    
    # Difficulty level thresholds
    LEVEL_THRESHOLDS = {
        DifficultyLevel.L1: (0.0, 0.25),   # Easy: 0.0 - 0.25
        DifficultyLevel.L2: (0.25, 0.50),  # Moderate: 0.25 - 0.50
        DifficultyLevel.L3: (0.50, 0.75),  # Hard: 0.50 - 0.75
        DifficultyLevel.L4: (0.75, 1.0),   # Extreme: 0.75 - 1.0
    }
    
    def calculate_difficulty(self, factors: DifficultyFactors) -> DifficultyResult:
        """
        Calculate overall difficulty score from input factors
        """
        # Calculate individual factor scores
        package_score = self._calculate_package_difficulty(factors)
        distance_score = self._calculate_distance_difficulty(factors)
        accessibility_score = self._calculate_accessibility_difficulty(factors)
        traffic_score = self._calculate_traffic_difficulty(factors)
        weather_score = self._calculate_weather_difficulty(factors)
        timing_score = self._calculate_timing_difficulty(factors)
        
        # Weighted combination
        total_score = (
            package_score * self.WEIGHTS["package"] +
            distance_score * self.WEIGHTS["distance"] +
            accessibility_score * self.WEIGHTS["accessibility"] +
            traffic_score * self.WEIGHTS["traffic"] +
            weather_score * self.WEIGHTS["weather"] +
            timing_score * self.WEIGHTS["timing"]
        )
        
        # Ensure score is within bounds
        total_score = max(0.0, min(1.0, total_score))
        
        # Determine difficulty level
        difficulty_level = self._score_to_level(total_score)
        
        # Create factor breakdown
        factor_breakdown = {
            "package": round(package_score, 3),
            "distance": round(distance_score, 3),
            "accessibility": round(accessibility_score, 3),
            "traffic": round(traffic_score, 3),
            "weather": round(weather_score, 3),
            "timing": round(timing_score, 3),
            "total": round(total_score, 3)
        }
        
        # Generate explanation
        explanation = self._generate_explanation(factors, factor_breakdown, difficulty_level)
        
        return DifficultyResult(
            difficulty_score=round(total_score, 3),
            difficulty_level=difficulty_level,
            factor_breakdown=factor_breakdown,
            explanation=explanation
        )
    
    def _calculate_package_difficulty(self, factors: DifficultyFactors) -> float:
        """Calculate difficulty based on package characteristics"""
        weight_score = 0.0
        size_score = 0.0
        value_score = 0.0
        
        # Weight factor (0-1 normalized)
        # 0-2kg = easy, 2-10kg = moderate, 10-20kg = hard, 20kg+ = extreme
        if factors.package_weight <= 2:
            weight_score = 0.1
        elif factors.package_weight <= 10:
            weight_score = 0.3 + (factors.package_weight - 2) / 8 * 0.3
        elif factors.package_weight <= 20:
            weight_score = 0.6 + (factors.package_weight - 10) / 10 * 0.3
        else:
            weight_score = 0.9 + min(0.1, (factors.package_weight - 20) / 30)
        
        # Size factor (if dimensions provided)
        if factors.package_dimensions:
            dims = factors.package_dimensions
            volume = dims.get("length", 30) * dims.get("width", 20) * dims.get("height", 10)
            # Volume in cubic cm, normalize to 0-1
            # Small: <10000, Medium: 10000-50000, Large: 50000-100000, XL: 100000+
            if volume < 10000:
                size_score = 0.1
            elif volume < 50000:
                size_score = 0.3
            elif volume < 100000:
                size_score = 0.6
            else:
                size_score = 0.9
        
        # Value factor (higher value = more careful handling required)
        if factors.package_value:
            if factors.package_value < 50:
                value_score = 0.0
            elif factors.package_value < 200:
                value_score = 0.2
            elif factors.package_value < 500:
                value_score = 0.4
            else:
                value_score = 0.6
        
        # Combine factors (weight is most important)
        return weight_score * 0.6 + size_score * 0.3 + value_score * 0.1
    
    def _calculate_distance_difficulty(self, factors: DifficultyFactors) -> float:
        """Calculate difficulty based on distance and duration"""
        distance_score = 0.0
        duration_score = 0.0
        
        # Distance factor
        # 0-2km = easy, 2-10km = moderate, 10-20km = hard, 20km+ = extreme
        if factors.distance <= 2:
            distance_score = 0.1
        elif factors.distance <= 10:
            distance_score = 0.2 + (factors.distance - 2) / 8 * 0.3
        elif factors.distance <= 20:
            distance_score = 0.5 + (factors.distance - 10) / 10 * 0.3
        else:
            distance_score = 0.8 + min(0.2, (factors.distance - 20) / 30)
        
        # Duration factor (efficiency check)
        expected_duration = factors.distance * 3  # 3 minutes per km baseline
        if factors.estimated_duration > expected_duration * 1.5:
            duration_score = 0.6  # Inefficient route
        elif factors.estimated_duration > expected_duration * 1.2:
            duration_score = 0.3  # Slightly inefficient
        else:
            duration_score = 0.1  # Efficient route
        
        return distance_score * 0.7 + duration_score * 0.3
    
    def _calculate_accessibility_difficulty(self, factors: DifficultyFactors) -> float:
        """Calculate difficulty based on building accessibility"""
        pickup_score = 0.0
        delivery_score = 0.0
        
        # Pickup accessibility
        if factors.pickup_floor == 0:
            pickup_score = 0.0  # Ground floor
        elif factors.has_elevator_pickup:
            pickup_score = 0.1 + factors.pickup_floor * 0.02  # Elevator available
        else:
            pickup_score = 0.3 + factors.pickup_floor * 0.1  # Stairs only
        
        # Delivery accessibility
        if factors.delivery_floor == 0:
            delivery_score = 0.0  # Ground floor
        elif factors.has_elevator_delivery:
            delivery_score = 0.1 + factors.delivery_floor * 0.02  # Elevator available
        else:
            delivery_score = 0.3 + factors.delivery_floor * 0.1  # Stairs only
        
        # Cap at 1.0
        pickup_score = min(1.0, pickup_score)
        delivery_score = min(1.0, delivery_score)
        
        return (pickup_score + delivery_score) / 2
    
    def _calculate_traffic_difficulty(self, factors: DifficultyFactors) -> float:
        """Calculate difficulty based on traffic conditions"""
        traffic_scores = {
            TrafficLevel.LOW: 0.1,
            TrafficLevel.MODERATE: 0.3,
            TrafficLevel.HIGH: 0.6,
            TrafficLevel.SEVERE: 0.9
        }
        return traffic_scores.get(factors.traffic_level, 0.3)
    
    def _calculate_weather_difficulty(self, factors: DifficultyFactors) -> float:
        """Calculate difficulty based on weather conditions"""
        weather_scores = {
            WeatherCondition.CLEAR: 0.0,
            WeatherCondition.LIGHT_RAIN: 0.3,
            WeatherCondition.HEAVY_RAIN: 0.6,
            WeatherCondition.SNOW: 0.8,
            WeatherCondition.STORM: 1.0
        }
        return weather_scores.get(factors.weather_condition, 0.0)
    
    def _calculate_timing_difficulty(self, factors: DifficultyFactors) -> float:
        """Calculate difficulty based on timing factors"""
        score = 0.0
        
        if factors.is_rush_hour:
            score += 0.4
        if factors.is_night_delivery:
            score += 0.3
        if factors.is_weekend:
            score -= 0.1  # Slightly easier on weekends
        
        return max(0.0, min(1.0, score))
    
    def _score_to_level(self, score: float) -> DifficultyLevel:
        """Convert numerical score to difficulty level"""
        for level, (min_score, max_score) in self.LEVEL_THRESHOLDS.items():
            if min_score <= score < max_score:
                return level
        return DifficultyLevel.L4  # Default to highest if score is 1.0
    
    def _generate_explanation(
        self, 
        factors: DifficultyFactors, 
        breakdown: Dict[str, float], 
        level: DifficultyLevel
    ) -> str:
        """Generate human-readable explanation of difficulty assessment"""
        
        explanations = []
        
        # Package factors
        if breakdown["package"] > 0.6:
            explanations.append(f"Heavy package ({factors.package_weight}kg)")
        elif breakdown["package"] > 0.3:
            explanations.append(f"Moderate package weight ({factors.package_weight}kg)")
        
        # Distance factors
        if breakdown["distance"] > 0.6:
            explanations.append(f"Long distance ({factors.distance}km)")
        elif breakdown["distance"] > 0.3:
            explanations.append(f"Moderate distance ({factors.distance}km)")
        
        # Accessibility factors
        if breakdown["accessibility"] > 0.3:
            stairs_info = []
            if factors.pickup_floor > 0 and not factors.has_elevator_pickup:
                stairs_info.append(f"pickup floor {factors.pickup_floor} (no elevator)")
            if factors.delivery_floor > 0 and not factors.has_elevator_delivery:
                stairs_info.append(f"delivery floor {factors.delivery_floor} (no elevator)")
            if stairs_info:
                explanations.append(f"Stairs required: {', '.join(stairs_info)}")
            elif factors.pickup_floor > 3 or factors.delivery_floor > 3:
                explanations.append(f"High floors: pickup {factors.pickup_floor}, delivery {factors.delivery_floor}")
        
        # Traffic factors
        if breakdown["traffic"] > 0.5:
            explanations.append(f"Heavy traffic ({factors.traffic_level.value})")
        elif breakdown["traffic"] > 0.3:
            explanations.append(f"Moderate traffic ({factors.traffic_level.value})")
        
        # Weather factors
        if breakdown["weather"] > 0.5:
            explanations.append(f"Adverse weather ({factors.weather_condition.value})")
        elif breakdown["weather"] > 0.2:
            explanations.append(f"Light weather impact ({factors.weather_condition.value})")
        
        # Timing factors
        if breakdown["timing"] > 0.3:
            timing_factors = []
            if factors.is_rush_hour:
                timing_factors.append("rush hour")
            if factors.is_night_delivery:
                timing_factors.append("night delivery")
            if timing_factors:
                explanations.append(f"Challenging timing: {', '.join(timing_factors)}")
        
        # Combine explanations
        if explanations:
            explanation = f"Difficulty Level {level.value}: " + "; ".join(explanations)
        else:
            explanation = f"Difficulty Level {level.value}: Standard delivery conditions"
        
        return explanation


# Convenience function for API usage
def evaluate_delivery_difficulty(delivery: Delivery, **kwargs) -> DifficultyResult:
    """
    Evaluate difficulty for a delivery object with optional external factors
    """
    engine = DifficultyEngine()
    
    # Extract factors from delivery
    factors = DifficultyFactors(
        package_weight=delivery.package_weight,
        package_dimensions=delivery.package_dimensions,
        package_value=delivery.package_value,
        distance=delivery.estimated_distance,
        estimated_duration=delivery.estimated_duration,
        pickup_floor=delivery.pickup_floor,
        delivery_floor=delivery.delivery_floor,
        has_elevator_pickup=delivery.has_elevator_pickup,
        has_elevator_delivery=delivery.has_elevator_delivery,
        # External factors from kwargs
        traffic_level=kwargs.get("traffic_level", TrafficLevel.MODERATE),
        weather_condition=kwargs.get("weather_condition", WeatherCondition.CLEAR),
        is_rush_hour=kwargs.get("is_rush_hour", False),
        is_night_delivery=kwargs.get("is_night_delivery", False),
        is_weekend=kwargs.get("is_weekend", False)
    )
    
    return engine.calculate_difficulty(factors)