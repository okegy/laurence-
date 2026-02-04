#!/usr/bin/env python3
"""
OmniFair AI - Demo Runner
Runs the core system without complex dependencies
"""

import json
import time
from datetime import datetime
from dataclasses import dataclass
from typing import List, Dict, Any
import math

print("🚀 Starting OmniFair AI Demo...")
print("=" * 60)

# Mock data structures
@dataclass
class Driver:
    id: int
    name: str
    vehicle_type: str
    current_location_lat: float
    current_location_lng: float
    current_workload_score: float
    total_deliveries: int
    average_rating: float
    is_available: bool = True

@dataclass
class Delivery:
    id: int
    pickup_address: str
    pickup_lat: float
    pickup_lng: float
    delivery_address: str
    delivery_lat: float
    delivery_lng: float
    package_weight: float
    priority: str
    base_distance: float
    status: str = "pending"

class FairnessEngine:
    """Core fairness engine demonstration"""
    
    def __init__(self):
        self.difficulty_weight = 0.7
        self.fairness_weight = 0.3
        self.base_pay_per_mile = 2.50
    
    def calculate_delivery_difficulty(self, delivery: Delivery, traffic_factor: float = 1.0, weather_factor: float = 1.0) -> float:
        """Calculate objective delivery difficulty score"""
        
        # Base difficulty from distance and package characteristics
        base_difficulty = 1.0
        
        # Distance factor (longer = harder)
        distance_factor = min(delivery.base_distance / 5.0, 2.0)  # 5 miles = average
        base_difficulty *= (0.8 + 0.4 * distance_factor)
        
        # Package weight factor
        weight_factor = min(delivery.package_weight / 10.0, 1.5)  # 10 lbs = average
        base_difficulty *= (0.9 + 0.2 * weight_factor)
        
        # Priority factor
        priority_multipliers = {
            "low": 0.8,
            "normal": 1.0,
            "high": 1.3,
            "urgent": 1.6
        }
        base_difficulty *= priority_multipliers.get(delivery.priority, 1.0)
        
        # External factors
        base_difficulty *= traffic_factor
        base_difficulty *= weather_factor
        
        # Cap at reasonable limits
        return min(max(base_difficulty, 0.3), 3.0)
    
    def get_driver_fairness_metrics(self, driver: Driver) -> Dict:
        """Calculate fairness metrics for a driver"""
        
        # Simulate fairness calculation
        workload_score = driver.current_workload_score
        difficulty_average = 1.0 + (workload_score / 10.0)  # Simulate based on workload
        
        # Calculate fairness adjustment
        system_avg_difficulty = 1.2  # System average
        difficulty_deviation = (difficulty_average - system_avg_difficulty) / system_avg_difficulty
        fairness_adjustment = -difficulty_deviation * 0.5
        
        explanation = self._generate_fairness_explanation(
            difficulty_average, driver.total_deliveries, fairness_adjustment
        )
        
        return {
            "workload_score": workload_score,
            "difficulty_average": difficulty_average,
            "fairness_adjustment": fairness_adjustment,
            "explanation": explanation
        }
    
    def assign_delivery_fairly(self, delivery: Delivery, available_drivers: List[Driver]) -> Dict:
        """Assign delivery using fairness-aware optimization"""
        
        if not available_drivers:
            raise ValueError("No available drivers for assignment")
        
        # Calculate delivery difficulty
        traffic_factor = 1.2  # Simulate moderate traffic
        weather_factor = 1.1  # Simulate mild weather
        difficulty = self.calculate_delivery_difficulty(delivery, traffic_factor, weather_factor)
        
        # Evaluate each driver
        driver_scores = []
        for driver in available_drivers:
            fairness_metrics = self.get_driver_fairness_metrics(driver)
            
            # Calculate distance to pickup
            distance_to_pickup = self._calculate_distance(
                driver.current_location_lat,
                driver.current_location_lng,
                delivery.pickup_lat,
                delivery.pickup_lng
            )
            
            # Efficiency score (closer = better)
            efficiency_score = max(0, 1.0 - distance_to_pickup / 10.0)
            
            # Fairness score (less loaded drivers get higher scores)
            max_workload = max(d.current_workload_score for d in available_drivers)
            if max_workload > 0:
                fairness_score = 1.0 - (driver.current_workload_score / max_workload)
            else:
                fairness_score = 1.0
            
            # Apply fairness adjustment
            fairness_score += fairness_metrics["fairness_adjustment"]
            
            # Combined score
            combined_score = (
                self.difficulty_weight * efficiency_score +
                self.fairness_weight * fairness_score
            )
            
            # Calculate pay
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
        
        return {
            "driver_id": best_driver.id,
            "driver_name": best_driver.name,
            "delivery_id": delivery.id,
            "fairness_score": best_assignment['fairness_score'],
            "pay_amount": best_assignment['pay'],
            "explanation": explanation,
            "difficulty": difficulty,
            "traffic_factor": traffic_factor,
            "weather_factor": weather_factor,
            "alternatives": [
                {
                    'driver_name': score['driver'].name,
                    'score': score['score'],
                    'distance': f"{score['distance']:.1f} mi"
                }
                for score in driver_scores[1:3]  # Top 2 alternatives
            ]
        }
    
    def calculate_fair_pay(self, delivery: Delivery, driver: Driver, difficulty: float, fairness_metrics: Dict) -> float:
        """Calculate fair pay considering difficulty and fairness adjustments"""
        
        # Base pay calculation
        base_pay = delivery.base_distance * self.base_pay_per_mile
        
        # Difficulty bonus
        difficulty_bonus = base_pay * (difficulty - 1.0) * 0.5
        difficulty_bonus = max(0, min(difficulty_bonus, base_pay))
        
        # Fairness adjustment
        fairness_adjustment = base_pay * fairness_metrics["fairness_adjustment"] * 0.2
        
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
    
    def _generate_fairness_explanation(self, avg_difficulty: float, recent_assignments: int, fairness_adjustment: float) -> str:
        """Generate human-readable fairness explanation"""
        
        if fairness_adjustment > 0.1:
            return f"Driver has handled {recent_assignments} challenging deliveries (avg difficulty: {avg_difficulty:.1f}). Deserves easier assignments."
        elif fairness_adjustment < -0.1:
            return f"Driver has had relatively easier assignments recently. Can handle more challenging deliveries."
        else:
            return f"Driver workload is well-balanced with {recent_assignments} recent deliveries."
    
    def _generate_assignment_explanation(self, assignment: Dict, difficulty: float, num_drivers: int) -> str:
        """Generate human-readable assignment explanation"""
        
        driver = assignment['driver']
        fairness_score = assignment['fairness_score']
        distance = assignment['distance']
        
        explanation = f"Assigned to {driver.name} "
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

