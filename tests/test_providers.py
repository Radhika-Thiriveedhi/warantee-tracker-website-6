"""Service provider acceptance, rejection, and status transition tests."""

from extensions import db
from app.models.claim import Claim
from app.models.service_provider import ServiceProvider
from app.services.claim_service import submit_claim
from tests.conftest import get_seed_actors, login_as, make_registered_product


def test_provider_accept_and_progress_claim(client, app):
    with app.app_context():
        actors = get_seed_actors()
        customer, sp = actors["customer"], actors["provider"]
        prod = make_registered_product(customer, actors["category"].id, brand="Dell", product_name="XPS 15", serial="DELL-PRV-11", months=24)
        claim = submit_claim(
            customer=customer,
            registered_product=prod,
            claim_type="Repair",
            issue_category="Battery / Power",
            issue_title="Battery fails to hold charge",
            issue_description="Shuts down immediately when AC adapter is unplugged.",
            preferred_provider_id=sp.id,
        )
        cid = claim.id

    login_as(client, "provider@test.com", "secret123")
    assert client.get("/providers/claims").status_code == 200

    # Accept assignment
    acc = client.post(
        f"/providers/claims/{cid}/respond",
        data={"decision": "accept"},
        follow_redirects=True,
    )
    assert acc.status_code == 200

    # Transition to Approved -> In Progress
    upd = client.post(
        f"/providers/claims/{cid}/update",
        data={
            "provider_decision": "Accepted",
            "status": "Approved",
            "estimated_cost": "180.00",
            "covered_amount": "180.00",
            "notes": "Warranty battery swap approved.",
        },
        follow_redirects=True,
    )
    assert upd.status_code == 200

    with app.app_context():
        c = db.session.get(Claim, cid)
        assert c.status == "Approved"
        assert c.provider_decision == "Accepted"
        assert len(c.status_history) >= 3


def test_admin_verify_provider_and_routes(client, app):
    login_as(client, "admin@test.com", "admin123")
    assert client.get("/dashboard/admin").status_code == 200
    assert client.get("/admin/users").status_code == 200
    assert client.get("/admin/products").status_code == 200
    assert client.get("/admin/providers").status_code == 200
    assert client.get("/admin/claims").status_code == 200
    assert client.get("/admin/activity-logs").status_code == 200

    with app.app_context():
        sp = ServiceProvider.query.first()
        sp_id = sp.id

    toggle = client.post(f"/admin/providers/{sp_id}/verify", follow_redirects=True)
    assert toggle.status_code == 200
    with app.app_context():
        assert db.session.get(ServiceProvider, sp_id).is_verified is False

    # Restore verification
    client.post(f"/admin/providers/{sp_id}/verify", follow_redirects=True)
    with app.app_context():
        assert db.session.get(ServiceProvider, sp_id).is_verified is True
