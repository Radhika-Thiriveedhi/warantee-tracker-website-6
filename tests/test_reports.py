"""Analytics dashboards and CSV/PDF export generation tests."""

from datetime import date
from app.models.product_category import ProductCategory
from app.models.service_provider import ServiceProvider
from app.models.user import User
from app.services.claim_service import submit_claim
from app.services.product_service import register_product_with_warranty
from tests.conftest import login_as


def test_reports_views_and_csv_pdf_exports(client, app):
    with app.app_context():
        customer = User.query.filter_by(email="customer@test.com").first()
        cat = ProductCategory.query.first()
        sp = ServiceProvider.query.first()
        prod = register_product_with_warranty(
            customer=customer,
            category_id=cat.id,
            product_name="Yoga Pro 9",
            brand="Lenovo",
            model_number="YP9",
            serial_number="LEN-REP-09",
            purchase_date=date.today(),
            purchase_price=1450.0,
            warranty_duration_months=24,
        )
        submit_claim(
            customer=customer,
            registered_product=prod,
            claim_type="Repair",
            issue_category="Display / Screen",
            issue_title="Touchscreen dead zone",
            issue_description="Lower corner does not register touch gestures.",
            preferred_provider_id=sp.id,
        )

    login_as(client, "customer@test.com", "secret123")
    assert client.get("/reports/").status_code == 200
    assert client.get("/reports/warranties").status_code == 200
    assert client.get("/reports/claims").status_code == 200
    assert client.get("/reports/services").status_code == 200

    api = client.get("/reports/api/summary")
    assert api.status_code == 200
    assert api.get_json()["warranty_counts"]["Active"] == 1

    csv_w = client.get("/reports/export/warranties/csv")
    assert csv_w.status_code == 200
    assert b"LEN-REP-09" in csv_w.data

    pdf_w = client.get("/reports/export/warranties/pdf")
    assert pdf_w.status_code == 200
    assert pdf_w.data.startswith(b"%PDF")

    csv_c = client.get("/reports/export/claims/csv")
    assert csv_c.status_code == 200
    assert b"Touchscreen dead zone" in csv_c.data

    pdf_s = client.get("/reports/export/services/pdf")
    assert pdf_s.status_code == 200
    assert pdf_s.data.startswith(b"%PDF")
