"""Integration tests for warranty calculator API, expiring filters, and cross-user isolation."""

from tests.conftest import get_seed_actors, login_as, make_registered_product


def test_warranty_routes_and_calculator_edges(client, app):
    with app.app_context():
        actors = get_seed_actors()
        prod = make_registered_product(actors["customer"], actors["category"].id, serial="SN-WRE-1")
        wid = prod.primary_warranty.id

    calc_ok = client.get("/warranties/api/calculate?start_date=2026-01-15&months=12")
    assert calc_ok.status_code == 200 and calc_ok.get_json()["expiry_iso"] == "2027-01-15"
    calc_bad = client.get("/warranties/api/calculate?start_date=invalid")
    assert calc_bad.status_code == 400

    login_as(client, "other@test.com", "secret123")
    assert client.get(f"/warranties/{wid}").status_code == 403
    assert client.get("/warranties/99999").status_code == 404

    login_as(client, "customer@test.com", "secret123")
    assert client.get("/warranties/expiring-soon?days=60").status_code == 200
    assert client.get("/warranties/expired").status_code == 200
    assert client.post("/warranties/run-reminders", follow_redirects=True).status_code == 200
