"""Tests verifying provider verification toggling and accreditation field persistence."""

from tests.conftest import get_seed_actors, login_as


def test_admin_toggles_verification_and_partner_updates_accreditation(client, app):
    with app.app_context():
        sp_id = get_seed_actors()["provider"].id

    login_as(client, "admin@test.com", "admin123")
    res = client.post(f"/admin/providers/{sp_id}/verify", follow_redirects=True)
    assert res.status_code == 200 and b"unverified" in res.data
    res2 = client.post(f"/admin/providers/{sp_id}/verify", follow_redirects=True)
    assert res2.status_code == 200 and b"verified" in res2.data

    login_as(client, "provider@test.com", "secret123")
    upd = client.post(
        "/profile/edit",
        data={
            "full_name": "Test Technician",
            "company_name": "Test Repair Lab",
            "certification_number": "CERT-9988-TX",
            "turnaround_days": "3",
        },
        follow_redirects=True,
    )
    assert upd.status_code == 200 and b"Profile saved successfully" in upd.data
    with app.app_context():
        assert get_seed_actors()["provider"].certification_number == "CERT-9988-TX"
