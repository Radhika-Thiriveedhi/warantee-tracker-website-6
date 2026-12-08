from tests.conftest import login_as

def test_providers_api_list_verified_only_for_customers(client):
    login_as(client, "customer@test.com", "secret123")
    res = client.get("/providers/api/list")
    assert res.status_code == 200
    rows = res.get_json()
    assert len(rows) >= 1 and all(r["is_verified"] for r in rows)
