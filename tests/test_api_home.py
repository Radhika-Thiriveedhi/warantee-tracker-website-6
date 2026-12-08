def test_home_health_and_stats_endpoints(client):
    h = client.get("/health")
    assert h.status_code == 200 and h.get_json()["app"] == "ClaimMate"
    s = client.get("/api/stats")
    assert s.status_code == 200
    payload = s.get_json()
    assert payload["service"] == "ClaimMate"
    assert payload["categories"] >= 1 and payload["verified_providers"] >= 1
