"""Integration tests for product routes, dashboard redirects, and cross-customer isolation."""

from tests.conftest import get_seed_actors, login_as, make_registered_product


def test_product_isolation_and_dashboards(client, app):
    with app.app_context():
        actors = get_seed_actors()
        p1 = make_registered_product(actors["customer"], actors["category"].id, serial="SN-PRDE-1")
        pid = p1.id

    login_as(client, "other@test.com", "secret123")
    assert client.get(f"/products/{pid}").status_code == 403
    assert client.get(f"/products/{pid}/edit").status_code == 403
    assert client.post(f"/products/{pid}/delete").status_code == 403
    assert client.get("/products/99999").status_code == 404
    assert client.get("/products/api/catalog/99999").status_code == 404

    login_as(client, "customer@test.com", "secret123")
    assert client.get("/dashboard/", follow_redirects=True).status_code == 200
