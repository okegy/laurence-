"""
OmniFair AI - Main FastAPI Application
Fairness-aware delivery dispatch and pay optimization platform
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

from app.core.config import settings
from app.api.v1.api import api_router
# Supabase client replaces direct database connection
from app.db.supabase_client import init_supabase

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="OmniFair AI",
    description="Fairness-aware delivery dispatch and pay optimization platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")

@app.on_event("startup")
async def startup_event():
    """Initialize database and services on startup"""
    logger.info("Starting OmniFair AI with Supabase...")
    
    # Initialize Supabase connection
    success = init_supabase()
    if success:
        logger.info("✅ Supabase connection established")
    else:
        logger.warning("⚠️  Supabase connection failed - check your credentials")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down OmniFair AI...")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "OmniFair AI - Fairness-aware delivery dispatch system",
        "status": "healthy",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    try:
        # Test Supabase connection
        from app.db.supabase_client import get_db_client
        db = get_db_client()
        # Test by fetching a user
        test_user = db.get_user_by_email("admin@omnifair.ai")
        
        return {
            "status": "healthy",
            "database": "connected" if test_user is not None else "disconnected",
            "supabase": "connected" if test_user is not None else "disconnected",
            "timestamp": "2024-01-01T00:00:00Z"
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unavailable")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)