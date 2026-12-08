"""Unit tests for claim numbering, auto-routing, state machine guards, and provider decline."""

import pytest
from app.services.claim_service import auto_select_provider, provider_respond_to_claim, submit_claim, transition_claim_status
from tests.conftest import get_seed_actors, make_registered_product


def test_claim_state_machine_and_provider_decline(app):
    with app.app_context():
        actors = get_seed_actors()
        prod = make_registered_product(actors["customer"], actors["category"].id, brand="Lenovo", serial="SN-CSRV-1")
        matched = auto_select_provider(prod)
        assert matched is not None and matched.id == actors["provider"].id
        claim = submit_claim(actors["customer"], prod, "Repair", "Display / Screen", "Dead pixel line", "Vertical line across screen.")
        with pytest.raises(ValueError):
            transition_claim_status(claim, "Resolved", actors["customer"], allow_admin_override=False)
        provider_respond_to_claim(claim, accept=False, actor=actors["provider_user"], reason="Waiting on parts")
        assert claim.provider_decision == "Rejected" and claim.assigned_provider_id is None
