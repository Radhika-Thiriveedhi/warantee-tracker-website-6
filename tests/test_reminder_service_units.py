"""Unit tests for expiry reminder scanning and duplicate-alert prevention."""

from datetime import date, timedelta
from app.models.notification import Notification
from app.services.reminder_service import scan_and_send_expiry_reminders
from tests.conftest import get_seed_actors, make_registered_product


def test_expiry_reminders_created_once_per_threshold(app):
    with app.app_context():
        actors = get_seed_actors()
        p_date = date.today() - timedelta(days=345)
        make_registered_product(actors["customer"], actors["category"].id, serial="SN-REM-1", months=12, purchase_date=p_date)
        first = scan_and_send_expiry_reminders(user_id=actors["customer"].id)
        second = scan_and_send_expiry_reminders(user_id=actors["customer"].id)
        assert first["total"] >= 1
        assert second["total"] == 0
        assert Notification.query.filter_by(user_id=actors["customer"].id).count() >= 1
