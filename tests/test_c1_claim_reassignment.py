"""Tests for claim reassignment after provider decline."""

from app.services.claim_service import assign_provider_to_claim, provider_respond_to_claim, submit_claim
from tests.conftest import get_seed_actors, make_registered_product


def test_declined_claim_can_be_reassigned_cleanly(app):
    with app.app_context():
        actors = get_seed_actors()
        prod = make_registered_product(actors["customer"], actors["category"].id, serial="SN-C1-REASG")
        claim = submit_claim(actors["customer"], prod, "Repair", "Hardware Failure", "Power rail dead", "Unit fails to power on.")
        provider_respond_to_claim(claim, accept=False, actor=actors["provider_user"], reason="Bench full")
        assert claim.assigned_provider_id is None
        updated = assign_provider_to_claim(claim, actors["provider"].id, actors["admin"], notes="Escalated priority slot")
        assert updated.assigned_provider_id == actors["provider"].id and updated.status == "Under Review"
