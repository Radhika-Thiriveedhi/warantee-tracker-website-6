"""Unit tests for warranty creation, extension, filtering, and categorization."""

from datetime import date, timedelta
from app.services.warranty_service import (
    categorize_warranties, create_warranty, extend_product_warranty, get_expired_warranties, get_expiring_warranties,
)
from tests.conftest import get_seed_actors, make_registered_product


def test_warranty_buckets_expiring_and_extension(app):
    with app.app_context():
        actors = get_seed_actors()
        prod = make_registered_product(actors["customer"], actors["category"].id, serial="SN-WUNIT-1", months=1, purchase_date=date.today() - timedelta(days=40))
        create_warranty(prod, "Retailer Protection", "SafeStore", date.today() - timedelta(days=340), 12)
        ext = extend_product_warranty(prod, "ClaimMate Care+", 24)
        assert ext.is_extended is True
        assert len(get_expired_warranties(actors["customer"])) >= 1
        assert len(get_expiring_warranties(actors["customer"], days=40)) >= 1
        buckets = categorize_warranties(prod.warranties)
        assert len(buckets["Active"]) >= 1
