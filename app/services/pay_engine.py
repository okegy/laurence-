"""
Pay Calculation Engine

Calculates fair and transparent pay for delivery assignments based on:
- Base pay (fixed amount per delivery)
- Distance pay (per kilometer)
- Difficulty bonus (based on delivery complexity)
- Traffic bonus (for challenging traffic conditions)
- Weather bonus (for adverse weather)
- Fairness compensation (for drivers with historically low fairness)
- Time-based bonuses (rush hour, night delivery, weekend)

All pay rules are configurable and auditable.
"""

from typing import Dict, Any, Optional, List
from datetime import datetime, time
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app import crud
from app.models.assignment import Assignment, DifficultyLevel
from app.models.delivery import Delivery
from app.services.difficulty_engine import TrafficLevel, WeatherCondition
from app.services.fairness_engine import evaluate_driver_fairness


class PayConfiguration(BaseModel):
    """Configurable pay rates and rules"""
    
    # Base rates
    base_delivery_pay: float = 8.00  # Fixed amount per delivery
    per_km_rate: float = 2.50        # Rate per kilometer
    
    # Difficulty multipliers
    difficulty_multipliers: Dict[str, float] = {
        "L1": 1.0,   # Easy - no bonus
        "L2": 1.2,   # Moderate - 20% bonus
        "L3": 1.5,   # Hard - 50% bonus
        "L4": 2.0    # Extreme - 100% bonus
    }
    
    # Traffic bonuses (percentage of base pay)
    traffic_bonuses: Dict[str, float] = {
        "low": 0.0,
        "moderate": 0.0,
        "high": 0.10,      # 10% bonus
        "severe": 0.20     # 20% bonus
    }
    
    # Weather bonuses (percentage of base pay)
    weather_bonuses: Dict[str, float] = {
        "clear": 0.0,
        "light_rain": 0.05,    # 5% bonus
        "heavy_rain": 0.15,    # 15% bonus
        "snow": 0.25,          # 25% bonus
        "storm": 0.30          # 30% bonus
    }
    
    # Time-based bonuses (percentage of base pay)
    time_bonuses: Dict[str, float] = {
        "rush_hour": 0.15,     # 15% bonus during rush hour
        "night_delivery": 0.20, # 20% bonus for night deliveries (10pm-6am)
        "weekend": 0.10,       # 10% bonus on weekends
        "holiday": 0.25        # 25% bonus on holidays
    }
    
    # Fairness compensation
    fairness_compensation: Dict[str, float] = {
        "low_fairness_threshold": 0.5,    # Fairness index below this gets compensation
        "compensation_rate": 0.10         # 10% compensation for low fairness
    }
    
    # Package value insurance (percentage of package value)
    insurance_rates: Dict[str, float] = {
        "low_value_threshold": 100.0,     # Below this = no insurance fee
        "high_value_threshold": 500.0,    # Above this = higher insurance
        "standard_rate": 0.01,            # 1% of package value
        "high_value_rate": 0.015          # 1.5% for high-value packages
    }


class PayBreakdown(BaseModel):
    """Detailed breakdown of pay calculation"""
    assignment_id: int
    driver_id: int
    delivery_id: int
    
    # Base components
    base_pay: float
    distance_pay: float
    
    # Bonuses
    difficulty_bonus: float
    traffic_bonus: float
    weather_bonus: float
    time_bonus: float
    fairness_compensation: float
    insurance_fee: float
    
    # Totals
    gross_pay: float
    deductions: float
    final_pay: float
    
    # Metadata
    calculation_timestamp: datetime
    pay_configuration: PayConfiguration
    explanation: str


