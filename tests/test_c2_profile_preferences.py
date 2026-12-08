"""Customer reminder day preference persistence tests."""

from tests.conftest import get_seed_actors, login_as


def test_customer_reminder_days_preference_persists(client, app):
    login_as(client, "customer@test.com", "secret123")
    client.post("/profile/edit", data={"full_name": "Test Customer", "preferred_contact": "phone", "reminder_days_before": "45"}, follow_redirects=True)
    with app.app_context():
        prof = get_seed_actors()["customer"].customer_profile
        assert prof.preferred_contact == "phone" and prof.reminder_days_before == 45
