# Import all the models, so that Base has them before being
# imported by Alembic
from app.db.base_class import Base  # noqa
from app.models.user import User  # noqa
from app.models.driver import Driver  # noqa
from app.models.delivery import Delivery  # noqa
from app.models.assignment import Assignment  # noqa
from app.models.fairness_metric import FairnessMetric  # noqa
from app.models.audit_log import AuditLog  # noqa