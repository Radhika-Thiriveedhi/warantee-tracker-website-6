from datetime import date
from app.services.service_history_service import add_service_record
from tests.conftest import get_seed_actors, login_as, make_registered_product

def test_service_history_api_list_scoped(client, app):
    with app.app_context():
        actors = get_seed_actors()
        p1 = make_registered_product(actors["customer"], actors["category"].id, serial="SN-SRV-1")
        add_service_record(p1, actors["provider_user"], date.today(), "Warranty Repair", "Fan noisy", "Replaced cooler")
    login_as(client, "customer@test.com", "secret123")
    res = client.get("/service-history/api/list")
    assert res.status_code == 200 and len(res.get_json()) == 1
