"""
External API services for traffic and weather data
"""

import logging
import httpx
from typing import Dict, Optional, Tuple
from datetime import datetime
import asyncio

from app.core.config import settings

logger = logging.getLogger(__name__)

class ExternalAPIService:
    """Service for fetching real-time traffic and weather data"""
    
    def __init__(self):
        self.google_maps_api_key = settings.GOOGLE_MAPS_API_KEY
        self.google_places_api_key = settings.GOOGLE_PLACES_API_KEY
        self.openweather_api_key = settings.OPENWEATHER_API_KEY
        
    async def get_traffic_factor(
        self, 
        pickup_lat: float, 
        pickup_lng: float,
        delivery_lat: float, 
        delivery_lng: float
    ) -> float:
        """
        Get traffic factor for route (1.0 = normal, >1.0 = heavy traffic)
        """
        
        if not self.google_maps_api_key:
            logger.warning("Google Maps API key not configured, using default traffic factor")
            return 1.0
        
        try:
            async with httpx.AsyncClient() as client:
                # Google Maps Directions API
                url = "https://maps.googleapis.com/maps/api/directions/json"
                params = {
                    'origin': f"{pickup_lat},{pickup_lng}",
                    'destination': f"{delivery_lat},{delivery_lng}",
                    'departure_time': 'now',
                    'key': self.google_maps_api_key
                }
                
                response = await client.get(url, params=params, timeout=10.0)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if 'routes' in data and len(data['routes']) > 0:
                        route = data['routes'][0]
                        legs = route.get('legs', [{}])[0]
                        
                        # Get travel time with and without traffic
                        duration_with_traffic = legs.get('duration_in_traffic', {}).get('value', 0)  # seconds
                        base_duration = legs.get('duration', {}).get('value', duration_with_traffic)  # seconds
                        
                        if base_duration > 0:
                            traffic_factor = duration_with_traffic / base_duration
                            return min(max(traffic_factor, 0.5), 3.0)  # Cap between 0.5x and 3.0x
                
                logger.warning("Invalid response from Google Maps API")
                return 1.0
                
        except Exception as e:
            logger.error(f"Traffic API error: {e}")
            return 1.0
    
    async def get_weather_factor(self, lat: float, lng: float) -> float:
        """
        Get weather factor for location (1.0 = normal, >1.0 = bad weather)
        """
        
        if not self.openweather_api_key:
            logger.warning("OpenWeather API key not configured, using default weather factor")
            return 1.0
        
        try:
            async with httpx.AsyncClient() as client:
                # OpenWeather Current Weather API
                url = "https://api.openweathermap.org/data/2.5/weather"
                params = {
                    'lat': lat,
                    'lon': lng,
                    'appid': self.openweather_api_key,
                    'units': 'imperial'
                }
                
                response = await client.get(url, params=params, timeout=10.0)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    weather_factor = 1.0
                    
                    # Check weather conditions
                    weather_main = data.get('weather', [{}])[0].get('main', '').lower()
                    weather_desc = data.get('weather', [{}])[0].get('description', '').lower()
                    
                    # Rain/Snow penalties
                    if 'rain' in weather_main or 'rain' in weather_desc:
                        weather_factor += 0.3
                    if 'snow' in weather_main or 'snow' in weather_desc:
                        weather_factor += 0.5
                    if 'thunderstorm' in weather_main:
                        weather_factor += 0.4
                    
                    # Wind penalty
                    wind_speed = data.get('wind', {}).get('speed', 0)
                    if wind_speed > 15:  # mph
                        weather_factor += 0.2
                    
                    # Temperature extremes
                    temp = data.get('main', {}).get('temp', 70)
                    if temp < 32 or temp > 95:  # Fahrenheit
                        weather_factor += 0.2
                    
                    # Visibility penalty
                    visibility = data.get('visibility', 10000)  # meters
                    if visibility < 1000:  # Low visibility
                        weather_factor += 0.3
                    
                    return min(weather_factor, 2.0)  # Cap at 2.0x
                
                logger.warning("Invalid response from OpenWeather API")
                return 1.0
                
        except Exception as e:
            logger.error(f"Weather API error: {e}")
            return 1.0
    
    async def get_route_info(
        self, 
        pickup_lat: float, 
        pickup_lng: float,
        delivery_lat: float, 
        delivery_lng: float
    ) -> Dict:
        """
        Get comprehensive route information including distance, duration, traffic, and weather
        """
        
        try:
            # Fetch traffic and weather data concurrently
            traffic_task = self.get_traffic_factor(pickup_lat, pickup_lng, delivery_lat, delivery_lng)
            weather_task = self.get_weather_factor((pickup_lat + delivery_lat) / 2, (pickup_lng + delivery_lng) / 2)
            
            traffic_factor, weather_factor = await asyncio.gather(traffic_task, weather_task)
            
            # Calculate basic distance (simplified - in production use proper geospatial calculation)
            distance = self._calculate_distance(pickup_lat, pickup_lng, delivery_lat, delivery_lng)
            
            # Estimate base duration (assuming 25 mph average)
            base_duration_minutes = (distance / 25.0) * 60
            
            # Apply traffic factor
            estimated_duration = base_duration_minutes * traffic_factor
            
            # Get reverse geocoding for addresses
            pickup_address = await self.reverse_geocode(pickup_lat, pickup_lng)
            delivery_address = await self.reverse_geocode(delivery_lat, delivery_lng)
            
            return {
                'distance_miles': round(distance, 2),
                'base_duration_minutes': round(base_duration_minutes, 1),
                'estimated_duration_minutes': round(estimated_duration, 1),
                'traffic_factor': round(traffic_factor, 2),
                'weather_factor': round(weather_factor, 2),
                'pickup_address': pickup_address,
                'delivery_address': delivery_address,
                'conditions': {
                    'traffic': self._describe_traffic(traffic_factor),
                    'weather': self._describe_weather(weather_factor)
                }
            }
            
        except Exception as e:
            logger.error(f"Route info error: {e}")
            # Return default values
            distance = self._calculate_distance(pickup_lat, pickup_lng, delivery_lat, delivery_lng)
            return {
                'distance_miles': round(distance, 2),
                'base_duration_minutes': round((distance / 25.0) * 60, 1),
                'estimated_duration_minutes': round((distance / 25.0) * 60, 1),
                'traffic_factor': 1.0,
                'weather_factor': 1.0,
                'conditions': {
                    'traffic': 'normal',
                    'weather': 'clear'
                },
                'error': str(e)
            }
    
    def _calculate_distance(self, lat1: float, lng1: float, lat2: float, lng2: float) -> float:
        """
        Calculate distance between two points using Haversine formula
        """
        import math
        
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
    
    def _describe_traffic(self, factor: float) -> str:
        """Convert traffic factor to human-readable description"""
        if factor < 0.8:
            return "light"
        elif factor < 1.2:
            return "normal"
        elif factor < 1.5:
            return "moderate"
        elif factor < 2.0:
            return "heavy"
        else:
            return "severe"
    
    def _describe_weather(self, factor: float) -> str:
        """Convert weather factor to human-readable description"""
        if factor < 1.1:
            return "clear"
        elif factor < 1.3:
            return "mild"
        elif factor < 1.6:
            return "challenging"
        else:
            return "severe"
    
    async def reverse_geocode(self, lat: float, lng: float) -> str:
        """Convert coordinates to readable address using Google Maps"""
        
        if not self.google_maps_api_key:
            return f"{lat:.6f}, {lng:.6f}"
        
        try:
            async with httpx.AsyncClient() as client:
                url = "https://maps.googleapis.com/maps/api/geocode/json"
                params = {
                    'latlng': f"{lat},{lng}",
                    'key': self.google_maps_api_key
                }
                
                response = await client.get(url, params=params, timeout=5.0)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status') == 'OK' and len(data.get('results', [])) > 0:
                        return data['results'][0].get('formatted_address', f"{lat:.6f}, {lng:.6f}")
                
                return f"{lat:.6f}, {lng:.6f}"
                
        except Exception as e:
            logger.error(f"Reverse geocoding error: {e}")
            return f"{lat:.6f}, {lng:.6f}"