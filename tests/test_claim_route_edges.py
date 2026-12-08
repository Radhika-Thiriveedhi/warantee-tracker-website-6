"""Edge and negative route tests for claim submission, cancellation, history, and assignment."""

from app.services.claim_service import submit_claim
from tests.conftest import get_seed_actors, login_as, make_registered_product


def test_claim_route_404_cross_tenant_and_assignment(client, app):
    with app.app_context():
        actors = get_seed_actors()
        p1 = make_registered_product(actors["customer"], actors["category"].id, serial="SN-CRE-1")
        claim = submit_claim(actors["customer"], p1, "Repair", "Software / Firmware", "BIOS boot loop", "Device restarts continuously during boot.")
        cid = claim.id
        sp_id = actors["provider"].id

    login_as(client, "other@test.com", "secret123")
    assert client.get(f"/claims/{cid}").status_code == 403
    assert client.post(f"/claims/{cid}/cancel").status_code == 403
    assert client.get("/claims/99999").status_code == 404

    login_as(client, "admin@test.com", "admin123")
    assert client.get(f"/claims/{cid}/history").status_code == 200
    res = client.post(f"/claims/{cid}/assign", data={"assigned_provider_id": str(sp_id), "notes": "Priority triage"}, follow_redirects=True)
    assert res.status_code == 200 and b"Priority triage" in res.data
