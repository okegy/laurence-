from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from pydantic import BaseModel

from app import crud
from app.models import user as user_model
from app.api import deps
from app.services.pay_engine import (
    PayEngine,
    PayConfiguration,
    PayBreakdown,
    calculate_assignment_pay,
    update_assignment_pay,
    batch_update_assignment_pay,
    get_pay_summary
)
from app.services.difficulty_engine import TrafficLevel, WeatherCondition

router = APIRouter()


class PayCalculationRequest(BaseModel):
    """Request for pay calculation"""
    assignment_id: int
    traffic_level: Optional[TrafficLevel] = TrafficLevel.MODERATE
    weather_condition: Optional[WeatherCondition] = WeatherCondition.CLEAR
    delivery_time: Optional[datetime] = None
    update_assignment: bool = False


class BatchPayUpdateRequest(BaseModel):
    """Request for batch pay update"""
    assignment_ids: List[int]
    traffic_level: Optional[TrafficLevel] = TrafficLevel.MODERATE
    weather_condition: Optional[WeatherCondition] = WeatherCondition.CLEAR
    config: Optional[PayConfiguration] = None


@router.get("/calculate/{assignment_id}", response_model=PayBreakdown)
def calculate_pay(
    *,
    db: Session = Depends(deps.get_db),
    assignment_id: int,
    traffic_level: Optional[TrafficLevel] = TrafficLevel.MODERATE,
    weather_condition: Optional[WeatherCondition] = WeatherCondition.CLEAR,
    delivery_time: Optional[datetime] = None,
    current_user: user_model.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Calculate pay breakdown for a specific assignment.
    """
    # Check if assignment exists
    assignment = crud.assignment.get(db, id=assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    # Check permissions
    if current_user.role == user_model.UserRole.DRIVER:
        # Drivers can only view their own assignment pay
        driver = crud.driver.get_by_user_id(db, user_id=current_user.id)
        if not driver or assignment.driver_id != driver.id:
            raise HTTPException(status_code=403, detail="Can only view own assignment pay")
    elif current_user.role not in [user_model.UserRole.ADMIN, user_model.UserRole.DISPATCHER]:
        raise HTTPException(status_code=403, detail="Insufficient privileges")
    
    try:
        pay_breakdown = calculate_assignment_pay(
            db, assignment_id, traffic_level, weather_condition, delivery_time
        )
        return pay_breakdown
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/calculate", response_model=PayBreakdown)
def calculate_pay_with_request(
    *,
    db: Session = Depends(deps.get_db),
    request: PayCalculationRequest,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Calculate pay with detailed request parameters.
    Optionally update the assignment with calculated pay.
    """
    assignment = crud.assignment.get(db, id=request.assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    try:
        if request.update_assignment:
            updated_assignment = update_assignment_pay(
                db, request.assignment_id, request.traffic_level, 
                request.weather_condition, request.delivery_time
            )
            # Return the pay breakdown from the updated assignment
            pay_breakdown = calculate_assignment_pay(
                db, request.assignment_id, request.traffic_level,
                request.weather_condition, request.delivery_time
            )
            return pay_breakdown
        else:
            return calculate_assignment_pay(
                db, request.assignment_id, request.traffic_level,
                request.weather_condition, request.delivery_time
            )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/update/{assignment_id}")
def update_assignment_pay_endpoint(
    *,
    db: Session = Depends(deps.get_db),
    assignment_id: int,
    traffic_level: Optional[TrafficLevel] = TrafficLevel.MODERATE,
    weather_condition: Optional[WeatherCondition] = WeatherCondition.CLEAR,
    delivery_time: Optional[datetime] = None,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Update pay calculation for a specific assignment.
    """
    assignment = crud.assignment.get(db, id=assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    try:
        updated_assignment = update_assignment_pay(
            db, assignment_id, traffic_level, weather_condition, delivery_time
        )
        
        return {
            "message": "Assignment pay updated successfully",
            "assignment_id": assignment_id,
            "final_pay": updated_assignment.final_pay,
            "base_pay": updated_assignment.base_pay,
            "difficulty_bonus": updated_assignment.difficulty_bonus,
            "traffic_bonus": updated_assignment.traffic_bonus,
            "weather_bonus": updated_assignment.weather_bonus,
            "fairness_compensation": updated_assignment.fairness_compensation
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/batch-update")
def batch_update_pay(
    *,
    db: Session = Depends(deps.get_db),
    request: BatchPayUpdateRequest,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Update pay calculation for multiple assignments.
    """
    # Validate all assignments exist
    for assignment_id in request.assignment_ids:
        assignment = crud.assignment.get(db, id=assignment_id)
        if not assignment:
            raise HTTPException(status_code=404, detail=f"Assignment {assignment_id} not found")
    
    try:
        updated_assignments = batch_update_assignment_pay(
            db, request.assignment_ids, request.traffic_level, 
            request.weather_condition, request.config
        )
        
        return {
            "message": f"Updated pay for {len(updated_assignments)} assignments",
            "updated_count": len(updated_assignments),
            "failed_count": len(request.assignment_ids) - len(updated_assignments),
            "updated_assignments": [
                {
                    "assignment_id": a.id,
                    "final_pay": a.final_pay,
                    "driver_id": a.driver_id
                }
                for a in updated_assignments
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch update failed: {str(e)}")


@router.get("/summary")
def get_pay_summary_endpoint(
    *,
    db: Session = Depends(deps.get_db),
    driver_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: user_model.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get pay summary for driver(s) over a time period.
    """
    # Check permissions
    if current_user.role == user_model.UserRole.DRIVER:
        # Drivers can only view their own pay summary
        driver = crud.driver.get_by_user_id(db, user_id=current_user.id)
        if not driver:
            raise HTTPException(status_code=404, detail="Driver profile not found")
        driver_id = driver.id
    elif current_user.role not in [user_model.UserRole.ADMIN, user_model.UserRole.DISPATCHER]:
        raise HTTPException(status_code=403, detail="Insufficient privileges")
    
    # Validate driver exists if specified
    if driver_id:
        driver = crud.driver.get(db, id=driver_id)
        if not driver:
            raise HTTPException(status_code=404, detail="Driver not found")
    
    try:
        summary = get_pay_summary(db, driver_id, start_date, end_date)
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate pay summary: {str(e)}")


@router.get("/configuration")
def get_pay_configuration(
    current_user: user_model.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get current pay configuration and rates.
    """
    config = PayConfiguration()
    return {
        "pay_configuration": config.dict(),
        "description": {
            "base_delivery_pay": "Fixed amount paid for each delivery",
            "per_km_rate": "Rate paid per kilometer of delivery distance",
            "difficulty_multipliers": "Multipliers applied based on delivery difficulty level",
            "traffic_bonuses": "Percentage bonuses for traffic conditions",
            "weather_bonuses": "Percentage bonuses for weather conditions",
            "time_bonuses": "Percentage bonuses for time-based factors",
            "fairness_compensation": "Compensation for drivers with low fairness scores",
            "insurance_rates": "Insurance fees based on package value"
        }
    }


@router.get("/driver/{driver_id}/earnings")
def get_driver_earnings(
    *,
    db: Session = Depends(deps.get_db),
    driver_id: int,
    days_back: Optional[int] = 30,
    current_user: user_model.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get detailed earnings breakdown for a specific driver.
    """
    # Check permissions
    if current_user.role == user_model.UserRole.DRIVER:
        # Drivers can only view their own earnings
        driver = crud.driver.get_by_user_id(db, user_id=current_user.id)
        if not driver or driver.id != driver_id:
            raise HTTPException(status_code=403, detail="Can only view own earnings")
    elif current_user.role not in [user_model.UserRole.ADMIN, user_model.UserRole.DISPATCHER]:
        raise HTTPException(status_code=403, detail="Insufficient privileges")
    
    # Check if driver exists
    driver = crud.driver.get(db, id=driver_id)
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    
    # Get recent assignments
    from datetime import timedelta
    start_date = datetime.utcnow() - timedelta(days=days_back)
    assignments = crud.assignment.get_recent_assignments(db, driver_id=driver_id, days=days_back)
    
    if not assignments:
        return {
            "driver_id": driver_id,
            "driver_name": driver.name,
            "period_days": days_back,
            "total_earnings": 0.0,
            "total_assignments": 0,
            "earnings_breakdown": {},
            "daily_earnings": []
        }
    
    # Calculate earnings breakdown
    total_base_pay = sum(a.base_pay or 0 for a in assignments)
    total_difficulty_bonus = sum(a.difficulty_bonus or 0 for a in assignments)
    total_traffic_bonus = sum(a.traffic_bonus or 0 for a in assignments)
    total_weather_bonus = sum(a.weather_bonus or 0 for a in assignments)
    total_fairness_compensation = sum(a.fairness_compensation or 0 for a in assignments)
    total_earnings = sum(a.final_pay or 0 for a in assignments)
    
    # Group by difficulty level
    difficulty_earnings = {}
    for assignment in assignments:
        level = assignment.difficulty_level.value
        if level not in difficulty_earnings:
            difficulty_earnings[level] = {"count": 0, "earnings": 0.0}
        difficulty_earnings[level]["count"] += 1
        difficulty_earnings[level]["earnings"] += assignment.final_pay or 0
    
    # Daily earnings (simplified)
    daily_earnings = {}
    for assignment in assignments:
        date_key = assignment.assigned_at.date().isoformat()
        if date_key not in daily_earnings:
            daily_earnings[date_key] = 0.0
        daily_earnings[date_key] += assignment.final_pay or 0
    
    return {
        "driver_id": driver_id,
        "driver_name": driver.name,
        "period_days": days_back,
        "total_earnings": round(total_earnings, 2),
        "total_assignments": len(assignments),
        "average_per_assignment": round(total_earnings / len(assignments), 2),
        "earnings_breakdown": {
            "base_pay": round(total_base_pay, 2),
            "difficulty_bonus": round(total_difficulty_bonus, 2),
            "traffic_bonus": round(total_traffic_bonus, 2),
            "weather_bonus": round(total_weather_bonus, 2),
            "fairness_compensation": round(total_fairness_compensation, 2)
        },
        "difficulty_earnings": difficulty_earnings,
        "daily_earnings": [
            {"date": date, "earnings": round(earnings, 2)}
            for date, earnings in sorted(daily_earnings.items())
        ]
    }


@router.get("/rates/info")
def get_pay_rates_info(
    current_user: user_model.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get information about pay rates and calculation methods.
    """
    return {
        "base_rates": {
            "base_delivery_pay": "$8.00 per delivery",
            "per_km_rate": "$2.50 per kilometer"
        },
        "difficulty_bonuses": {
            "L1 (Easy)": "No bonus (1.0x multiplier)",
            "L2 (Moderate)": "20% bonus (1.2x multiplier)",
            "L3 (Hard)": "50% bonus (1.5x multiplier)",
            "L4 (Extreme)": "100% bonus (2.0x multiplier)"
        },
        "condition_bonuses": {
            "traffic": {
                "high": "10% of base pay",
                "severe": "20% of base pay"
            },
            "weather": {
                "light_rain": "5% of base pay",
                "heavy_rain": "15% of base pay",
                "snow": "25% of base pay",
                "storm": "30% of base pay"
            },
            "time": {
                "rush_hour": "15% of base pay",
                "night_delivery": "20% of base pay",
                "weekend": "10% of base pay",
                "holiday": "25% of base pay"
            }
        },
        "fairness_compensation": {
            "threshold": "Fairness index below 0.5",
            "rate": "10% of base pay"
        },
        "calculation_formula": "Final Pay = (Base Pay + Distance Pay) × Difficulty Multiplier + Condition Bonuses + Fairness Compensation - Insurance Fees"
    }