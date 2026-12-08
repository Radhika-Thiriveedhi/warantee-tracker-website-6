"""Automated Flask blueprint, public route, and JSON health verification script."""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from extensions import db


def run_verification() -> None:
    """Verify ClaimMate app factory, registered blueprints, and core public/API responses."""
    application = create_app("testing")
    with application.app_context():
        db.create_all()
        from app.seed import seed_demo_data

        seed_demo_data(force=False)
        bp_names = sorted(application.blueprints.keys())
        print(f"[1/3] Registered {len(bp_names)} blueprints: {', '.join(bp_names)}")
        assert len(bp_names) == 13, f"Expected 13 blueprints, got {len(bp_names)}"

        client = application.test_client()
        for path in ("/", "/about", "/contact", "/health", "/api/stats", "/auth/login", "/auth/register"):
            resp = client.get(path)
            assert resp.status_code == 200, f"GET {path} returned {resp.status_code}"
            print(f"  - {path:<20} [HTTP {resp.status_code}] OK")

        health_json = client.get("/health").get_json()
        stats_json = client.get("/api/stats").get_json()
        assert health_json["status"] == "ok"
        assert stats_json["service"] == "ClaimMate"
        print(f"[2/3] Health & stats verified: {health_json} | {stats_json}")
        print("[3/3] All ClaimMate platform checks passed.")


if __name__ == "__main__":
    run_verification()
