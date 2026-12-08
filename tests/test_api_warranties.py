from tests.conftest import get_seed_actors, login_as, make_registered_product

def test_warranties_api_list_and_health_score(client, app):
    with app.app_context():
        actors = get_seed_actors()
        make_registered_product(actors["customer"], actors["category"].id, serial="SN-WAR-API", months=18)
    login_as(client, "customer@test.com", "secret123")
    items = client.get("/warranties/api/list").get_json()
    assert len(items) >= 1 and "expiry_date" in items[0]
    score = client.get("/warranties/api/health-score").get_json()
    assert score["active"] >= 1 and score["health_score"] == 100