def create_sample_data():
    """Create sample drivers and deliveries"""
    
    # Sample drivers
    drivers = [
        Driver(1, "John Smith", "car", 40.7128, -74.0060, 2.5, 45, 4.8),
        Driver(2, "Sarah Johnson", "bike", 40.7589, -73.9851, 1.2, 32, 4.9),
        Driver(3, "Mike Wilson", "truck", 40.6892, -74.0445, 3.8, 67, 4.7),
        Driver(4, "Lisa Chen", "car", 40.7505, -73.9934, 0.8, 28, 5.0),
        Driver(5, "David Brown", "bike", 40.7282, -73.9942, 4.2, 89, 4.6),
    ]
    
    # Sample deliveries
    deliveries = [
        Delivery(1, "123 Main St, NYC", 40.7128, -74.0060, "456 Broadway, NYC", 40.7589, -73.9851, 2.5, "normal", 3.2),
        Delivery(2, "789 5th Ave, NYC", 40.7614, -73.9776, "321 Wall St, NYC", 40.7074, -74.0113, 1.0, "high", 4.1),
        Delivery(3, "555 Central Park West, NYC", 40.7829, -73.9654, "888 Brooklyn Bridge, Brooklyn", 40.6892, -73.9442, 5.0, "urgent", 6.8),
        Delivery(4, "111 Times Square, NYC", 40.7580, -73.9855, "222 East Village, NYC", 40.7282, -73.9942, 1.5, "normal", 2.1),
        Delivery(5, "333 Upper West Side, NYC", 40.7831, -73.9712, "444 Lower East Side, NYC", 40.7189, -73.9890, 3.2, "low", 5.4),
    ]
    
    return drivers, deliveries