class PayEngine:
    """
    Core pay calculation engine
    """
    
    def __init__(self, db: Session, config: Optional[PayConfiguration] = None):
        self.db = db
        self.config = config or PayConfiguration()
    
    def calculate_pay(
        self,
        assignment: Assignment,
        traffic_level: TrafficLevel = TrafficLevel.MODERATE,
        weather_condition: WeatherCondition = WeatherCondition.CLEAR,
        delivery_time: Optional[datetime] = None
    ) -> PayBreakdown:
        """
        Calculate complete pay breakdown for an assignment
        """
        delivery = assignment.delivery
        
        if delivery_time is None:
            delivery_time = datetime.utcnow()
        
        # Calculate base components
        base_pay = self._calculate_base_pay()
        distance_pay = self._calculate_distance_pay(delivery)
        
        # Calculate bonuses
        difficulty_bonus = self._calculate_difficulty_bonus(assignment, base_pay + distance_pay)
        traffic_bonus = self._calculate_traffic_bonus(traffic_level, base_pay)
        weather_bonus = self._calculate_weather_bonus(weather_condition, base_pay)
        time_bonus = self._calculate_time_bonus(delivery_time, base_pay)
        fairness_compensation = self._calculate_fairness_compensation(assignment.driver_id, base_pay)
        
        # Calculate insurance fee
        insurance_fee = self._calculate_insurance_fee(delivery)
        
        # Calculate totals
        gross_pay = (
            base_pay + distance_pay + difficulty_bonus + 
            traffic_bonus + weather_bonus + time_bonus + fairness_compensation
        )
        
        deductions = insurance_fee
        final_pay = gross_pay - deductions
        
        # Generate explanation
        explanation = self._generate_explanation(
            base_pay, distance_pay, difficulty_bonus, traffic_bonus,
            weather_bonus, time_bonus, fairness_compensation, insurance_fee
        )
        
        return PayBreakdown(
            assignment_id=assignment.id,
            driver_id=assignment.driver_id,
            delivery_id=assignment.delivery_id,
            base_pay=round(base_pay, 2),
            distance_pay=round(distance_pay, 2),
            difficulty_bonus=round(difficulty_bonus, 2),
            traffic_bonus=round(traffic_bonus, 2),
            weather_bonus=round(weather_bonus, 2),
            time_bonus=round(time_bonus, 2),
            fairness_compensation=round(fairness_compensation, 2),
            insurance_fee=round(insurance_fee, 2),
            gross_pay=round(gross_pay, 2),
            deductions=round(deductions, 2),
            final_pay=round(final_pay, 2),
            calculation_timestamp=datetime.utcnow(),
            pay_configuration=self.config,
            explanation=explanation
        )
    
    def update_assignment_pay(
        self,
        assignment_id: int,
        traffic_level: TrafficLevel = TrafficLevel.MODERATE,
        weather_condition: WeatherCondition = WeatherCondition.CLEAR,
        delivery_time: Optional[datetime] = None
    ) -> Assignment:
        """
        Calculate and update pay for an existing assignment
        """
        assignment = crud.assignment.get(self.db, id=assignment_id)
        if not assignment:
            raise ValueError(f"Assignment {assignment_id} not found")
        
        pay_breakdown = self.calculate_pay(assignment, traffic_level, weather_condition, delivery_time)
        
        # Update assignment with calculated pay
        assignment_update = {
            "base_pay": pay_breakdown.base_pay,
            "difficulty_bonus": pay_breakdown.difficulty_bonus,
            "traffic_bonus": pay_breakdown.traffic_bonus,
            "weather_bonus": pay_breakdown.weather_bonus,
            "fairness_compensation": pay_breakdown.fairness_compensation,
            "final_pay": pay_breakdown.final_pay,
            "reasoning_metadata": {
                **(assignment.reasoning_metadata or {}),
                "pay_breakdown": pay_breakdown.dict(),
                "pay_calculation_timestamp": datetime.utcnow().isoformat()
            }
        }
        
        updated_assignment = crud.assignment.update(self.db, db_obj=assignment, obj_in=assignment_update)
        return updated_assignment
    
    def _calculate_base_pay(self) -> float:
        """Calculate base delivery pay"""
        return self.config.base_delivery_pay
    
    def _calculate_distance_pay(self, delivery: Delivery) -> float:
        """Calculate pay based on delivery distance"""
        return delivery.estimated_distance * self.config.per_km_rate
    
    def _calculate_difficulty_bonus(self, assignment: Assignment, base_amount: float) -> float:
        """Calculate bonus based on delivery difficulty"""
        difficulty_level = assignment.difficulty_level.value
        multiplier = self.config.difficulty_multipliers.get(difficulty_level, 1.0)
        
        # Bonus is the additional amount above base (multiplier - 1.0)
        bonus_multiplier = multiplier - 1.0
        return base_amount * bonus_multiplier
    
    def _calculate_traffic_bonus(self, traffic_level: TrafficLevel, base_pay: float) -> float:
        """Calculate bonus for traffic conditions"""
        bonus_rate = self.config.traffic_bonuses.get(traffic_level.value, 0.0)
        return base_pay * bonus_rate
    
    def _calculate_weather_bonus(self, weather_condition: WeatherCondition, base_pay: float) -> float:
        """Calculate bonus for weather conditions"""
        bonus_rate = self.config.weather_bonuses.get(weather_condition.value, 0.0)
        return base_pay * bonus_rate
    
    def _calculate_time_bonus(self, delivery_time: datetime, base_pay: float) -> float:
        """Calculate time-based bonuses"""
        total_bonus = 0.0
        
        # Rush hour bonus (7-9 AM, 5-7 PM on weekdays)
        if self._is_rush_hour(delivery_time):
            total_bonus += self.config.time_bonuses["rush_hour"]
        
        # Night delivery bonus (10 PM - 6 AM)
        if self._is_night_delivery(delivery_time):
            total_bonus += self.config.time_bonuses["night_delivery"]
        
        # Weekend bonus
        if self._is_weekend(delivery_time):
            total_bonus += self.config.time_bonuses["weekend"]
        
        # Holiday bonus (simplified - would need holiday calendar)
        if self._is_holiday(delivery_time):
            total_bonus += self.config.time_bonuses["holiday"]
        
        return base_pay * total_bonus
    
    def _calculate_fairness_compensation(self, driver_id: int, base_pay: float) -> float:
        """Calculate fairness compensation for drivers with low fairness scores"""
        try:
            fairness_result = evaluate_driver_fairness(self.db, driver_id)
            
            if fairness_result.fairness_index < self.config.fairness_compensation["low_fairness_threshold"]:
                compensation_rate = self.config.fairness_compensation["compensation_rate"]
                return base_pay * compensation_rate
        except Exception:
            # If fairness calculation fails, no compensation
            pass
        
        return 0.0
    
    def _calculate_insurance_fee(self, delivery: Delivery) -> float:
        """Calculate insurance fee based on package value"""
        if not delivery.package_value:
            return 0.0
        
        package_value = delivery.package_value
        
        if package_value < self.config.insurance_rates["low_value_threshold"]:
            return 0.0
        elif package_value > self.config.insurance_rates["high_value_threshold"]:
            return package_value * self.config.insurance_rates["high_value_rate"]
        else:
            return package_value * self.config.insurance_rates["standard_rate"]
    
    def _is_rush_hour(self, dt: datetime) -> bool:
        """Check if delivery time is during rush hour"""
        if dt.weekday() >= 5:  # Weekend
            return False
        
        hour = dt.hour
        # Morning rush: 7-9 AM, Evening rush: 5-7 PM
        return (7 <= hour < 9) or (17 <= hour < 19)
    
    def _is_night_delivery(self, dt: datetime) -> bool:
        """Check if delivery is during night hours (10 PM - 6 AM)"""
        hour = dt.hour
        return hour >= 22 or hour < 6
    
    def _is_weekend(self, dt: datetime) -> bool:
        """Check if delivery is on weekend"""
        return dt.weekday() >= 5  # Saturday = 5, Sunday = 6
    
    def _is_holiday(self, dt: datetime) -> bool:
        """Check if delivery is on a holiday (simplified implementation)"""
        # Simplified holiday check - in production, would use proper holiday calendar
        # For now, just check for major holidays
        month, day = dt.month, dt.day
        
        major_holidays = [
            (1, 1),   # New Year's Day
            (7, 4),   # Independence Day
            (12, 25), # Christmas Day
        ]
        
        return (month, day) in major_holidays
    
    def _generate_explanation(
        self,
        base_pay: float,
        distance_pay: float,
        difficulty_bonus: float,
        traffic_bonus: float,
        weather_bonus: float,
        time_bonus: float,
        fairness_compensation: float,
        insurance_fee: float
    ) -> str:
        """Generate human-readable explanation of pay calculation"""
        
        explanations = []
        
        # Base components
        explanations.append(f"Base pay: ${base_pay:.2f}")
        if distance_pay > 0:
            explanations.append(f"Distance pay: ${distance_pay:.2f}")
        
        # Bonuses
        if difficulty_bonus > 0:
            explanations.append(f"Difficulty bonus: ${difficulty_bonus:.2f}")
        if traffic_bonus > 0:
            explanations.append(f"Traffic bonus: ${traffic_bonus:.2f}")
        if weather_bonus > 0:
            explanations.append(f"Weather bonus: ${weather_bonus:.2f}")
        if time_bonus > 0:
            explanations.append(f"Time bonus: ${time_bonus:.2f}")
        if fairness_compensation > 0:
            explanations.append(f"Fairness compensation: ${fairness_compensation:.2f}")
        
        # Deductions
        if insurance_fee > 0:
            explanations.append(f"Insurance fee: -${insurance_fee:.2f}")
        
        return "; ".join(explanations)


