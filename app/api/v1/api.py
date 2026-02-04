from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, drivers, deliveries, assignments, difficulty, fairness, dispatch, pay

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(drivers.router, prefix="/drivers", tags=["drivers"])
api_router.include_router(deliveries.router, prefix="/deliveries", tags=["deliveries"])
api_router.include_router(assignments.router, prefix="/assignments", tags=["assignments"])
api_router.include_router(difficulty.router, prefix="/difficulty", tags=["difficulty"])
api_router.include_router(fairness.router, prefix="/fairness", tags=["fairness"])
api_router.include_router(dispatch.router, prefix="/dispatch", tags=["dispatch"])
api_router.include_router(pay.router, prefix="/pay", tags=["pay"])