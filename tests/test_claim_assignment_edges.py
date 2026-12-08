"""Unit tests for invalid provider assignment and claim workflow boundaries."""

import pytest
from app.services.claim_service import assign_provider_to_claim, submit_claim
from tests.conftest import get_seed_actors, make_registered_product


def test_assign_missing_provider_raises_value_error(app):
    with app.app_context():
        actors = get_seed_actors()
        prod = make_registered_product(actors["customer"], actors["category"].id, serial="SN-ASG-ERR")
        claim = submit_claim(actors["customer"], prod, "Repair", "Other", "Port loose", "Loose audio jack on side panel.")
        with pytest.raises(ValueError):
            assign_provider_to_claim(claim, 999999, actors["admin"])
