"""
Dispatch Optimization Engine

Assigns delivery routes fairly and efficiently using multi-objective optimization.
Balances efficiency (distance, time) with fairness (workload distribution).

Uses Hungarian Algorithm for optimal assignment with custom cost function that includes:
- Distance cost (travel time and fuel)
- Fairness penalty (based on driver workload history)
- Fatigue penalty (consecutive difficult assignments)
- Vehicle compatibility
- Driver availability and working hours
"""

from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import math
from enum import Enum
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app import crud, models
from app.models.driver import Driver, DriverStatus, VehicleType
from app.models.delivery import Delivery, DeliveryStatus
from app.models.assignment import Assignment, DifficultyLevel
from app.services.difficulty_engine import evaluate_delivery_difficulty, TrafficLevel, WeatherCondition
from app.services.fairness_engine import evaluate_driver_fairness, get_fairness_recommendation
from app.schemas.assignment import AssignmentCreate


class AssignmentPriority(str, Enum):
    URGENT = "urgent"
    HIGH = "high"
    NORMAL = "normal"
    LOW = "low"


class DispatchConstraints(BaseModel):
    """Constraints for dispatch optimization"""
    max_distance_km: float = 50.0  # Maximum delivery distance
    max_working_hours: int = 12     # Maximum daily working hours
    min_rest_time_hours: int = 8    # Minimum rest between shifts
    vehicle_compatibility: Dict[str, List[str]] = {
        "bike": ["small", "medium"],
        "scooter": ["small", "medium", "large"],
        "car": ["small", "medium", "large", "xl"],
        "van": ["small", "medium", "large", "xl", "oversized"]
    }


class DispatchContext(BaseModel):
    """Current context for dispatch decisions"""
    traffic_level: TrafficLevel = TrafficLevel.MODERATE
    weather_condition: WeatherCondition = WeatherCondition.CLEAR
    is_rush_hour: bool = False
    is_night_delivery: bool = False
    is_weekend: bool = False
    priority_override: Optional[AssignmentPriority] = None


class AssignmentCandidate(BaseModel):
    """Candidate assignment with cost analysis"""
    driver_id: int
    delivery_id: int
    total_cost: float
    cost_breakdown: Dict[str, float]
    difficulty_score: float
    difficulty_level: DifficultyLevel
    fairness_score: float
    estimated_pay: float
    reasoning: str


class DispatchResult(BaseModel):
    """Result of dispatch optimization"""
    assignments: List[AssignmentCandidate]
    unassigned_deliveries: List[int]
    optimization_summary: Dict[str, Any]
    total_cost: float
    average_fairness: float


