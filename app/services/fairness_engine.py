"""
Fairness Memory Engine

Tracks and evaluates driver workload history to ensure fair distribution of deliveries.
Mimics how humans remember and balance workload over time.

Key metrics:
- Average difficulty over last 7 days
- Extreme route count (L3 + L4 deliveries)
- Fatigue score based on consecutive difficult assignments
- Overall fairness index (0.0 = unfair, 1.0 = perfectly fair)
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app import crud
from app.models.assignment import Assignment, DifficultyLevel
from app.models.driver import Driver
from app.models.fairness_metric import FairnessMetric
from app.schemas.fairness_metric import FairnessMetricCreate


class FairnessFactors(BaseModel):
    """Current fairness state for a driver"""
    driver_id: int
    
    # Workload metrics (last 7 days)
    total_assignments: int = 0
    total_distance: float = 0.0
    total_duration: int = 0  # minutes
    total_earnings: float = 0.0
    
    # Difficulty distribution
    l1_count: int = 0  # Easy
    l2_count: int = 0  # Moderate  
    l3_count: int = 0  # Hard
    l4_count: int = 0  # Extreme
    
    # Derived metrics
    average_difficulty: float = 0.0
    extreme_route_count: int = 0  # L3 + L4
    fatigue_score: float = 0.0
    fairness_index: float = 1.0
    
    # Additional context
    consecutive_difficult_days: int = 0
    rest_periods: int = 0
    overtime_hours: float = 0.0


class FairnessResult(BaseModel):
    """Result of fairness evaluation"""
    driver_id: int
    fairness_index: float  # 0.0 to 1.0 (1.0 = perfectly fair)
    workload_level: str  # "underworked", "balanced", "overworked"
    recommendation: str  # "prioritize", "normal", "rest"
    explanation: str
    factors: FairnessFactors
    
    # Comparison with team average
    vs_team_average: Dict[str, float]


class FairnessEngine:
    """
    Core fairness evaluation engine
    """
    
    # Fairness thresholds
    FAIRNESS_THRESHOLDS = {
        "excellent": 0.9,    # 0.9 - 1.0: Excellent fairness
        "good": 0.7,         # 0.7 - 0.9: Good fairness
        "fair": 0.5,         # 0.5 - 0.7: Fair but could improve
        "poor": 0.3,         # 0.3 - 0.5: Poor fairness
        "critical": 0.0      # 0.0 - 0.3: Critical unfairness
    }
    
    # Workload level thresholds (relative to team average)
    WORKLOAD_THRESHOLDS = {
        "severely_underworked": 0.5,   # < 50% of team average
        "underworked": 0.8,            # 50-80% of team average
        "balanced": 1.2,               # 80-120% of team average
        "overworked": 1.5,             # 120-150% of team average
        "severely_overworked": 2.0     # > 150% of team average
    }
    
    def __init__(self, db: Session):
        self.db = db
    
    def calculate_driver_fairness(
        self, 
        driver_id: int, 
        days_back: int = 7
    ) -> FairnessResult:
        """
        Calculate fairness metrics for a specific driver
        """
        # Get driver's recent assignments
        factors = self._calculate_fairness_factors(driver_id, days_back)
        
        # Get team averages for comparison
        team_averages = self._calculate_team_averages(days_back)
        
        # Calculate fairness index
        fairness_index = self._calculate_fairness_index(factors, team_averages)
        
        # Determine workload level
        workload_level = self._determine_workload_level(factors, team_averages)
        
        # Generate recommendation
        recommendation = self._generate_recommendation(fairness_index, workload_level, factors)
        
        # Create explanation
        explanation = self._generate_explanation(factors, team_averages, fairness_index)
        
        # Calculate vs team average
        vs_team_average = self._calculate_vs_team_average(factors, team_averages)
        
        return FairnessResult(
            driver_id=driver_id,
            fairness_index=fairness_index,
            workload_level=workload_level,
            recommendation=recommendation,
            explanation=explanation,
            factors=factors,
            vs_team_average=vs_team_average
        )
    
    def update_fairness_metrics(self, driver_id: int, days_back: int = 7) -> FairnessMetric:
        """
        Update stored fairness metrics for a driver
        """
        factors = self._calculate_fairness_factors(driver_id, days_back)
        team_averages = self._calculate_team_averages(days_back)
        fairness_index = self._calculate_fairness_index(factors, team_averages)
        
        # Create time period
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days_back)
        
        # Check if metrics already exist for this period
        existing_metric = crud.fairness_metric.get_by_driver_and_period(
            self.db, 
            driver_id=driver_id,
            period_start=start_date,
            period_end=end_date
        )
        
        metric_data = FairnessMetricCreate(
            driver_id=driver_id,
            period_start=start_date,
            period_end=end_date,
            total_assignments=factors.total_assignments,
            total_distance=factors.total_distance,
            total_duration=factors.total_duration,
            total_earnings=factors.total_earnings,
            l1_count=factors.l1_count,
            l2_count=factors.l2_count,
            l3_count=factors.l3_count,
            l4_count=factors.l4_count,
            average_difficulty=factors.average_difficulty,
            extreme_route_count=factors.extreme_route_count,
            fatigue_score=factors.fatigue_score,
            fairness_index=fairness_index,
            consecutive_difficult_days=factors.consecutive_difficult_days,
            rest_periods=factors.rest_periods,
            overtime_hours=factors.overtime_hours,
            calculation_metadata={
                "team_averages": team_averages,
                "calculation_date": end_date.isoformat()
            }
        )
        
        if existing_metric:
            return crud.fairness_metric.update(self.db, db_obj=existing_metric, obj_in=metric_data)
        else:
            return crud.fairness_metric.create(self.db, obj_in=metric_data)
    
    def get_team_fairness_summary(self, days_back: int = 7) -> Dict:
        """
        Get fairness summary for the entire team
        """
        # Get all active drivers
        drivers = crud.driver.get_available_drivers(self.db)
        
        fairness_results = []
        for driver in drivers:
            result = self.calculate_driver_fairness(driver.id, days_back)
            fairness_results.append(result)
        
        # Calculate team statistics
        if not fairness_results:
            return {"message": "No active drivers found"}
        
        fairness_scores = [r.fairness_index for r in fairness_results]
        
        summary = {
            "team_size": len(fairness_results),
            "average_fairness": sum(fairness_scores) / len(fairness_scores),
            "min_fairness": min(fairness_scores),
            "max_fairness": max(fairness_scores),
            "fairness_distribution": {
                "excellent": len([s for s in fairness_scores if s >= 0.9]),
                "good": len([s for s in fairness_scores if 0.7 <= s < 0.9]),
                "fair": len([s for s in fairness_scores if 0.5 <= s < 0.7]),
                "poor": len([s for s in fairness_scores if 0.3 <= s < 0.5]),
                "critical": len([s for s in fairness_scores if s < 0.3])
            },
            "drivers_needing_attention": [
                {
                    "driver_id": r.driver_id,
                    "fairness_index": r.fairness_index,
                    "recommendation": r.recommendation
                }
                for r in fairness_results 
                if r.fairness_index < 0.7 or r.recommendation == "rest"
            ]
        }
        
        return summary
    
    def _calculate_fairness_factors(self, driver_id: int, days_back: int) -> FairnessFactors:
        """Calculate current fairness factors for a driver"""
        
        # Get recent assignments
        assignments = crud.assignment.get_recent_assignments(self.db, driver_id=driver_id, days=days_back)
        
        factors = FairnessFactors(driver_id=driver_id)
        
        if not assignments:
            return factors
        
        # Calculate basic metrics
        factors.total_assignments = len(assignments)
        factors.total_distance = sum(a.actual_distance or a.delivery.estimated_distance for a in assignments)
        factors.total_duration = sum(a.actual_duration or a.delivery.estimated_duration for a in assignments)
        factors.total_earnings = sum(a.final_pay for a in assignments)
        
        # Calculate difficulty distribution
        difficulty_scores = []
        for assignment in assignments:
            difficulty_scores.append(assignment.difficulty_score)
            
            if assignment.difficulty_level == DifficultyLevel.L1:
                factors.l1_count += 1
            elif assignment.difficulty_level == DifficultyLevel.L2:
                factors.l2_count += 1
            elif assignment.difficulty_level == DifficultyLevel.L3:
                factors.l3_count += 1
            elif assignment.difficulty_level == DifficultyLevel.L4:
                factors.l4_count += 1
        
        # Calculate derived metrics
        if difficulty_scores:
            factors.average_difficulty = sum(difficulty_scores) / len(difficulty_scores)
        
        factors.extreme_route_count = factors.l3_count + factors.l4_count
        
        # Calculate fatigue score based on consecutive difficult assignments
        factors.fatigue_score = self._calculate_fatigue_score(assignments)
        
        # Calculate consecutive difficult days
        factors.consecutive_difficult_days = self._calculate_consecutive_difficult_days(assignments)
        
        # Calculate rest periods (days with no assignments)
        factors.rest_periods = self._calculate_rest_periods(assignments, days_back)
        
        # Calculate overtime hours (simplified - based on total duration)
        normal_hours_per_day = 8 * 60  # 8 hours in minutes
        expected_total_minutes = days_back * normal_hours_per_day
        if factors.total_duration > expected_total_minutes:
            factors.overtime_hours = (factors.total_duration - expected_total_minutes) / 60
        
        return factors
    
    def _calculate_team_averages(self, days_back: int) -> Dict[str, float]:
        """Calculate team averages for comparison"""
        
        # Get all drivers with recent activity
        all_drivers = crud.driver.get_multi(self.db)
        
        team_metrics = {
            "assignments": [],
            "distance": [],
            "duration": [],
            "earnings": [],
            "difficulty": [],
            "extreme_routes": []
        }
        
        for driver in all_drivers:
            assignments = crud.assignment.get_recent_assignments(self.db, driver_id=driver.id, days=days_back)
            
            if assignments:
                team_metrics["assignments"].append(len(assignments))
                team_metrics["distance"].append(sum(a.actual_distance or a.delivery.estimated_distance for a in assignments))
                team_metrics["duration"].append(sum(a.actual_duration or a.delivery.estimated_duration for a in assignments))
                team_metrics["earnings"].append(sum(a.final_pay for a in assignments))
                
                difficulty_scores = [a.difficulty_score for a in assignments]
                team_metrics["difficulty"].append(sum(difficulty_scores) / len(difficulty_scores))
                
                extreme_count = sum(1 for a in assignments if a.difficulty_level in [DifficultyLevel.L3, DifficultyLevel.L4])
                team_metrics["extreme_routes"].append(extreme_count)
        
        # Calculate averages
        averages = {}
        for key, values in team_metrics.items():
            if values:
                averages[f"avg_{key}"] = sum(values) / len(values)
            else:
                averages[f"avg_{key}"] = 0.0
        
        return averages
    
    def _calculate_fairness_index(self, factors: FairnessFactors, team_averages: Dict[str, float]) -> float:
        """
        Calculate overall fairness index (0.0 to 1.0)
        Higher score = more fair treatment
        """
        
        if team_averages["avg_assignments"] == 0:
            return 1.0  # No team data, assume fair
        
        # Calculate individual fairness components
        components = []
        
        # 1. Assignment count fairness (30% weight)
        assignment_ratio = factors.total_assignments / max(team_averages["avg_assignments"], 1)
        assignment_fairness = 1.0 - abs(1.0 - assignment_ratio)  # Closer to 1.0 = more fair
        assignment_fairness = max(0.0, min(1.0, assignment_fairness))
        components.append(("assignments", assignment_fairness, 0.30))
        
        # 2. Difficulty fairness (25% weight)
        if team_averages["avg_difficulty"] > 0:
            difficulty_ratio = factors.average_difficulty / team_averages["avg_difficulty"]
            difficulty_fairness = 1.0 - abs(1.0 - difficulty_ratio)
            difficulty_fairness = max(0.0, min(1.0, difficulty_fairness))
        else:
            difficulty_fairness = 1.0
        components.append(("difficulty", difficulty_fairness, 0.25))
        
        # 3. Extreme route fairness (20% weight)
        if team_averages["avg_extreme_routes"] > 0:
            extreme_ratio = factors.extreme_route_count / max(team_averages["avg_extreme_routes"], 1)
            extreme_fairness = 1.0 - abs(1.0 - extreme_ratio)
            extreme_fairness = max(0.0, min(1.0, extreme_fairness))
        else:
            extreme_fairness = 1.0
        components.append(("extreme_routes", extreme_fairness, 0.20))
        
        # 4. Fatigue penalty (15% weight)
        fatigue_fairness = 1.0 - factors.fatigue_score  # Lower fatigue = more fair
        components.append(("fatigue", fatigue_fairness, 0.15))
        
        # 5. Rest period bonus (10% weight)
        rest_fairness = min(1.0, factors.rest_periods / 2.0)  # 2+ rest periods = full score
        components.append(("rest", rest_fairness, 0.10))
        
        # Calculate weighted average
        total_score = sum(score * weight for _, score, weight in components)
        
        return round(total_score, 3)
    
    def _calculate_fatigue_score(self, assignments: List[Assignment]) -> float:
        """
        Calculate fatigue score based on consecutive difficult assignments
        Returns 0.0 (no fatigue) to 1.0 (maximum fatigue)
        """
        if not assignments:
            return 0.0
        
        # Sort assignments by date
        sorted_assignments = sorted(assignments, key=lambda a: a.assigned_at)
        
        consecutive_difficult = 0
        max_consecutive = 0
        fatigue_accumulator = 0.0
        
        for assignment in sorted_assignments:
            if assignment.difficulty_level in [DifficultyLevel.L3, DifficultyLevel.L4]:
                consecutive_difficult += 1
                max_consecutive = max(max_consecutive, consecutive_difficult)
                # Exponential fatigue accumulation
                fatigue_accumulator += 0.1 * (1.2 ** consecutive_difficult)
            else:
                consecutive_difficult = 0
        
        # Normalize fatigue score
        fatigue_score = min(1.0, fatigue_accumulator / 10.0)
        
        return round(fatigue_score, 3)
    
    def _calculate_consecutive_difficult_days(self, assignments: List[Assignment]) -> int:
        """Calculate consecutive days with difficult assignments"""
        if not assignments:
            return 0
        
        # Group assignments by date
        daily_assignments = {}
        for assignment in assignments:
            date_key = assignment.assigned_at.date()
            if date_key not in daily_assignments:
                daily_assignments[date_key] = []
            daily_assignments[date_key].append(assignment)
        
        # Check for consecutive difficult days
        consecutive_days = 0
        max_consecutive = 0
        
        sorted_dates = sorted(daily_assignments.keys())
        
        for date in sorted_dates:
            day_assignments = daily_assignments[date]
            has_difficult = any(a.difficulty_level in [DifficultyLevel.L3, DifficultyLevel.L4] for a in day_assignments)
            
            if has_difficult:
                consecutive_days += 1
                max_consecutive = max(max_consecutive, consecutive_days)
            else:
                consecutive_days = 0
        
        return max_consecutive
    
    def _calculate_rest_periods(self, assignments: List[Assignment], days_back: int) -> int:
        """Calculate number of rest periods (days with no assignments)"""
        if not assignments:
            return days_back
        
        # Get all dates in the period
        end_date = datetime.utcnow().date()
        start_date = end_date - timedelta(days=days_back)
        
        assignment_dates = set(a.assigned_at.date() for a in assignments)
        
        rest_days = 0
        current_date = start_date
        
        while current_date <= end_date:
            if current_date not in assignment_dates:
                rest_days += 1
            current_date += timedelta(days=1)
        
        return rest_days
    
    def _determine_workload_level(self, factors: FairnessFactors, team_averages: Dict[str, float]) -> str:
        """Determine workload level compared to team average"""
        
        if team_averages["avg_assignments"] == 0:
            return "balanced"
        
        assignment_ratio = factors.total_assignments / team_averages["avg_assignments"]
        
        if assignment_ratio < self.WORKLOAD_THRESHOLDS["severely_underworked"]:
            return "severely_underworked"
        elif assignment_ratio < self.WORKLOAD_THRESHOLDS["underworked"]:
            return "underworked"
        elif assignment_ratio < self.WORKLOAD_THRESHOLDS["balanced"]:
            return "balanced"
        elif assignment_ratio < self.WORKLOAD_THRESHOLDS["overworked"]:
            return "overworked"
        else:
            return "severely_overworked"
    
    def _generate_recommendation(self, fairness_index: float, workload_level: str, factors: FairnessFactors) -> str:
        """Generate recommendation based on fairness analysis"""
        
        # High fatigue or overwork = rest
        if factors.fatigue_score > 0.7 or workload_level in ["overworked", "severely_overworked"]:
            return "rest"
        
        # Low fairness or underwork = prioritize
        if fairness_index < 0.5 or workload_level in ["underworked", "severely_underworked"]:
            return "prioritize"
        
        # Otherwise normal assignment
        return "normal"
    
    def _generate_explanation(self, factors: FairnessFactors, team_averages: Dict[str, float], fairness_index: float) -> str:
        """Generate human-readable explanation"""
        
        explanations = []
        
        # Fairness level
        if fairness_index >= 0.9:
            explanations.append("Excellent fairness - well-balanced workload")
        elif fairness_index >= 0.7:
            explanations.append("Good fairness - minor imbalances")
        elif fairness_index >= 0.5:
            explanations.append("Fair treatment - some adjustments needed")
        elif fairness_index >= 0.3:
            explanations.append("Poor fairness - significant imbalances")
        else:
            explanations.append("Critical unfairness - immediate attention required")
        
        # Workload comparison
        if team_averages["avg_assignments"] > 0:
            assignment_ratio = factors.total_assignments / team_averages["avg_assignments"]
            if assignment_ratio < 0.8:
                explanations.append(f"Below average workload ({factors.total_assignments} vs {team_averages['avg_assignments']:.1f} team avg)")
            elif assignment_ratio > 1.2:
                explanations.append(f"Above average workload ({factors.total_assignments} vs {team_averages['avg_assignments']:.1f} team avg)")
        
        # Difficulty analysis
        if factors.extreme_route_count > team_averages.get("avg_extreme_routes", 0) * 1.5:
            explanations.append(f"High difficult route count ({factors.extreme_route_count} L3/L4 deliveries)")
        
        # Fatigue warning
        if factors.fatigue_score > 0.5:
            explanations.append(f"Elevated fatigue from consecutive difficult assignments")
        
        # Rest periods
        if factors.rest_periods == 0:
            explanations.append("No rest periods in tracking window")
        elif factors.rest_periods >= 3:
            explanations.append(f"Good rest balance ({factors.rest_periods} rest days)")
        
        return "; ".join(explanations)
    
    def _calculate_vs_team_average(self, factors: FairnessFactors, team_averages: Dict[str, float]) -> Dict[str, float]:
        """Calculate driver metrics vs team averages"""
        
        vs_team = {}
        
        if team_averages["avg_assignments"] > 0:
            vs_team["assignments_ratio"] = factors.total_assignments / team_averages["avg_assignments"]
        else:
            vs_team["assignments_ratio"] = 1.0
        
        if team_averages["avg_difficulty"] > 0:
            vs_team["difficulty_ratio"] = factors.average_difficulty / team_averages["avg_difficulty"]
        else:
            vs_team["difficulty_ratio"] = 1.0
        
        if team_averages["avg_extreme_routes"] > 0:
            vs_team["extreme_routes_ratio"] = factors.extreme_route_count / team_averages["avg_extreme_routes"]
        else:
            vs_team["extreme_routes_ratio"] = 1.0
        
        if team_averages["avg_earnings"] > 0:
            vs_team["earnings_ratio"] = factors.total_earnings / team_averages["avg_earnings"]
        else:
            vs_team["earnings_ratio"] = 1.0
        
        return vs_team


# Convenience functions for API usage
def evaluate_driver_fairness(db: Session, driver_id: int, days_back: int = 7) -> FairnessResult:
    """Evaluate fairness for a specific driver"""
    engine = FairnessEngine(db)
    return engine.calculate_driver_fairness(driver_id, days_back)


def get_fairness_recommendation(db: Session, driver_id: int) -> str:
    """Get quick fairness recommendation for assignment decisions"""
    result = evaluate_driver_fairness(db, driver_id)
    return result.recommendation


def update_all_driver_metrics(db: Session, days_back: int = 7) -> List[FairnessMetric]:
    """Update fairness metrics for all drivers"""
    engine = FairnessEngine(db)
    drivers = crud.driver.get_multi(db)
    
    updated_metrics = []
    for driver in drivers:
        try:
            metric = engine.update_fairness_metrics(driver.id, days_back)
            updated_metrics.append(metric)
        except Exception as e:
            # Log error but continue with other drivers
            print(f"Error updating metrics for driver {driver.id}: {e}")
    
    return updated_metrics