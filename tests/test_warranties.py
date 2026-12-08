"""Warranty expiry calculation, extension, and reminder tests."""

from datetime import date, timedelta
from app.models.notification import Notification
from app.models.product_category import ProductCategory
from app.models.user import User
from app.services.product_service import register_product_with_warranty
from app.services.reminder_service import scan_and_send_expiry_reminders
from app.services.warranty_service import extend_product_warranty
from app.utils.date_helpers import calculate_expiry_date
from tests.conftest import login_as


def test_exact_warranty_expiry_math():
    # Prompt example: Purchase 08-12-2026 + 2 years -> 08-12-2028
    assert calculate_expiry_date(date(2026, 12, 8), 24) == date(2028, 12, 8)
    # Leap year edge case
    assert calculate_expiry_date(date(2024, 2, 29), 12) == date(2025, 2, 28)


def test_extended_warranty_and_reminders(client, app):
    with app.app_context():
        customer = User.query.filter_by(email="customer@test.com").first()
        cat = ProductCategory.query.first()
        # Purchase 350 days ago with 12-month warranty -> expiring in ~15 days!
        prod = register_product_with_warranty(
            customer=customer,
            category_id=cat.id,
            product_name="Studio Monitor",
            brand="Dell",
            model_number="U2723QE",
            serial_number="DELL-EXP-01",
            purchase_date=date.today() - timedelta(days=350),
            warranty_duration_months=12,
        )
        res = scan_and_send_expiry_reminders(user_id=customer.id)
        assert res["total"] == 1
        assert Notification.query.filter_by(
            user_id=customer.id, category="warranty_expiring"
        ).count() == 1

        # Second scan should not duplicate notification
        res2 = scan_and_send_expiry_reminders(user_id=customer.id)
        assert res2["total"] == 0

        # Extend coverage by 12 months
        ext = extend_product_warranty(
            registered_product=prod,
            provider_name="Dell ProSupport Plus",
            duration_months=12,
            actor_id=customer.id,
        )
        assert ext.is_extended is True
        assert ext.expiry_date > date.today() + timedelta(days=300)

    login_as(client, "customer@test.com", "secret123")
    assert client.get("/warranties/").status_code == 200
    assert client.get("/warranties/expiring-soon").status_code == 200
    api = client.get("/warranties/api/calculate?start_date=2026-12-08&months=24")
    assert api.status_code == 200
    assert api.get_json()["expiry_iso"] == "2028-12-08"
