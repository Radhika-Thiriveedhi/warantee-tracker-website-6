"""Unit tests for warranty creation, extension, filtering, and categorization."""

from datetime import date, timedelta
from app.services.warranty_service import (
    categorize_warranties, create_warranty, extend_product_warranty, get_expired_warranties, get_expiring_warranties,
)
from tests.conftest import get_seed_actors, make_registered_product


