"""
Unit tests for the Difficulty Scoring Engine
"""

import pytest
from app.services.difficulty_engine import (
    DifficultyEngine,
    DifficultyFactors,
    DifficultyLevel,
    TrafficLevel,
    WeatherCondition
)


class TestDifficultyEngine:
    """Test cases for the DifficultyEngine"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.engine = DifficultyEngine()
    
    def test_easy_delivery_l1(self):
        """Test that easy deliveries get L1 difficulty"""
        factors = DifficultyFactors(
            package_weight=1.0,  # Light package
            distance=1.5,        # Short distance
            estimated_duration=5, # Quick delivery
            pickup_floor=0,      # Ground floor
            delivery_floor=0,    # Ground floor
            has_elevator_pickup=True,
            has_elevator_delivery=True,
            traffic_level=TrafficLevel.LOW,
            weather_condition=WeatherCondition.CLEAR,
            is_rush_hour=False,
            is_night_delivery=False
        )
        
        result = self.engine.calculate_difficulty(factors)
        
        assert result.difficulty_level == DifficultyLevel.L1
        assert result.difficulty_score < 0.25
        assert "L1" in result.explanation
    
    def test_moderate_delivery_l2(self):
        """Test that moderate deliveries get L2 difficulty"""
        factors = DifficultyFactors(
            package_weight=5.0,   # Medium package
            distance=5.0,         # Medium distance
            estimated_duration=20,
            pickup_floor=2,       # Second floor
            delivery_floor=3,     # Third floor
            has_elevator_pickup=True,
            has_elevator_delivery=True,
            traffic_level=TrafficLevel.MODERATE,
            weather_condition=WeatherCondition.LIGHT_RAIN,
            is_rush_hour=False
        )
        
        result = self.engine.calculate_difficulty(factors)
        
        assert result.difficulty_level == DifficultyLevel.L2
        assert 0.25 <= result.difficulty_score < 0.50
        assert "L2" in result.explanation
    
    def test_hard_delivery_l3(self):
        """Test that hard deliveries get L3 difficulty"""
        factors = DifficultyFactors(
            package_weight=15.0,  # Heavy package
            distance=12.0,        # Long distance
            estimated_duration=45,
            pickup_floor=5,       # High floor
            delivery_floor=8,     # High floor
            has_elevator_pickup=False,  # No elevator
            has_elevator_delivery=False,
            traffic_level=TrafficLevel.HIGH,
            weather_condition=WeatherCondition.HEAVY_RAIN,
            is_rush_hour=True
        )
        
        result = self.engine.calculate_difficulty(factors)
        
        assert result.difficulty_level == DifficultyLevel.L3
        assert 0.50 <= result.difficulty_score < 0.75
        assert "L3" in result.explanation
    
    def test_extreme_delivery_l4(self):
        """Test that extreme deliveries get L4 difficulty"""
        factors = DifficultyFactors(
            package_weight=25.0,  # Very heavy package
            distance=25.0,        # Very long distance
            estimated_duration=90,
            pickup_floor=10,      # Very high floor
            delivery_floor=12,    # Very high floor
            has_elevator_pickup=False,
            has_elevator_delivery=False,
            traffic_level=TrafficLevel.SEVERE,
            weather_condition=WeatherCondition.STORM,
            is_rush_hour=True,
            is_night_delivery=True
        )
        
        result = self.engine.calculate_difficulty(factors)
        
        assert result.difficulty_level == DifficultyLevel.L4
        assert result.difficulty_score >= 0.75
        assert "L4" in result.explanation
    
    def test_package_weight_scaling(self):
        """Test that package weight properly affects difficulty"""
        base_factors = DifficultyFactors(
            package_weight=1.0,
            distance=2.0,
            estimated_duration=8
        )
        
        heavy_factors = DifficultyFactors(
            package_weight=20.0,
            distance=2.0,
            estimated_duration=8
        )
        
        base_result = self.engine.calculate_difficulty(base_factors)
        heavy_result = self.engine.calculate_difficulty(heavy_factors)
        
        assert heavy_result.difficulty_score > base_result.difficulty_score
        assert heavy_result.factor_breakdown["package"] > base_result.factor_breakdown["package"]
    
    def test_stairs_vs_elevator(self):
        """Test that stairs increase difficulty compared to elevators"""
        elevator_factors = DifficultyFactors(
            package_weight=5.0,
            distance=3.0,
            estimated_duration=12,
            pickup_floor=5,
            delivery_floor=5,
            has_elevator_pickup=True,
            has_elevator_delivery=True
        )
        
        stairs_factors = DifficultyFactors(
            package_weight=5.0,
            distance=3.0,
            estimated_duration=12,
            pickup_floor=5,
            delivery_floor=5,
            has_elevator_pickup=False,
            has_elevator_delivery=False
        )
        
        elevator_result = self.engine.calculate_difficulty(elevator_factors)
        stairs_result = self.engine.calculate_difficulty(stairs_factors)
        
        assert stairs_result.difficulty_score > elevator_result.difficulty_score
        assert stairs_result.factor_breakdown["accessibility"] > elevator_result.factor_breakdown["accessibility"]
    
    def test_weather_impact(self):
        """Test that weather conditions affect difficulty"""
        clear_factors = DifficultyFactors(
            package_weight=3.0,
            distance=4.0,
            estimated_duration=15,
            weather_condition=WeatherCondition.CLEAR
        )
        
        storm_factors = DifficultyFactors(
            package_weight=3.0,
            distance=4.0,
            estimated_duration=15,
            weather_condition=WeatherCondition.STORM
        )
        
        clear_result = self.engine.calculate_difficulty(clear_factors)
        storm_result = self.engine.calculate_difficulty(storm_factors)
        
        assert storm_result.difficulty_score > clear_result.difficulty_score
        assert storm_result.factor_breakdown["weather"] > clear_result.factor_breakdown["weather"]
    
    def test_traffic_impact(self):
        """Test that traffic levels affect difficulty"""
        low_traffic_factors = DifficultyFactors(
            package_weight=3.0,
            distance=4.0,
            estimated_duration=15,
            traffic_level=TrafficLevel.LOW
        )
        
        severe_traffic_factors = DifficultyFactors(
            package_weight=3.0,
            distance=4.0,
            estimated_duration=15,
            traffic_level=TrafficLevel.SEVERE
        )
        
        low_result = self.engine.calculate_difficulty(low_traffic_factors)
        severe_result = self.engine.calculate_difficulty(severe_traffic_factors)
        
        assert severe_result.difficulty_score > low_result.difficulty_score
        assert severe_result.factor_breakdown["traffic"] > low_result.factor_breakdown["traffic"]
    
    def test_rush_hour_impact(self):
        """Test that rush hour increases difficulty"""
        normal_factors = DifficultyFactors(
            package_weight=3.0,
            distance=4.0,
            estimated_duration=15,
            is_rush_hour=False
        )
        
        rush_hour_factors = DifficultyFactors(
            package_weight=3.0,
            distance=4.0,
            estimated_duration=15,
            is_rush_hour=True
        )
        
        normal_result = self.engine.calculate_difficulty(normal_factors)
        rush_result = self.engine.calculate_difficulty(rush_hour_factors)
        
        assert rush_result.difficulty_score > normal_result.difficulty_score
        assert rush_result.factor_breakdown["timing"] > normal_result.factor_breakdown["timing"]
    
    def test_score_bounds(self):
        """Test that difficulty scores are always within 0.0 to 1.0"""
        # Test minimum case
        min_factors = DifficultyFactors(
            package_weight=0.1,
            distance=0.1,
            estimated_duration=1,
            pickup_floor=0,
            delivery_floor=0,
            traffic_level=TrafficLevel.LOW,
            weather_condition=WeatherCondition.CLEAR
        )
        
        # Test maximum case
        max_factors = DifficultyFactors(
            package_weight=100.0,
            distance=100.0,
            estimated_duration=500,
            pickup_floor=50,
            delivery_floor=50,
            has_elevator_pickup=False,
            has_elevator_delivery=False,
            traffic_level=TrafficLevel.SEVERE,
            weather_condition=WeatherCondition.STORM,
            is_rush_hour=True,
            is_night_delivery=True
        )
        
        min_result = self.engine.calculate_difficulty(min_factors)
        max_result = self.engine.calculate_difficulty(max_factors)
        
        assert 0.0 <= min_result.difficulty_score <= 1.0
        assert 0.0 <= max_result.difficulty_score <= 1.0
    
    def test_factor_breakdown_completeness(self):
        """Test that factor breakdown includes all expected components"""
        factors = DifficultyFactors(
            package_weight=5.0,
            distance=3.0,
            estimated_duration=12
        )
        
        result = self.engine.calculate_difficulty(factors)
        
        expected_factors = ["package", "distance", "accessibility", "traffic", "weather", "timing", "total"]
        for factor in expected_factors:
            assert factor in result.factor_breakdown
            assert isinstance(result.factor_breakdown[factor], float)
    
    def test_explanation_generation(self):
        """Test that explanations are generated and contain relevant information"""
        factors = DifficultyFactors(
            package_weight=15.0,  # Heavy
            distance=8.0,         # Long
            estimated_duration=30,
            pickup_floor=6,       # High floor
            has_elevator_pickup=False,  # No elevator
            traffic_level=TrafficLevel.HIGH,
            weather_condition=WeatherCondition.HEAVY_RAIN
        )
        
        result = self.engine.calculate_difficulty(factors)
        
        explanation = result.explanation.lower()
        assert "heavy package" in explanation or "15" in explanation
        assert "traffic" in explanation or "high" in explanation
        assert "weather" in explanation or "rain" in explanation
        assert "stairs" in explanation or "elevator" in explanation


if __name__ == "__main__":
    pytest.main([__file__])