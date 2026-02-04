"""
Base class for all database models
"""

from app.db.database import Base

# Import all models here for Alembic to detect them
from app.models.user import User
from app.models.driver import Driver
from app.models.route import Route
from app.models.delivery import Delivery
from app.models.audit_log import AuditLog