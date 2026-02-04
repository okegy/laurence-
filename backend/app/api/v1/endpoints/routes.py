"""
Route optimization and management endpoints - Supabase version
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.security import get_current_user, require_dispatcher
from app.db.supabase_client import get_db_client
from app.schemas.route import RouteCreate, RouteResponse, RouteOptimization
from app.services.fairness_engine import FairnessEngine

router = APIRouter()

@router.post("/optimize", response_model=List[RouteResponse])
async def optimize_routes(
    optimization_request: RouteOptimization,
    current_user: str = Depends(require_dispatcher),
):
    """Optimize routes for multiple deliveries using fairness-aware algorithm"""
    
    db = get_db_client()
    
    # Get pending deliveries
    if optimization_request.delivery_ids:
        deliveries = [db.get_delivery_by_id(did) for did in optimization_request.delivery_ids]
        deliveries = [d for d in deliveries if d and d.get('status') == 'pending']
    else:
        deliveries = db.get_deliveries(status='pending', limit=50)
    
    if not deliveries:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No pending deliveries found"
        )
    
    # Get available drivers
    available_drivers = db.get_all_drivers(available_only=True)
    
    if not available_drivers:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No available drivers found"
        )
    
    # Use fairness engine for route optimization
    fairness_engine = FairnessEngine(db)
    optimized_routes = []
    
    # Group deliveries by geographic clusters (simplified clustering)
    delivery_clusters = _cluster_deliveries(deliveries, len(available_drivers))
    
    for i, (driver, delivery_cluster) in enumerate(zip(available_drivers, delivery_clusters)):
        if not delivery_cluster:
            continue
        
        # Calculate route metrics
        total_distance = sum(d.get('base_distance', 0) or 0 for d in delivery_cluster)
        total_difficulty = sum(d.get('final_difficulty_score', 1.0) for d in delivery_cluster)
        average_difficulty = total_difficulty / len(delivery_cluster) if delivery_cluster else 0
        
        # Calculate workload and fairness scores
        workload_score = total_difficulty
        driver_metrics = fairness_engine.get_driver_fairness_metrics(driver)
        fairness_score = 1.0 - abs(driver_metrics.fairness_adjustment)
        
        # Calculate pay
        total_base_pay = sum(d.get('base_pay', 0) or 0 for d in delivery_cluster)
        total_bonuses = 0
        
        for delivery in delivery_cluster:
            # Calculate fair pay for each delivery
            fair_pay = fairness_engine.calculate_fair_pay(
                delivery, driver, delivery.get('final_difficulty_score', 1.0), driver_metrics
            )
            
            # Update delivery
            db.update_delivery(delivery['id'], {
                "total_pay": fair_pay,
                "driver_id": driver['id'],
                "status": "assigned"
            })
            
            total_bonuses += (fair_pay - (delivery.get('base_pay', 0) or 0))
        
        # Update driver workload
        new_workload = driver.get('current_workload_score', 0) + workload_score
        db.update_driver(driver['id'], {
            "current_workload_score": new_workload
        })
        
        # Generate explanation
        assignment_explanation = _generate_route_explanation(
            driver, delivery_cluster, average_difficulty, fairness_score
        )
        
        fairness_justification = _generate_fairness_justification(
            driver_metrics, workload_score, len(available_drivers)
        )
        
        # Create route response (routes table may not exist, so return simplified response)
        optimized_routes.append({
            "id": i + 1,
            "driver_id": driver['id'],
            "name": f"Route {chr(65 + i)} - {driver.get('name', 'Driver')}",
            "status": "planned",
            "total_deliveries": len(delivery_cluster),
            "total_distance": total_distance,
            "average_difficulty": average_difficulty,
            "workload_score": workload_score,
            "fairness_score": fairness_score,
            "total_base_pay": total_base_pay,
            "total_bonuses": total_bonuses,
            "total_pay": total_base_pay + total_bonuses,
            "assignment_explanation": assignment_explanation,
            "fairness_justification": fairness_justification,
            "optimization_algorithm": "fairness_aware_clustering"
        })
    
    return optimized_routes

@router.get("/", response_model=List[RouteResponse])
async def list_routes(
    status: Optional[str] = None,
    driver_id: Optional[int] = None,
    limit: int = 50,
    offset: int = 0,
    current_user: str = Depends(get_current_user),
):
    """List routes with optional filtering"""
    
    # Routes are created on-the-fly from assignments
    # For now, return empty list or get from assignments
    return []

@router.get("/{route_id}", response_model=RouteResponse)
async def get_route(
    route_id: int,
    current_user: str = Depends(get_current_user),
):
    """Get route by ID with deliveries"""
    
    # Routes are derived from assignments
    # Return simplified route info
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Route detail endpoint not yet implemented with Supabase"
    )

@router.get("/{route_id}/explanation")
async def get_route_explanation(
    route_id: int,
    current_user: str = Depends(get_current_user),
):
    """Get detailed explanation for route optimization"""
    
    db = get_db_client()
    
    # Get deliveries for this route
    deliveries = db.get_deliveries(limit=100)  # Simplified
    
    return {
        "route_id": route_id,
        "message": "Route explanations are generated during optimization",
        "deliveries_count": len(deliveries)
    }

def _cluster_deliveries(deliveries: List[dict], num_clusters: int) -> List[List[dict]]:
    """Simple geographic clustering of deliveries"""
    
    if not deliveries:
        return [[] for _ in range(num_clusters)]
    
    # Simple k-means-like clustering based on delivery locations
    # Initialize clusters
    clusters = [[] for _ in range(num_clusters)]
    
    # Assign deliveries to clusters (simplified - round-robin by distance)
    sorted_deliveries = sorted(
        deliveries, 
        key=lambda d: (d.get('delivery_lat', 0) or d.get('delivery_latitude', 0), 
                      d.get('delivery_lng', 0) or d.get('delivery_longitude', 0))
    )
    
    for i, delivery in enumerate(sorted_deliveries):
        cluster_index = i % num_clusters
        clusters[cluster_index].append(delivery)
    
    return clusters

def _generate_route_explanation(
    driver: dict, 
    deliveries: List[dict], 
    avg_difficulty: float, 
    fairness_score: float
) -> str:
    """Generate human-readable route explanation"""
    
    driver_name = driver.get('name', f"Driver {driver['id']}")
    explanation = f"Route assigned to {driver_name} with {len(deliveries)} deliveries. "
    
    if avg_difficulty > 1.3:
        explanation += f"Above-average difficulty ({avg_difficulty:.1f}) "
    elif avg_difficulty < 0.8:
        explanation += f"Below-average difficulty ({avg_difficulty:.1f}) "
    else:
        explanation += f"Average difficulty ({avg_difficulty:.1f}) "
    
    explanation += f"with fairness score of {fairness_score:.2f}. "
    
    if fairness_score > 0.8:
        explanation += "This assignment balances workload fairly across drivers."
    else:
        explanation += "Assignment considers driver's recent workload history."
    
    return explanation

def _generate_fairness_justification(
    driver_metrics, 
    workload_score: float, 
    total_drivers: int
) -> str:
    """Generate fairness justification"""
    
    justification = f"Driver workload analysis: {driver_metrics.explanation} "
    
    if driver_metrics.fairness_adjustment > 0.1:
        justification += f"Given recent challenging assignments, this route provides appropriate balance. "
    elif driver_metrics.fairness_adjustment < -0.1:
        justification += f"Driver can handle additional challenging deliveries based on recent history. "
    
    justification += f"Workload distributed among {total_drivers} available drivers for optimal fairness."
    
    return justification
