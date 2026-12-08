"""Integration tests for admin user/provider/category/catalog management and role protection."""

from tests.conftest import login_as


def test_admin_console_views_and_mutations(client):
    login_as(client, "customer@test.com", "secret123")
    for url in ("/admin/users", "/admin/products", "/admin/providers", "/admin/claims", "/admin/activity-logs"):
        assert client.get(url).status_code == 403

    login_as(client, "admin@test.com", "admin123")
    for url in ("/admin/users", "/admin/products", "/admin/providers", "/admin/claims", "/admin/activity-logs"):
        assert client.get(url).status_code == 200

    res = client.post("/admin/categories/add", data={"name": "Smart Watches", "default_warranty_months": "12"}, follow_redirects=True)
    assert res.status_code == 200 and b"Smart Watches" in res.data
    res2 = client.post("/admin/catalog/add", data={"category_id": "1", "name": "XPS 15", "brand": "Dell", "model_number": "9530", "default_warranty_months": "12"}, follow_redirects=True)
    assert res2.status_code == 200 and b"XPS 15" in res2.data
