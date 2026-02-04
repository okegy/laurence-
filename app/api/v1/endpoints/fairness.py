from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud
from app.models import user as user_model
from app.api import deps
from app.services.fairness_engine import (
    FairnessEngine,
    FairnessResult,
    evaluate_driver_fairness,
    get_fairness_recommendation,
    update_all_driver_metrics
)

router = APIRouter()


@router.get("/{driver_id}", response_model=FairnessResult)
def get_driver_fairness(
    *,
    db: Session = Depends(deps.get_db),
    driver_id: int,
    days_back: Optional[int] = 7,
    current_user: user_model.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get fairness evaluation for a specific driver.
    """
    # Check permissions
    if current_user.role == user_model.UserRole.DRIVER:
        # Drivers can only view their own fairness metrics
        driver = crud.driver.get_by_user_id(db, user_id=current_user.id)
        if not driver or driver.id != driver_id:
            raise HTTPException(status_code=403, detail="Can only view own fairness metrics")
    elif current_user.role not in [user_model.UserRole.ADMIN, user_model.UserRole.DISPATCHER]:
        raise HTTPException(status_code=403, detail="Insufficient privileges")
    
    # Check if driver exists
    driver = crud.driver.get(db, id=driver_id)
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    
    result = evaluate_driver_fairness(db, driver_id, days_back)
    return result


@router.get("/{driver_id}/recommendation")
def get_driver_recommendation(
    *,
    db: Session = Depends(deps.get_db),
    driver_id: int,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Get quick fairness recommendation for assignment decisions.
    """
    driver = crud.driver.get(db, id=driver_id)
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    
    recommendation = get_fairness_recommendation(db, driver_id)
    
    return {
        "driver_id": driver_id,
        "recommendation": recommendation,
        "description": {
            "prioritize": "Driver should be prioritized for next assignments",
            "normal": "Driver can receive assignments normally", 
            "rest": "Driver should be given lighter workload or rest"
        }.get(recommendation, "Unknown recommendation")
    }


@router.get("/", response_model=List[FairnessResult])
def get_all_driver_fairness(
    *,
    db: Session = Depends(deps.get_db),
    days_back: Optional[int] = 7,
    skip: int = 0,
    limit: int = 100,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Get fairness evaluation for all drivers.
    """
    drivers = crud.driver.get_multi(db, skip=skip, limit=limit)
    
    results = []
    for driver in drivers:
        try:
            result = evaluate_driver_fairness(db, driver.id, days_back)
            results.append(result)
        except Exception as e:
            # Log error but continue with other drivers
            print(f"Error calculating fairness for driver {driver.id}: {e}")
    
    return results


@router.get("/team/summary")
def get_team_fairness_summary(
    *,
    db: Session = Depends(deps.get_db),
    days_back: Optional[int] = 7,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Get team-wide fairness summary and statistics.
    """
    engine = FairnessEngine(db)
    summary = engine.get_team_fairness_summary(days_back)
    return summary


@router.post("/update-metrics")
def update_fairness_metrics(
    *,
    db: Session = Depends(deps.get_db),
    days_back: Optional[int] = 7,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Update fairness metrics for all drivers.
    This should be run periodically (e.g., daily) to keep metrics current.
    """
    updated_metrics = update_all_driver_metrics(db, days_back)
    
    return {
        "message": f"Updated fairness metrics for {len(updated_metrics)} drivers",
        "updated_count": len(updated_metrics),
        "period_days": days_back
    }


@router.post("/{driver_id}/update")
def update_driver_fairness_metrics(
    *,
    db: Session = Depends(deps.get_db),
    driver_id: int,
    days_back: Optional[int] = 7,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Update fairness metrics for a specific driver.
    """
    driver = crud.driver.get(db, id=driver_id)
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    
    engine = FairnessEngine(db)
    metric = engine.update_fairness_metrics(driver_id, days_back)
    
    return {
        "message": f"Updated fairness metrics for driver {driver_id}",
        "driver_id": driver_id,
        "fairness_index": metric.fairness_index,
        "period_days": days_back
    }


@router.get("/thresholds/info")
def get_fairness_thresholds(
    current_user: user_model.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get information about fairness thresholds and scoring.
    """
    return {
        "fairness_levels": {
            "excellent": {
                "range": "0.9 - 1.0",
                "description": "Excellent fairness - well-balanced workload"
            },
            "good": {
                "range": "0.7 - 0.9", 
                "description": "Good fairness - minor imbalances"
            },
            "fair": {
                "range": "0.5 - 0.7",
                "description": "Fair treatment - some adjustments needed"
            },
            "poor": {
                "range": "0.3 - 0.5",
                "description": "Poor fairness - significant imbalances"
            },
            "critical": {
                "range": "0.0 - 0.3",
                "description": "Critical unfairness - immediate attention required"
            }
        },
        "workload_levels": {
            "severely_underworked": "< 50% of team average",
            "underworked": "50-80% of team average",
            "balanced": "80-120% of team average", 
            "overworked": "120-150% of team average",
            "severely_overworked": "> 150% of team average"
        },
        "recommendations": {
            "prioritize": "Driver should be prioritized for next assignments",
            "normal": "Driver can receive assignments normally",
            "rest": "Driver should be given lighter workload or rest"
        },
        "factors": {
            "assignments": "Assignment count fairness (30% weight)",
            "difficulty": "Average difficulty fairness (25% weight)",
            "extreme_routes": "L3/L4 route distribution (20% weight)",
            "fatigue": "Consecutive difficult assignment penalty (15% weight)",
            "rest": "Rest period bonus (10% weight)"
        }
    }


@router.get("/drivers/needing-attention")
def get_drivers_needing_attention(
    *,
    db: Session = Depends(deps.get_db),
    days_back: Optional[int] = 7,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Get list of drivers who need attention based on fairness metrics.
    """
    engine = FairnessEngine(db)
    summary = engine.get_team_fairness_summary(days_back)
    
    if "drivers_needing_attention" not in summary:
        return {"drivers": [], "message": "No drivers need attention"}
    
    # Get detailed information for each driver needing attention
    detailed_drivers = []
    for driver_info in summary["drivers_needing_attention"]:
        try:
            driver = crud.driver.get(db, id=driver_info["driver_id"])
            if driver:
                fairness_result = evaluate_driver_fairness(db, driver.id, days_back)
                detailed_drivers.append({
                    "driver_id": driver.id,
                    "driver_name": driver.name,
                    "fairness_index": fairness_result.fairness_index,
                    "workload_level": fairness_result.workload_level,
                    "recommendation": fairness_result.recommendation,
                    "explanation": fairness_result.explanation,
                    "total_assignments": fairness_result.factors.total_assignments,
                    "extreme_route_count": fairness_result.factors.extreme_route_count,
                    "fatigue_score": fairness_result.factors.fatigue_score
                })
        except Exception as e:
            print(f"Error getting details for driver {driver_info['driver_id']}: {e}")
    
    return {
        "drivers": detailed_drivers,
        "count": len(detailed_drivers),
        "period_days": days_back
    }