# Convenience functions for API usage
def calculate_assignment_pay(
    db: Session,
    assignment_id: int,
    traffic_level: TrafficLevel = TrafficLevel.MODERATE,
    weather_condition: WeatherCondition = WeatherCondition.CLEAR,
    delivery_time: Optional[datetime] = None,
    config: Optional[PayConfiguration] = None
) -> PayBreakdown:
    """Calculate pay for a specific assignment"""
    
    assignment = crud.assignment.get(db, id=assignment_id)
    if not assignment:
        raise ValueError(f"Assignment {assignment_id} not found")
    
    engine = PayEngine(db, config)
    return engine.calculate_pay(assignment, traffic_level, weather_condition, delivery_time)


def update_assignment_pay(
    db: Session,
    assignment_id: int,
    traffic_level: TrafficLevel = TrafficLevel.MODERATE,
    weather_condition: WeatherCondition = WeatherCondition.CLEAR,
    delivery_time: Optional[datetime] = None,
    config: Optional[PayConfiguration] = None
) -> Assignment:
    """Calculate and update pay for an assignment"""
    
    engine = PayEngine(db, config)
    return engine.update_assignment_pay(assignment_id, traffic_level, weather_condition, delivery_time)


def batch_update_assignment_pay(
    db: Session,
    assignment_ids: List[int],
    traffic_level: TrafficLevel = TrafficLevel.MODERATE,
    weather_condition: WeatherCondition = WeatherCondition.CLEAR,
    config: Optional[PayConfiguration] = None
) -> List[Assignment]:
    """Update pay for multiple assignments"""
    
    engine = PayEngine(db, config)
    updated_assignments = []
    
    for assignment_id in assignment_ids:
        try:
            updated_assignment = engine.update_assignment_pay(
                assignment_id, traffic_level, weather_condition
            )
            updated_assignments.append(updated_assignment)
        except Exception as e:
            # Log error but continue with other assignments
            print(f"Error updating pay for assignment {assignment_id}: {e}")
    
    return updated_assignments


