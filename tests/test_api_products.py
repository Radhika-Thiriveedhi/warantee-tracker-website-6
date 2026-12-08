from datetime import date
from tests.conftest import get_seed_actors, login_as, make_registered_product

def test_products_api_list_scoped(client, app):
    with app.app_context():
        actors = get_seed_actors()
        make_registered_product(actors["customer"], actors["category"].id, serial="SN-API-1")
        make_registered_product(actors["other"], actors["category"].id, serial="SN-API-OTHER")
    login_as(client, "customer@test.com", "secret123")
    res = client.get("/products/api/list")
    assert res.status_code == 200
    serials = [row["serial_number"] for row in res.get_json()]
    assert "SN-API-1" in serials and "SN-API-OTHER" not in serials
