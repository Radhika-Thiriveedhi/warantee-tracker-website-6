from app.services.claim_service import submit_claim
from tests.conftest import get_seed_actors, login_as, make_registered_product

def test_claims_api_list_includes_sla_metadata(client, app):
    with app.app_context():
        actors = get_seed_actors()
        p1 = make_registered_product(actors["customer"], actors["category"].id, serial="SN-CLM-API1")
        p2 = make_registered_product(actors["other"], actors["category"].id, serial="SN-CLM-API2")
        submit_claim(actors["customer"], p1, "Repair", "Hardware Failure", "Trackpad issue", "Trackpad clicks intermittently.", priority="High")
        submit_claim(actors["other"], p2, "Repair", "Battery / Power", "Other secret", "Secret description hidden from other user.")
    login_as(client, "customer@test.com", "secret123")
    res = client.get("/claims/api/list")
    assert res.status_code == 200
    data = res.get_json()
    assert len(data) == 1 and data[0]["priority"] == "High" and "state" in data[0]["sla"]
