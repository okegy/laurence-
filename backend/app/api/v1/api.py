"""
Main API router that includes all endpoint routers
"""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, deliveries, drivers, routes, analytics

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(deliveries.router, prefix="/deliveries", tags=["deliveries"])
api_router.include_router(drivers.router, prefix="/drivers", tags=["drivers"])
api_router.include_router(routes.router, prefix="/routes", tags=["routes"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])