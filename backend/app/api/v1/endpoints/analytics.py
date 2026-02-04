"""
Analytics and reporting endpoints - Supabase version
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, Query

from app.core.security import get_current_user, require_dispatcher
from app.db.supabase_client import get_db_client
from app.services.ml_service import MLService

router = APIRouter()

@router.get("/dashboard")
async def get_dashboard_metrics(
    current_user: str = Depends(get_current_user),
):
    """Get key metrics for dashboard"""
    
    db = get_db_client()
    
    # Time ranges
    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Get all deliveries
    all_deliveries = db.get_deliveries(limit=1000)
    pending_deliveries = db.get_deliveries(status='pending', limit=1000)
    active_deliveries = db.get_deliveries(status='in_progress', limit=1000)
    
    # Filter completed today
    completed_today = [
        d for d in all_deliveries 
        if d.get('status') == 'completed' and d.get('delivered_at')
    ]
    today_str = today_start.isoformat()
    completed_today = [
        d for d in completed_today 
        if d.get('delivered_at', '') >= today_str
    ]
    
    # Driver metrics
    all_drivers = db.get_all_drivers(limit=1000)
    available_drivers = [d for d in all_drivers if d.get('is_available', False)]
    
    # Financial metrics
    revenue_today = sum(d.get('total_pay', 0) or 0 for d in completed_today)
    
    week_start = today_start - timedelta(days=7)
    week_str = week_start.isoformat()
    completed_week = [
        d for d in all_deliveries 
        if d.get('status') == 'completed' and d.get('delivered_at', '') >= week_str
    ]
    revenue_week = sum(d.get('total_pay', 0) or 0 for d in completed_week)
    
    # Fairness metrics
    difficulties = [d.get('final_difficulty_score', 1.0) for d in completed_week if d.get('final_difficulty_score')]
    avg_difficulty = sum(difficulties) / len(difficulties) if difficulties else 1.0
    
    # ML model status
    ml_service = MLService(db)
    model_info = ml_service.get_model_info()
    
    return {
        "delivery_metrics": {
            "total": len(all_deliveries),
            "pending": len(pending_deliveries),
            "active": len(active_deliveries),
            "completed_today": len(completed_today)
        },
        "driver_metrics": {
            "total": len(all_drivers),
            "available": len(available_drivers),
            "utilization_rate": (len(all_drivers) - len(available_drivers)) / max(len(all_drivers), 1)
        },
        "financial_metrics": {
            "revenue_today": round(revenue_today, 2),
            "revenue_week": round(revenue_week, 2),
            "avg_delivery_value": round(revenue_week / max(len(completed_week), 1), 2)
        },
        "fairness_metrics": {
            "avg_difficulty": round(avg_difficulty, 2),
            "fairness_score": 0.85  # This would be calculated from actual fairness data
        },
        "ml_model": {
            "status": "active" if model_info["model_available"] else "training",
            "version": model_info["version"],
            "last_training": model_info["last_training"],
            "should_retrain": model_info["should_retrain"]
        }
    }

@router.get("/fairness-report")
async def get_fairness_report(
    days: int = Query(7, description="Number of days to analyze"),
    current_user: str = Depends(require_dispatcher),
):
    """Generate comprehensive fairness report"""
    
    db = get_db_client()
    
    # Time range
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    start_str = start_date.isoformat()
    
    # Get driver performance data
    drivers = db.get_all_drivers(limit=1000)
    driver_reports = []
    
    for driver in drivers:
        # Get deliveries in time range
        driver_deliveries = db.get_driver_deliveries(driver['id'], limit=1000)
        deliveries = [
            d for d in driver_deliveries 
            if d.get('status') == 'completed' and d.get('delivered_at', '') >= start_str
        ]
        
        if deliveries:
            total_deliveries = len(deliveries)
            total_distance = sum(d.get('base_distance', 0) or 0 for d in deliveries)
            total_pay = sum(d.get('total_pay', 0) or 0 for d in deliveries)
            avg_difficulty = sum(d.get('final_difficulty_score', 1.0) for d in deliveries) / total_deliveries
            
            # Calculate fairness metrics
            total_hours = sum(d.get('estimated_duration', 30) for d in deliveries) / 60.0
            pay_per_hour = total_pay / max(total_hours, 1.0)
            
            # Get user info
            user = db.get_user_by_id(driver['user_id'])
            driver_name = user.get('full_name') if user else driver.get('name', f"Driver {driver['id']}")
            
            driver_reports.append({
                "driver_id": driver['id'],
                "driver_name": driver_name,
                "total_deliveries": total_deliveries,
                "total_distance": round(total_distance, 1),
                "total_pay": round(total_pay, 2),
                "avg_difficulty": round(avg_difficulty, 2),
                "pay_per_hour": round(pay_per_hour, 2),
                "workload_score": driver.get('current_workload_score', 0.0)
            })
    
    # Calculate system-wide fairness metrics
    if driver_reports:
        difficulties = [d["avg_difficulty"] for d in driver_reports]
        pay_rates = [d["pay_per_hour"] for d in driver_reports]
        
        avg_difficulty = sum(difficulties) / len(difficulties)
        avg_pay = sum(pay_rates) / len(pay_rates)
        
        difficulty_std = (sum((x - avg_difficulty)**2 for x in difficulties) / len(difficulties))**0.5
        pay_std = (sum((x - avg_pay)**2 for x in pay_rates) / len(pay_rates))**0.5
        
        fairness_score = max(0, 1.0 - (difficulty_std + pay_std) / 2.0)
    else:
        fairness_score = 1.0
        difficulty_std = 0
        pay_std = 0
    
    return {
        "period": {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "days": days
        },
        "overall_fairness": {
            "score": round(fairness_score, 3),
            "difficulty_variance": round(difficulty_std, 3),
            "pay_variance": round(pay_std, 3)
        },
        "driver_performance": driver_reports,
        "recommendations": _generate_fairness_recommendations(driver_reports)
    }

@router.get("/ml-performance")
async def get_ml_performance(
    current_user: str = Depends(require_dispatcher),
):
    """Get ML model performance metrics"""
    
    db = get_db_client()
    ml_service = MLService(db)
    model_info = ml_service.get_model_info()
    
    # Get recent predictions vs actual outcomes
    week_ago = (datetime.utcnow() - timedelta(days=7)).isoformat()
    all_deliveries = db.get_deliveries(limit=1000)
    
    recent_deliveries = [
        d for d in all_deliveries 
        if d.get('status') == 'completed' 
        and d.get('ml_effort_prediction') is not None
        and d.get('delivered_at', '') >= week_ago
    ][:100]
    
    predictions = []
    for delivery in recent_deliveries:
        delivered_at = delivery.get('delivered_at')
        picked_up_at = delivery.get('picked_up_at')
        
        if delivered_at and picked_up_at:
            try:
                if isinstance(delivered_at, str):
                    delivered_dt = datetime.fromisoformat(delivered_at.replace('Z', '+00:00'))
                else:
                    delivered_dt = delivered_at
                    
                if isinstance(picked_up_at, str):
                    picked_dt = datetime.fromisoformat(picked_up_at.replace('Z', '+00:00'))
                else:
                    picked_dt = picked_up_at
                
                actual_duration = (delivered_dt - picked_dt).total_seconds() / 60
                estimated_duration = delivery.get('estimated_duration', 30)
                actual_effort = actual_duration / estimated_duration if estimated_duration > 0 else 1.0
                
                predictions.append({
                    "delivery_id": delivery['id'],
                    "predicted_effort": delivery.get('ml_effort_prediction'),
                    "actual_effort": actual_effort,
                    "confidence": delivery.get('ml_confidence'),
                    "error": abs(delivery.get('ml_effort_prediction', 1.0) - actual_effort)
                })
            except Exception as e:
                continue
    
    # Calculate performance metrics
    if predictions:
        errors = [p["error"] for p in predictions]
        mean_error = sum(errors) / len(errors)
        accuracy = sum(1 for e in errors if e < 0.2) / len(errors)  # Within 20%
    else:
        mean_error = 0
        accuracy = 0
    
    return {
        "model_info": model_info,
        "performance_metrics": {
            "total_predictions": len(predictions),
            "mean_absolute_error": round(mean_error, 3),
            "accuracy_within_20_percent": round(accuracy, 3),
            "should_retrain": model_info["should_retrain"]
        },
        "recent_predictions": predictions[:10]  # Last 10 for display
    }

@router.get("/audit-trail")
async def get_audit_trail(
    action: Optional[str] = None,
    entity_type: Optional[str] = None,
    days: int = Query(7, description="Number of days to look back"),
    limit: int = Query(50, description="Maximum number of records"),
    current_user: str = Depends(require_dispatcher),
):
    """Get audit trail for transparency and compliance"""
    
    db = get_db_client()
    audit_logs = db.get_audit_trail(entity_type, None, action, limit)
    
    # Filter by date
    start_date = datetime.utcnow() - timedelta(days=days)
    start_str = start_date.isoformat()
    
    filtered_logs = [
        log for log in audit_logs 
        if log.get('created_at', '') >= start_str
    ][:limit]
    
    return {
        "total_records": len(filtered_logs),
        "filters": {
            "action": action,
            "entity_type": entity_type,
            "days": days
        },
        "audit_logs": [
            {
                "id": log.get('id'),
                "action": log.get('action'),
                "entity_type": entity_type,
                "entity_id": log.get('delivery_id') or log.get('driver_id'),
                "explanation": log.get('description'),
                "created_at": log.get('created_at'),
                "user_id": log.get('user_id')
            }
            for log in filtered_logs
        ]
    }

@router.post("/retrain-model")
async def retrain_ml_model(
    current_user: str = Depends(require_dispatcher),
):
    """Manually trigger ML model retraining"""
    
    db = get_db_client()
    ml_service = MLService(db)
    result = ml_service.train_model()
    
    return {
        "message": "Model retraining initiated",
        "result": result
    }

def _generate_fairness_recommendations(driver_reports: List[Dict]) -> List[str]:
    """Generate actionable fairness recommendations"""
    
    if not driver_reports:
        return ["No driver data available for recommendations"]
    
    recommendations = []
    
    # Check for workload imbalances
    workloads = [d["workload_score"] for d in driver_reports]
    max_workload = max(workloads)
    min_workload = min(workloads)
    
    if max_workload - min_workload > 2.0:
        recommendations.append(
            f"Significant workload imbalance detected. Consider redistributing assignments."
        )
    
    # Check for pay disparities
    pay_rates = [d["pay_per_hour"] for d in driver_reports]
    avg_pay = sum(pay_rates) / len(pay_rates) if pay_rates else 0
    
    low_pay_drivers = [d for d in driver_reports if d["pay_per_hour"] < avg_pay * 0.8]
    if low_pay_drivers:
        recommendations.append(
            f"{len(low_pay_drivers)} drivers earning significantly below average. Review difficulty assignments."
        )
    
    # Check for difficulty imbalances
    difficulties = [d["avg_difficulty"] for d in driver_reports]
    avg_difficulty = sum(difficulties) / len(difficulties) if difficulties else 0
    
    high_difficulty_drivers = [d for d in driver_reports if d["avg_difficulty"] > avg_difficulty * 1.2]
    if high_difficulty_drivers:
        recommendations.append(
            f"{len(high_difficulty_drivers)} drivers handling disproportionately difficult deliveries."
        )
    
    if not recommendations:
        recommendations.append("Fairness metrics are well-balanced across all drivers.")
    
    return recommendations
