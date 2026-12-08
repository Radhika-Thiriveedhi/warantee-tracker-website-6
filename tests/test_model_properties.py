"""Unit tests verifying ORM computed properties across User, Product, Warranty, and Claim."""

from datetime import date, timedelta
from app.services.claim_service import submit_claim
from tests.conftest import get_seed_actors, make_registered_product


def test_model_properties_and_status_helpers(app):
    with app.app_context():
        actors = get_seed_actors()
        assert actors["customer"].initials == "TC"
        prod = make_registered_product(actors["customer"], actors["category"].id, serial="SN-MOD-1", purchase_date=date.today() - timedelta(days=30), months=12)
        assert prod.primary_warranty is not None and prod.days_remaining > 0
        assert prod.primary_warranty.is_active_today is True
        claim = submit_claim(actors["customer"], prod, "Inspection", "Other", "Sensor calibration", "Needs periodic diagnostic check.")
        assert claim.status_badge_class == "badge-stone"
        assert claim.is_open is True
        assert actors["provider"].active_claim_count >= 1
