"""Dashboard KPI rendering tests for customer and provider views."""

from tests.conftest import get_seed_actors, login_as, make_registered_product


def test_customer_and_provider_dashboard_render_cards(client, app):
    with app.app_context():
        actors = get_seed_actors()
        make_registered_product(actors["customer"], actors["category"].id, product_name="ThinkPad Dash99", serial="SN-C1-DASH")
    login_as(client, "customer@test.com", "secret123")
    cust_page = client.get("/dashboard/customer")
    assert cust_page.status_code == 200 and b"ThinkPad Dash99" in cust_page.data
    login_as(client, "provider@test.com", "secret123")
    assert "/dashboard/provider" in client.get("/dashboard/").headers["Location"]
