"""Integration tests for service provider directory filtering, detail view, and claim tabs."""

from app.services.claim_service import submit_claim
from tests.conftest import get_seed_actors, login_as, make_registered_product


def test_provider_directory_and_tab_filters(client, app):
    with app.app_context():
        actors = get_seed_actors()
        p = make_registered_product(actors["customer"], actors["category"].id, serial="SN-PRE-1")
        submit_claim(actors["customer"], p, "Repair", "Motor / Mechanical", "Noise", "Loud fan rattle on boot.")
        sp_id = actors["provider"].id

    login_as(client, "customer@test.com", "secret123")
    assert client.get("/providers/?city=Austin&q=Repair").status_code == 200
    assert client.get(f"/providers/{sp_id}").status_code == 200
    assert client.get("/providers/99999").status_code == 404
    assert client.get("/providers/claims").status_code == 403

    login_as(client, "provider@test.com", "provider123") if False else login_as(client, "provider@test.com", "secret123")
    for tab in ("all", "pending", "active", "resolved"):
        assert client.get(f"/providers/claims?tab={tab}").status_code == 200
    assert client.get("/dashboard/provider").status_code == 200
