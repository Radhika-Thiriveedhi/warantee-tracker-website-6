"""Tests verifying cross-customer access restrictions on warranty add/extend forms."""

from tests.conftest import get_seed_actors, login_as, make_registered_product


def test_customer_cannot_extend_other_users_warranty(client, app):
    with app.app_context():
        actors = get_seed_actors()
        other_prod = make_registered_product(actors["other"], actors["category"].id, serial="SN-WEXT-OTHER")
        opid = other_prod.id

    login_as(client, "customer@test.com", "secret123")
    assert client.get(f"/warranties/extend/{opid}").status_code == 403
