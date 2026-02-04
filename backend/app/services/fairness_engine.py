"""
Core fairness engine for delivery assignment and pay calculation
This is the heart of OmniFair AI - where fairness meets efficiency
Updated to use Supabase
"""

import logging
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import math

from app.core.config import settings
from app.db.supabase_client import SupabaseClient

logger = logging.getLogger(__name__)

@dataclass
class FairnessMetrics:
    """Fairness metrics for a driver or assignment"""
    workload_score: float
    difficulty_average: float
    pay_per_hour: float
    recent_assignments: int
    fairness_adjustment: float
    explanation: str

@dataclass
class AssignmentResult:
    """Result of fairness-aware assignment"""
    driver_id: int
    delivery_id: int
    fairness_score: float
    pay_amount: float
    explanation: str
    alternative_options: List[Dict]

class FairnessEngine:
    """
    Core fairness engine that assigns deliveries and calculates pay
    following the principle: Efficiency without fairness is not intelligence
    """
    
    def __init__(self, db: SupabaseClient):
        self.db = db
        self.max_imbalance = settings.MAX_WORKLOAD_IMBALANCE
        self.difficulty_weight = settings.DIFFICULTY_WEIGHT
        self.fairness_weight = settings.FAIRNESS_WEIGHT
    
    def calculate_delivery_difficulty(
        self, 
        delivery: Dict,
        traffic_factor: float = 1.0,
        weather_factor: float = 1.0
    ) -> float:
        """
        Calculate objective delivery difficulty score
        1.0 = average difficulty, >1.0 = harder, <1.0 = easier
        """
        
        # Base difficulty from distance and package characteristics
        base_difficulty = 1.0
        
        # Distance factor (longer = harder)
        base_distance = delivery.get('base_distance') or delivery.get('estimated_distance', 5.0)
        if base_distance:
            distance_factor = min(base_distance / 5.0, 2.0)  # 5 miles = average
            base_difficulty *= (0.8 + 0.4 * distance_factor)
        
        # Package weight factor
        package_weight = delivery.get('package_weight', 1.0)
        if package_weight:
            weight_factor = min(package_weight / 10.0, 1.5)  # 10 lbs = average
            base_difficulty *= (0.9 + 0.2 * weight_factor)
        
        # Priority factor
        priority_multipliers = {
            "low": 0.8,
            "normal": 1.0,
            "high": 1.3,
            "urgent": 1.6
        }
        priority = delivery.get('priority', 'normal')
        base_difficulty *= priority_multipliers.get(priority, 1.0)
        
        # External factors
        base_difficulty *= traffic_factor
        base_difficulty *= weather_factor
        
        # Cap at reasonable limits
        return min(max(base_difficulty, 0.3), 3.0)
    
    def get_driver_fairness_metrics(self, driver: Dict) -> FairnessMetrics:
        """Calculate comprehensive fairness metrics for a driver"""
        
        driver_id = driver['id']
        
        # Get recent deliveries for workload calculation
        recent_deliveries = self.db.get_driver_deliveries(
            driver_id, 
            status=['completed', 'in_progress'],
            limit=50
        )
        
        if not recent_deliveries:
            return FairnessMetrics(
                workload_score=0.0,
                difficulty_average=1.0,
                pay_per_hour=0.0,
                recent_assignments=0,
                fairness_adjustment=0.0,
                explanation="New driver - no history available"
            )
        
        # Calculate metrics
        total_difficulty = sum(d.get('final_difficulty_score', 1.0) for d in recent_deliveries)
        avg_difficulty = total_difficulty / len(recent_deliveries)
        
        total_pay = sum(d.get('total_pay', 0.0) for d in recent_deliveries)
        total_hours = sum(d.get('estimated_duration', 30) for d in recent_deliveries) / 60.0
        pay_per_hour = total_pay / max(total_hours, 1.0)
        
        # Workload score combines difficulty and volume
        workload_score = driver.get('current_workload_score', 0.0)
        
        # Calculate fairness adjustment needed
        # Compare to system averages
        system_avg_difficulty = 1.0  # This would be calculated from all drivers
        system_avg_pay_per_hour = 25.0  # This would be calculated from all drivers
        
        difficulty_deviation = (avg_difficulty - system_avg_difficulty) / system_avg_difficulty
        pay_deviation = (pay_per_hour - system_avg_pay_per_hour) / system_avg_pay_per_hour
        
        # Fairness adjustment: positive means driver deserves easier/better assignments
        fairness_adjustment = -(difficulty_deviation * 0.5 + pay_deviation * 0.3)
        
        explanation = self._generate_fairness_explanation(
            avg_difficulty, pay_per_hour, len(recent_deliveries), fairness_adjustment
        )
        
        return FairnessMetrics(
            workload_score=workload_score,
            difficulty_average=avg_difficulty,
            pay_per_hour=pay_per_hour,
            recent_assignments=len(recent_deliveries),
            fairness_adjustment=fairness_adjustment,
            explanation=explanation
        )
    
    def assign_delivery_fairly(
        self, 
        delivery: Dict,
        available_drivers: List[Dict],
        traffic_factor: float = 1.0,
        weather_factor: float = 1.0
    ) -> AssignmentResult:
        """
        Assign delivery to the most appropriate driver using fairness-aware optimization
        """
        
        if not available_drivers:
            raise ValueError("No available drivers for assignment")
        
        # Calculate delivery difficulty
        difficulty = self.calculate_delivery_difficulty(delivery, traffic_factor, weather_factor)
        
        # Evaluate each driver
        driver_scores = []
        for driver in available_drivers:
            fairness_metrics = self.get_driver_fairness_metrics(driver)
            
            # Calculate assignment score (higher = better choice)
            # Balance efficiency (distance) with fairness (workload balance)
            
            # Efficiency score (closer = better)
            distance_to_pickup = self._calculate_distance(
                driver.get('current_location_lat') or driver.get('current_latitude', 0),
                driver.get('current_location_lng') or driver.get('current_longitude', 0),
                delivery.get('pickup_lat') or delivery.get('pickup_latitude', 0),
                delivery.get('pickup_lng') or delivery.get('pickup_longitude', 0)
            )
            efficiency_score = max(0, 1.0 - distance_to_pickup / 10.0)  # 10 miles = 0 score
            
            # Fairness score (less loaded drivers get higher scores)
            max_workload = max(d.get('current_workload_score', 0) for d in available_drivers)
            if max_workload > 0:
                fairness_score = 1.0 - (driver.get('current_workload_score', 0) / max_workload)
            else:
                fairness_score = 1.0
            
            # Apply fairness adjustment
            fairness_score += fairness_metrics.fairness_adjustment
            
            # Combined score
            combined_score = (
                self.difficulty_weight * efficiency_score +
                self.fairness_weight * fairness_score
            )
            
            # Calculate pay for this assignment
            pay = self.calculate_fair_pay(delivery, driver, difficulty, fairness_metrics)
            
            driver_scores.append({
                'driver': driver,
                'score': combined_score,
                'efficiency_score': efficiency_score,
                'fairness_score': fairness_score,
                'pay': pay,
                'distance': distance_to_pickup,
                'fairness_metrics': fairness_metrics
            })
        
        # Sort by score (highest first)
        driver_scores.sort(key=lambda x: x['score'], reverse=True)
        
        # Select best driver
        best_assignment = driver_scores[0]
        best_driver = best_assignment['driver']
        
        # Generate explanation
        explanation = self._generate_assignment_explanation(
            best_assignment, difficulty, len(available_drivers)
        )
        
        # Prepare alternative options for transparency
        alternatives = [
            {
                'driver_id': score['driver']['id'],
                'score': score['score'],
                'reason': f"Distance: {score['distance']:.1f}mi, Fairness: {score['fairness_score']:.2f}"
            }
            for score in driver_scores[1:3]  # Top 2 alternatives
        ]
        
        return AssignmentResult(
            driver_id=best_driver['id'],
            delivery_id=delivery['id'],
            fairness_score=best_assignment['fairness_score'],
            pay_amount=best_assignment['pay'],
            explanation=explanation,
            alternative_options=alternatives
        )
    
    def calculate_fair_pay(
        self,
        delivery: Dict,
        driver: Dict,
        difficulty: float,
        fairness_metrics: FairnessMetrics
    ) -> float:
        """Calculate fair pay considering difficulty and fairness adjustments"""
        
        # Base pay calculation
        base_distance = delivery.get('base_distance') or delivery.get('estimated_distance', 5.0)
        base_pay = base_distance * settings.BASE_PAY_PER_MILE
        
        # Difficulty bonus
        difficulty_bonus = base_pay * (difficulty - 1.0) * 0.5
        difficulty_bonus = max(0, min(difficulty_bonus, base_pay))  # Cap at 100% of base
        
        # Fairness adjustment
        fairness_adjustment = base_pay * fairness_metrics.fairness_adjustment * 0.2
        
        # Total pay
        total_pay = base_pay + difficulty_bonus + fairness_adjustment
        
        # Ensure minimum pay
        minimum_pay = 5.0
        total_pay = max(total_pay, minimum_pay)
        
        return round(total_pay, 2)
    
    def _calculate_distance(self, lat1: float, lng1: float, lat2: float, lng2: float) -> float:
        """Calculate distance between two points using Haversine formula"""
        # Convert to radians
        lat1, lng1, lat2, lng2 = map(math.radians, [lat1, lng1, lat2, lng2])
        
        # Haversine formula
        dlat = lat2 - lat1
        dlng = lng2 - lng1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        # Earth radius in miles
        r = 3956
        
        return c * r
    
    def _generate_fairness_explanation(
        self, 
        avg_difficulty: float, 
        pay_per_hour: float, 
        recent_assignments: int,
        fairness_adjustment: float
    ) -> str:
        """Generate human-readable fairness explanation"""
        
        if fairness_adjustment > 0.1:
            return f"Driver has handled {recent_assignments} challenging deliveries (avg difficulty: {avg_difficulty:.1f}). Deserves easier assignments."
        elif fairness_adjustment < -0.1:
            return f"Driver has had relatively easier assignments recently. Can handle more challenging deliveries."
        else:
            return f"Driver workload is well-balanced with {recent_assignments} recent deliveries."
    
    def _generate_assignment_explanation(
        self, 
        assignment: Dict, 
        difficulty: float, 
        num_drivers: int
    ) -> str:
        """Generate human-readable assignment explanation"""
        
        driver = assignment['driver']
        fairness_score = assignment['fairness_score']
        distance = assignment['distance']
        
        driver_name = driver.get('name', f"Driver {driver['id']}")
        
        explanation = f"Assigned to {driver_name} "
        explanation += f"(distance: {distance:.1f}mi, fairness score: {fairness_score:.2f}). "
        
        if fairness_score > 0.7:
            explanation += "This driver has been handling fewer difficult deliveries recently."
        elif distance < 2.0:
            explanation += "Closest available driver with balanced workload."
        else:
            explanation += f"Best balance of proximity and fairness among {num_drivers} available drivers."
        
        if difficulty > 1.5:
            explanation += f" Delivery difficulty: {difficulty:.1f} (above average)."
        
        return explanation