"""Tests verifying master catalog quick-fill JSON endpoint schema and auth protection."""

from app.models.product import Product
from extensions import db
from tests.conftest import get_seed_actors, login_as


def test_catalog_item_json_endpoint(client, app):
    assert client.get("/products/api/catalog/1").status_code in (302, 401)
    with app.app_context():
        cat = get_seed_actors()["category"]
        item = Product(category_id=cat.id, name="Precision 5680", brand="Dell", model_number="P5680", default_warranty_months=36)
        db.session.add(item)
        db.session.commit()
        cid = item.id

    login_as(client, "customer@test.com", "secret123")
    res = client.get(f"/products/api/catalog/{cid}")
    assert res.status_code == 200
    payload = res.get_json()
    assert payload["brand"] == "Dell" and payload["default_warranty_months"] == 36
