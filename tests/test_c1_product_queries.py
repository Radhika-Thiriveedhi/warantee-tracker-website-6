"""Combined filter query tests for registered products."""

from datetime import date, timedelta
from app.services.product_service import search_registered_products
from tests.conftest import get_seed_actors, make_registered_product


def test_combined_brand_category_and_status_search(app):
    with app.app_context():
        actors = get_seed_actors()
        make_registered_product(actors["customer"], actors["category"].id, brand="Dell", product_name="Latitude 7440", serial="SN-C1-DEL1", months=24)
        make_registered_product(actors["customer"], actors["category"].id, brand="HP", product_name="EliteBook", serial="SN-C1-HP1", purchase_date=date.today() - timedelta(days=400), months=12)
        found = search_registered_products(actors["customer"], query_text="Latitude", category_id=actors["category"].id, warranty_status="Active")
        assert [p.serial_number for p in found] == ["SN-C1-DEL1"]
        expired = search_registered_products(actors["customer"], warranty_status="Expired")
        assert any(p.serial_number == "SN-C1-HP1" for p in expired)