def run_fairness_demo():
    """Run the fairness engine demonstration"""
    
    print("🧠 Initializing OmniFair AI Fairness Engine...")
    fairness_engine = FairnessEngine()
    
    print("📊 Creating sample data...")
    drivers, deliveries = create_sample_data()
    
    print(f"✅ Loaded {len(drivers)} drivers and {len(deliveries)} deliveries")
    print()
    
    # Display drivers
    print("👥 Available Drivers:")
    print("-" * 80)
    for driver in drivers:
        print(f"  {driver.id}. {driver.name:<15} | {driver.vehicle_type:<6} | Workload: {driver.current_workload_score:.1f} | Rating: ★{driver.average_rating}")
    print()
    
    # Process each delivery
    for i, delivery in enumerate(deliveries, 1):
        print(f"📦 Processing Delivery #{delivery.id}")
        print(f"   Route: {delivery.pickup_address} → {delivery.delivery_address}")
        print(f"   Distance: {delivery.base_distance:.1f} mi | Weight: {delivery.package_weight} lbs | Priority: {delivery.priority.upper()}")
        
        try:
            # Assign delivery using fairness engine
            result = fairness_engine.assign_delivery_fairly(delivery, drivers)
            
            print(f"   🎯 ASSIGNMENT RESULT:")
            print(f"      ✅ Assigned to: {result['driver_name']}")
            print(f"      💰 Pay: ${result['pay_amount']:.2f}")
            print(f"      ⚖️  Fairness Score: {result['fairness_score']:.2f}")
            print(f"      🔧 Difficulty: L{math.ceil(result['difficulty'] * 4)} ({result['difficulty']:.2f})")
            print(f"      🚦 Traffic Factor: {result['traffic_factor']:.1f}x")
            print(f"      🌤️  Weather Factor: {result['weather_factor']:.1f}x")
            print(f"      💡 Explanation: {result['explanation']}")
            
            if result['alternatives']:
                print(f"      🔄 Alternatives considered:")
                for alt in result['alternatives']:
                    print(f"         - {alt['driver_name']} (score: {alt['score']:.2f}, {alt['distance']})")
            
            # Update driver workload
            assigned_driver = next(d for d in drivers if d.id == result['driver_id'])
            assigned_driver.current_workload_score += result['difficulty']
            assigned_driver.total_deliveries += 1
            
            print()
            
        except Exception as e:
            print(f"   ❌ Assignment failed: {e}")
            print()
        
        # Small delay for readability
        time.sleep(1)
    
    print("📈 Final Driver Workload Summary:")
    print("-" * 80)
    for driver in drivers:
        fairness_metrics = fairness_engine.get_driver_fairness_metrics(driver)
        print(f"  {driver.name:<15} | Workload: {driver.current_workload_score:.1f} | {fairness_metrics['explanation']}")
    
    print()
    print("🎉 OmniFair AI Demo Complete!")
    print()
    print("✨ Key Features Demonstrated:")
    print("   ✅ Fairness-first optimization (balances efficiency with equity)")
    print("   ✅ Historical workload tracking (remembers past assignments)")
    print("   ✅ Explainable decisions (human-readable reasoning)")
    print("   ✅ Real-time difficulty calculation (traffic, weather, package factors)")
    print("   ✅ Transparent pay calculation (fair compensation)")
    print("   ✅ Multi-objective assignment (proximity + fairness)")
    print()
    print("🏆 'Efficiency without fairness is not intelligence' - ACHIEVED!")

if __name__ == "__main__":
    try:
        run_fairness_demo()
    except KeyboardInterrupt:
        print("\n\n👋 Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()