def get_pay_summary(
    db: Session,
    driver_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
) -> Dict[str, Any]:
    """Get pay summary for driver(s) over a time period"""
    
    # Get assignments based on filters
    if driver_id:
        assignments = crud.assignment.get_by_driver(db, driver_id=driver_id)
    else:
        assignments = crud.assignment.get_multi(db)
    
    # Filter by date range if provided
    if start_date or end_date:
        filtered_assignments = []
        for assignment in assignments:
            assignment_date = assignment.assigned_at
            if start_date and assignment_date < start_date:
                continue
            if end_date and assignment_date > end_date:
                continue
            filtered_assignments.append(assignment)
        assignments = filtered_assignments
    
    if not assignments:
        return {
            "total_assignments": 0,
            "total_pay": 0.0,
            "average_pay": 0.0
        }
    
    # Calculate summary statistics
    total_pay = sum(a.final_pay for a in assignments if a.final_pay)
    total_base_pay = sum(a.base_pay for a in assignments if a.base_pay)
    total_bonuses = sum(
        (a.difficulty_bonus or 0) + (a.traffic_bonus or 0) + 
        (a.weather_bonus or 0) + (a.fairness_compensation or 0)
        for a in assignments
    )
    
    difficulty_distribution = {}
    for assignment in assignments:
        level = assignment.difficulty_level.value
        if level not in difficulty_distribution:
            difficulty_distribution[level] = {"count": 0, "total_pay": 0.0}
        difficulty_distribution[level]["count"] += 1
        difficulty_distribution[level]["total_pay"] += assignment.final_pay or 0
    
    return {
        "total_assignments": len(assignments),
        "total_pay": round(total_pay, 2),
        "average_pay": round(total_pay / len(assignments), 2),
        "total_base_pay": round(total_base_pay, 2),
        "total_bonuses": round(total_bonuses, 2),
        "difficulty_distribution": difficulty_distribution,
        "date_range": {
            "start": start_date.isoformat() if start_date else None,
            "end": end_date.isoformat() if end_date else None
        }
    }