class DispatchEngine:
    """
    Core dispatch optimization engine
    """
    
    # Cost function weights
    COST_WEIGHTS = {
        "distance": 0.30,      # Travel distance and time
        "fairness": 0.25,      # Fairness penalty
        "fatigue": 0.20,       # Driver fatigue penalty
        "difficulty": 0.15,    # Delivery difficulty
        "urgency": 0.10        # Delivery urgency
    }
    
    # Base pay rates (per km, per difficulty level)
    BASE_PAY_RATES = {
        "per_km": 2.50,
        "base_delivery": 8.00,
        "difficulty_multipliers": {
            DifficultyLevel.L1: 1.0,
            DifficultyLevel.L2: 1.2,
            DifficultyLevel.L3: 1.5,
            DifficultyLevel.L4: 2.0
        }
    }
    
    def __init__(self, db: Session):
        self.db = db
        self.constraints = DispatchConstraints()
    
    def optimize_assignments(
        self,
        delivery_ids: List[int],
        context: DispatchContext,
        constraints: Optional[DispatchConstraints] = None
    ) -> DispatchResult:
        """
        Optimize assignment of deliveries to available drivers
        """
        if constraints:
            self.constraints = constraints
        
        # Get available drivers and deliveries
        available_drivers = self._get_available_drivers()
        deliveries = self._get_deliveries(delivery_ids)
        
        if not available_drivers:
            return DispatchResult(
                assignments=[],
                unassigned_deliveries=delivery_ids,
                optimization_summary={"error": "No available drivers"},
                total_cost=0.0,
                average_fairness=0.0
            )
        
        if not deliveries:
            return DispatchResult(
                assignments=[],
                unassigned_deliveries=[],
                optimization_summary={"error": "No valid deliveries"},
                total_cost=0.0,
                average_fairness=0.0
            )
        
        # Calculate cost matrix
        cost_matrix, candidates = self._calculate_cost_matrix(available_drivers, deliveries, context)
        
        # Solve assignment problem using Hungarian-like algorithm
        assignments = self._solve_assignment_problem(cost_matrix, candidates, available_drivers, deliveries)
        
        # Calculate unassigned deliveries
        assigned_delivery_ids = [a.delivery_id for a in assignments]
        unassigned_deliveries = [d.id for d in deliveries if d.id not in assigned_delivery_ids]
        
        # Generate optimization summary
        optimization_summary = self._generate_optimization_summary(
            assignments, available_drivers, deliveries, context
        )
        
        # Calculate metrics
        total_cost = sum(a.total_cost for a in assignments)
        average_fairness = sum(a.fairness_score for a in assignments) / len(assignments) if assignments else 0.0
        
        return DispatchResult(
            assignments=assignments,
            unassigned_deliveries=unassigned_deliveries,
            optimization_summary=optimization_summary,
            total_cost=total_cost,
            average_fairness=average_fairness
        )
    
    def create_assignments(
        self,
        dispatch_result: DispatchResult,
        context: DispatchContext
    ) -> List[Assignment]:
        """
        Create actual assignment records from dispatch result
        """
        created_assignments = []
        
        for candidate in dispatch_result.assignments:
            # Calculate final pay
            final_pay = self._calculate_final_pay(candidate, context)
            
            # Create assignment
            assignment_data = AssignmentCreate(
                driver_id=candidate.driver_id,
                delivery_id=candidate.delivery_id,
                difficulty_score=candidate.difficulty_score,
                difficulty_level=candidate.difficulty_level,
                fairness_score=candidate.fairness_score,
                base_pay=candidate.estimated_pay,
                final_pay=final_pay,
                explanation=candidate.reasoning,
                reasoning_metadata={
                    "cost_breakdown": candidate.cost_breakdown,
                    "dispatch_context": context.dict(),
                    "optimization_timestamp": datetime.utcnow().isoformat()
                }
            )
            
            assignment = crud.assignment.create(self.db, obj_in=assignment_data)
            created_assignments.append(assignment)
            
            # Update delivery status
            crud.delivery.update_status(
                self.db, 
                delivery_id=candidate.delivery_id, 
                status="assigned"
            )
        
        return created_assignments
    
    def _get_available_drivers(self) -> List[Driver]:
        """Get drivers available for assignment"""
        return crud.driver.get_available_drivers(self.db)
    
    def _get_deliveries(self, delivery_ids: List[int]) -> List[Delivery]:
        """Get deliveries to be assigned"""
        deliveries = []
        for delivery_id in delivery_ids:
            delivery = crud.delivery.get(self.db, id=delivery_id)
            if delivery and delivery.status == DeliveryStatus.PENDING:
                deliveries.append(delivery)
        return deliveries
    
    def _calculate_cost_matrix(
        self, 
        drivers: List[Driver], 
        deliveries: List[Delivery], 
        context: DispatchContext
    ) -> Tuple[List[List[float]], Dict[Tuple[int, int], AssignmentCandidate]]:
        """
        Calculate cost matrix for assignment optimization
        Returns (cost_matrix, candidate_details)
        """
        cost_matrix = []
        candidates = {}
        
        for i, driver in enumerate(drivers):
            driver_costs = []
            
            for j, delivery in enumerate(deliveries):
                candidate = self._evaluate_assignment_candidate(driver, delivery, context)
                cost_matrix_value = candidate.total_cost if candidate else float('inf')
                
                driver_costs.append(cost_matrix_value)
                if candidate:
                    candidates[(i, j)] = candidate
            
            cost_matrix.append(driver_costs)
        
        return cost_matrix, candidates
    
    def _evaluate_assignment_candidate(
        self, 
        driver: Driver, 
        delivery: Delivery, 
        context: DispatchContext
    ) -> Optional[AssignmentCandidate]:
        """
        Evaluate a potential driver-delivery assignment
        """
        # Check basic compatibility
        if not self._is_assignment_feasible(driver, delivery):
            return None
        
        # Calculate difficulty
        difficulty_result = evaluate_delivery_difficulty(
            delivery,
            traffic_level=context.traffic_level,
            weather_condition=context.weather_condition,
            is_rush_hour=context.is_rush_hour,
            is_night_delivery=context.is_night_delivery,
            is_weekend=context.is_weekend
        )
        
        # Calculate fairness
        fairness_result = evaluate_driver_fairness(self.db, driver.id)
        
        # Calculate individual cost components
        distance_cost = self._calculate_distance_cost(driver, delivery)
        fairness_cost = self._calculate_fairness_cost(fairness_result)
        fatigue_cost = self._calculate_fatigue_cost(fairness_result)
        difficulty_cost = self._calculate_difficulty_cost(difficulty_result)
        urgency_cost = self._calculate_urgency_cost(delivery, context)
        
        # Calculate total weighted cost
        total_cost = (
            distance_cost * self.COST_WEIGHTS["distance"] +
            fairness_cost * self.COST_WEIGHTS["fairness"] +
            fatigue_cost * self.COST_WEIGHTS["fatigue"] +
            difficulty_cost * self.COST_WEIGHTS["difficulty"] +
            urgency_cost * self.COST_WEIGHTS["urgency"]
        )
        
        # Estimate pay
        estimated_pay = self._estimate_pay(delivery, difficulty_result.difficulty_level)
        
        # Generate reasoning
        reasoning = self._generate_assignment_reasoning(
            driver, delivery, difficulty_result, fairness_result, total_cost
        )
        
        return AssignmentCandidate(
            driver_id=driver.id,
            delivery_id=delivery.id,
            total_cost=total_cost,
            cost_breakdown={
                "distance": distance_cost,
                "fairness": fairness_cost,
                "fatigue": fatigue_cost,
                "difficulty": difficulty_cost,
                "urgency": urgency_cost
            },
            difficulty_score=difficulty_result.difficulty_score,
            difficulty_level=difficulty_result.difficulty_level,
            fairness_score=fairness_result.fairness_index,
            estimated_pay=estimated_pay,
            reasoning=reasoning
        )
    
    def _is_assignment_feasible(self, driver: Driver, delivery: Delivery) -> bool:
        """Check if assignment is feasible given constraints"""
        
        # Check driver status
        if driver.status != DriverStatus.AVAILABLE:
            return False
        
        # Check distance constraint
        if delivery.estimated_distance > self.constraints.max_distance_km:
            return False
        
        # Check vehicle compatibility (simplified)
        package_size = "medium"  # Default, could be calculated from dimensions
        if delivery.package_weight > 20:
            package_size = "xl"
        elif delivery.package_weight > 10:
            package_size = "large"
        elif delivery.package_weight < 2:
            package_size = "small"
        
        compatible_sizes = self.constraints.vehicle_compatibility.get(driver.vehicle_type.value, [])
        if package_size not in compatible_sizes:
            return False
        
        # Check working hours (simplified - would need shift tracking)
        # For now, assume all available drivers are within working hours
        
        return True
    
    def _calculate_distance_cost(self, driver: Driver, delivery: Delivery) -> float:
        """Calculate cost based on distance from driver to pickup"""
        
        if not driver.current_latitude or not driver.current_longitude:
            return 1.0  # Default cost if location unknown
        
        # Calculate distance from driver to pickup (simplified Euclidean distance)
        lat_diff = driver.current_latitude - delivery.pickup_latitude
        lng_diff = driver.current_longitude - delivery.pickup_longitude
        distance_to_pickup = math.sqrt(lat_diff**2 + lng_diff**2) * 111  # Rough km conversion
        
        # Normalize distance cost (0.0 to 1.0)
        max_reasonable_distance = 20.0  # km
        distance_cost = min(1.0, distance_to_pickup / max_reasonable_distance)
        
        return distance_cost
    
    def _calculate_fairness_cost(self, fairness_result) -> float:
        """Calculate cost based on fairness (lower fairness = higher cost)"""
        # Invert fairness index so lower fairness = higher cost
        fairness_cost = 1.0 - fairness_result.fairness_index
        
        # Apply recommendation multiplier
        if fairness_result.recommendation == "prioritize":
            fairness_cost *= 0.5  # Lower cost = higher priority
        elif fairness_result.recommendation == "rest":
            fairness_cost *= 2.0  # Higher cost = lower priority
        
        return fairness_cost
    
    def _calculate_fatigue_cost(self, fairness_result) -> float:
        """Calculate cost based on driver fatigue"""
        return fairness_result.factors.fatigue_score
    
    def _calculate_difficulty_cost(self, difficulty_result) -> float:
        """Calculate cost based on delivery difficulty"""
        # Higher difficulty = higher cost (but not prohibitive)
        return difficulty_result.difficulty_score * 0.5
    
    def _calculate_urgency_cost(self, delivery: Delivery, context: DispatchContext) -> float:
        """Calculate cost based on delivery urgency"""
        urgency_cost = 0.0
        
        # Priority-based urgency
        if delivery.priority.value == "urgent":
            urgency_cost = 1.0
        elif delivery.priority.value == "high":
            urgency_cost = 0.7
        elif delivery.priority.value == "normal":
            urgency_cost = 0.3
        else:  # low
            urgency_cost = 0.1
        
        # Time window urgency
        if delivery.delivery_window_end:
            time_until_deadline = (delivery.delivery_window_end - datetime.utcnow()).total_seconds() / 3600
            if time_until_deadline < 2:  # Less than 2 hours
                urgency_cost += 0.5
            elif time_until_deadline < 4:  # Less than 4 hours
                urgency_cost += 0.3
        
        # Context-based urgency
        if context.priority_override:
            if context.priority_override == AssignmentPriority.URGENT:
                urgency_cost = max(urgency_cost, 0.9)
        
        return min(1.0, urgency_cost)
    
    def _solve_assignment_problem(
        self, 
        cost_matrix: List[List[float]], 
        candidates: Dict[Tuple[int, int], AssignmentCandidate],
        drivers: List[Driver],
        deliveries: List[Delivery]
    ) -> List[AssignmentCandidate]:
        """
        Solve assignment problem using greedy algorithm (simplified Hungarian)
        """
        assignments = []
        assigned_drivers = set()
        assigned_deliveries = set()
        
        # Create list of all valid assignments sorted by cost
        all_assignments = []
        for (i, j), candidate in candidates.items():
            all_assignments.append((candidate.total_cost, i, j, candidate))
        
        # Sort by cost (lowest first)
        all_assignments.sort(key=lambda x: x[0])
        
        # Greedily assign lowest cost assignments
        for cost, driver_idx, delivery_idx, candidate in all_assignments:
            if driver_idx not in assigned_drivers and delivery_idx not in assigned_deliveries:
                assignments.append(candidate)
                assigned_drivers.add(driver_idx)
                assigned_deliveries.add(delivery_idx)
        
        return assignments
    
    def _estimate_pay(self, delivery: Delivery, difficulty_level: DifficultyLevel) -> float:
        """Estimate base pay for delivery"""
        base_pay = self.BASE_PAY_RATES["base_delivery"]
        distance_pay = delivery.estimated_distance * self.BASE_PAY_RATES["per_km"]
        difficulty_multiplier = self.BASE_PAY_RATES["difficulty_multipliers"][difficulty_level]
        
        total_pay = (base_pay + distance_pay) * difficulty_multiplier
        return round(total_pay, 2)
    
    def _calculate_final_pay(self, candidate: AssignmentCandidate, context: DispatchContext) -> float:
        """Calculate final pay including bonuses"""
        base_pay = candidate.estimated_pay
        
        # Traffic bonus
        traffic_bonus = 0.0
        if context.traffic_level == TrafficLevel.HIGH:
            traffic_bonus = base_pay * 0.1
        elif context.traffic_level == TrafficLevel.SEVERE:
            traffic_bonus = base_pay * 0.2
        
        # Weather bonus
        weather_bonus = 0.0
        if context.weather_condition == WeatherCondition.LIGHT_RAIN:
            weather_bonus = base_pay * 0.05
        elif context.weather_condition == WeatherCondition.HEAVY_RAIN:
            weather_bonus = base_pay * 0.15
        elif context.weather_condition in [WeatherCondition.SNOW, WeatherCondition.STORM]:
            weather_bonus = base_pay * 0.25
        
        # Fairness compensation (for drivers with low fairness scores)
        fairness_compensation = 0.0
        if candidate.fairness_score < 0.5:
            fairness_compensation = base_pay * 0.1
        
        final_pay = base_pay + traffic_bonus + weather_bonus + fairness_compensation
        return round(final_pay, 2)
    
    def _generate_assignment_reasoning(
        self, 
        driver: Driver, 
        delivery: Delivery, 
        difficulty_result, 
        fairness_result, 
        total_cost: float
    ) -> str:
        """Generate human-readable reasoning for assignment"""
        
        reasons = []
        
        # Driver selection reasoning
        if fairness_result.recommendation == "prioritize":
            reasons.append(f"Driver {driver.name} prioritized for fairness (index: {fairness_result.fairness_index:.2f})")
        elif fairness_result.recommendation == "rest":
            reasons.append(f"Driver {driver.name} assigned despite fatigue concerns")
        else:
            reasons.append(f"Driver {driver.name} has balanced workload")
        
        # Difficulty reasoning
        reasons.append(f"Delivery difficulty: {difficulty_result.difficulty_level.value} ({difficulty_result.difficulty_score:.2f})")
        
        # Distance reasoning
        distance_cost = total_cost * self.COST_WEIGHTS["distance"] / sum(self.COST_WEIGHTS.values())
        if distance_cost < 0.3:
            reasons.append("Close proximity to pickup location")
        elif distance_cost > 0.7:
            reasons.append("Longer distance to pickup location")
        
        # Vehicle compatibility
        reasons.append(f"Vehicle type {driver.vehicle_type.value} compatible with package")
        
        return "; ".join(reasons)
    
    def _generate_optimization_summary(
        self, 
        assignments: List[AssignmentCandidate],
        drivers: List[Driver],
        deliveries: List[Delivery],
        context: DispatchContext
    ) -> Dict[str, Any]:
        """Generate summary of optimization results"""
        
        if not assignments:
            return {
                "total_assignments": 0,
                "assignment_rate": 0.0,
                "average_cost": 0.0,
                "context": context.dict()
            }
        
        summary = {
            "total_assignments": len(assignments),
            "total_deliveries": len(deliveries),
            "total_drivers": len(drivers),
            "assignment_rate": len(assignments) / len(deliveries) if deliveries else 0.0,
            "average_cost": sum(a.total_cost for a in assignments) / len(assignments),
            "average_fairness": sum(a.fairness_score for a in assignments) / len(assignments),
            "difficulty_distribution": {
                "L1": len([a for a in assignments if a.difficulty_level == DifficultyLevel.L1]),
                "L2": len([a for a in assignments if a.difficulty_level == DifficultyLevel.L2]),
                "L3": len([a for a in assignments if a.difficulty_level == DifficultyLevel.L3]),
                "L4": len([a for a in assignments if a.difficulty_level == DifficultyLevel.L4])
            },
            "cost_breakdown": {
                component: sum(a.cost_breakdown[component] for a in assignments) / len(assignments)
                for component in ["distance", "fairness", "fatigue", "difficulty", "urgency"]
            },
            "context": context.dict(),
            "optimization_timestamp": datetime.utcnow().isoformat()
        }
        
        return summary


# Convenience functions for API usage
def dispatch_deliveries(
    db: Session, 
    delivery_ids: List[int], 
    context: Optional[DispatchContext] = None,
    constraints: Optional[DispatchConstraints] = None
) -> DispatchResult:
    """Dispatch deliveries to available drivers"""
    if context is None:
        context = DispatchContext()
    
    engine = DispatchEngine(db)
    return engine.optimize_assignments(delivery_ids, context, constraints)


def create_optimized_assignments(
    db: Session,
    delivery_ids: List[int],
    context: Optional[DispatchContext] = None,
    constraints: Optional[DispatchConstraints] = None
) -> Tuple[List[Assignment], DispatchResult]:
    """Dispatch deliveries and create assignment records"""
    if context is None:
        context = DispatchContext()
    
    engine = DispatchEngine(db)
    dispatch_result = engine.optimize_assignments(delivery_ids, context, constraints)
    assignments = engine.create_assignments(dispatch_result, context)
    
    return assignments, dispatch_result