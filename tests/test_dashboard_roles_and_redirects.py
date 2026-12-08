"""Integration tests covering role-specific dashboard routing and unauthorized access denials."""

from tests.conftest import login_as


def test_dashboard_routing_across_customer_provider_and_admin(client):
    login_as(client, "customer@test.com", "secret123")
    assert "/dashboard/customer" in client.get("/dashboard/").headers["Location"]
    assert client.get("/dashboard/admin").status_code == 403
    assert client.get("/dashboard/provider").status_code == 403

    login_as(client, "admin@test.com", "admin123")
    assert "/dashboard/admin" in client.get("/dashboard/").headers["Location"]
    assert client.get("/dashboard/admin").status_code == 200
