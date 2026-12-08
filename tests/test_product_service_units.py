"""Unit tests for registered product search, update, and deletion cleanup."""

from datetime import date, timedelta
from app.services.product_service import delete_registered_product, search_registered_products, update_registered_product
from tests.conftest import get_seed_actors, make_registered_product


def test_product_search_update_and_delete(app):
    with app.app_context():
        actors = get_seed_actors()
        p = make_registered_product(actors["customer"], actors["category"].id, brand="Apple", product_name="MacBook Pro", serial="SN-MBP-99", months=24)
        update_registered_product(p, actors["customer"], actors["category"].id, "MacBook Pro M4", "Apple", "A3112", "SN-MBP-99", date.today(), 1999.0)
        assert len(search_registered_products(actors["customer"], query_text="A3112")) == 1
        assert len(search_registered_products(actors["customer"], warranty_status="Active")) == 1
        assert len(search_registered_products(actors["other"], query_text="MacBook")) == 0
        delete_registered_product(p, actors["customer"])
        assert len(search_registered_products(actors["customer"], query_text="SN-MBP-99")) == 0
