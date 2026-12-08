"""Registered product CRUD and isolation tests."""

from datetime import date
import io
from app.models.product_category import ProductCategory
from app.models.registered_product import RegisteredProduct
from tests.conftest import login_as


def test_register_edit_and_delete_product(client, app):
    login_as(client, "customer@test.com", "secret123")

    with app.app_context():
        cat = ProductCategory.query.first()
        cat_id = cat.id

    res = client.post(
        "/products/register",
        data={
            "catalog_product_id": 0,
            "category_id": cat_id,
            "product_name": "ThinkPad X1",
            "brand": "Lenovo",
            "model_number": "21KC",
            "serial_number": "SN-998877",
            "purchase_date": "2026-12-08",
            "purchase_price": "1599.00",
            "seller_name": "Lenovo Direct",
            "invoice_number": "INV-1001",
            "condition": "New",
            "warranty_type": "Manufacturer",
            "warranty_provider": "Lenovo Care",
            "warranty_duration_months": 24,
            "invoice_file": (io.BytesIO(b"%PDF-1.4 test invoice"), "invoice.pdf"),
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert res.status_code == 200

    with app.app_context():
        prod = RegisteredProduct.query.filter_by(serial_number="SN-998877").first()
        assert prod is not None
        assert prod.primary_warranty.expiry_date == date(2028, 12, 8)
        assert len(prod.documents) == 1
        pid = prod.id

    # Edit product
    edit_res = client.post(
        f"/products/{pid}/edit",
        data={
            "category_id": cat_id,
            "product_name": "ThinkPad X1 Gen 12",
            "brand": "Lenovo",
            "model_number": "21KC",
            "serial_number": "SN-998877",
            "purchase_date": "2026-12-08",
            "purchase_price": "1649.00",
            "condition": "New",
        },
        follow_redirects=True,
    )
    assert edit_res.status_code == 200
    assert b"ThinkPad X1 Gen 12" in edit_res.data

    # Other customer cannot view or delete
    client.get("/auth/logout")
    login_as(client, "other@test.com", "secret123")
    assert client.get(f"/products/{pid}").status_code == 403
    assert client.post(f"/products/{pid}/delete").status_code == 403

    # Owner deletes cleanly
    client.get("/auth/logout")
    login_as(client, "customer@test.com", "secret123")
    del_res = client.post(f"/products/{pid}/delete", follow_redirects=True)
    assert del_res.status_code == 200
    with app.app_context():
        assert RegisteredProduct.query.filter_by(id=pid).first() is None
