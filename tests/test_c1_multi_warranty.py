"""Verify primary_warranty picks latest expiry across policies."""

from datetime import date
from app.services.warranty_service import create_warranty
from tests.conftest import get_seed_actors, make_registered_product


def test_primary_warranty_returns_furthest_expiry_policy(app):
    with app.app_context():
        actors = get_seed_actors()
        prod = make_registered_product(actors["customer"], actors["category"].id, serial="SN-C1-MW1", purchase_date=date(2026, 1, 1), months=12)
        longer = create_warranty(prod, "Extended", "CareCo", date(2026, 6, 1), 36)
        assert prod.primary_warranty.id == longer.id
