from tests.conftest import login_as

def test_admin_overview_requires_admin_role(client):
    login_as(client, "customer@test.com", "secret123")
    assert client.get("/admin/api/overview").status_code == 403
    login_as(client, "admin@test.com", "admin123")
    res = client.get("/admin/api/overview")
    assert res.status_code == 200 and res.get_json()["users"] >= 4
