"""SQLAlchemy models package exporting all 13 database models."""

from app.models.activity_log import ActivityLog
from app.models.claim import Claim
from app.models.claim_status_history import ClaimStatusHistory
from app.models.customer_profile import CustomerProfile
from app.models.document import Document
from app.models.notification import Notification
from app.models.product import Product
from app.models.product_category import ProductCategory
from app.models.registered_product import RegisteredProduct
from app.models.service_provider import ServiceProvider
from app.models.service_record import ServiceRecord
from app.models.user import User
from app.models.warranty import Warranty

__all__ = [
    "User",
    "CustomerProfile",
    "ServiceProvider",
    "ProductCategory",
    "Product",
    "RegisteredProduct",
    "Warranty",
    "Document",
    "Claim",
    "ClaimStatusHistory",
    "ServiceRecord",
    "Notification",
    "ActivityLog",
]
