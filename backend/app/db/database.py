"""
Database configuration and session management
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import redis

from app.core.config import settings

# Supabase Database Configuration
# Using Supabase client instead of direct SQLAlchemy connection
# Supabase handles connection pooling automatically

# For backwards compatibility with existing code
engine = None  # Supabase client handles database operations
SessionLocal = None  # Not used with Supabase
Base = declarative_base()  # Models defined in Supabase schema

# Redis Connection
redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)

def get_db():
    """Database dependency for FastAPI - now using Supabase client"""
    # Return Supabase client instead of SQLAlchemy session
    from app.db.supabase_client import get_db_client
    db = get_db_client()
    yield db

def get_redis():
    """Redis dependency for FastAPI"""
    return redis_client