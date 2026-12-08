"""Boundary tests for leap-year expiry dates and extended warranty chaining."""

from datetime import date
from app.services.warranty_service import extend_product_warranty
from tests.conftest import get_seed_actors, make_registered_product


def test_extended_warranty_chains_after_active_primary_expiry(app):
    with app.app_context():
        actors = get_seed_actors()
        start = date(2024, 2, 29)
        prod = make_registered_product(actors["customer"], actors["category"].id, serial="SN-LEAP-1", purchase_date=start, months=12)
        assert prod.primary_warranty.expiry_date == date(2025, 2, 28)
        ext = extend_product_warranty(prod, "ExtendCare", 12, start_date=date(2027, 1, 15))
        assert ext.expiry_date == date(2028, 1, 15) and prod.primary_warranty.id == ext.id
