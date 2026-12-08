"""Integration tests for service history routes and role restrictions."""

from datetime import date
from app.services.service_history_service import add_service_record
from tests.conftest import get_seed_actors, login_as, make_registered_product


def test_service_history_filters_and_role_guards(client, app):
    with app.app_context():
        actors = get_seed_actors()
        p = make_registered_product(actors["customer"], actors["category"].id, serial="SN-SRE-1")
        add_service_record(p, actors["provider_user"], date.today(), "Diagnostic", "Checked board", "Cleaned contacts", labor_cost=45.0, parts_cost=15.0)
        pid = p.id

    login_as(client, "customer@test.com", "secret123")
    assert client.get(f"/service-history/?product_id={pid}").status_code == 200
    assert client.get("/service-history/add").status_code == 403

    login_as(client, "provider@test.com", "secret123")
    assert client.get("/service-history/").status_code == 200
