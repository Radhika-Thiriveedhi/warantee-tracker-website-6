"""Unit tests for claim SLA evaluation and portfolio warranty health scoring."""

from datetime import datetime, timedelta
from types import SimpleNamespace
from app.utils.sla import calculate_warranty_health_score, compute_claim_sla_status


def test_claim_sla_open_and_closed_states():
    now = datetime(2026, 6, 10, 12, 0, 0)
    on_track = SimpleNamespace(priority="High", is_open=True, submitted_at=now - timedelta(hours=10), updated_at=now, resolved_at=None)
    due_soon = SimpleNamespace(priority="Urgent", is_open=True, submitted_at=now - timedelta(hours=18), updated_at=now, resolved_at=None)
    breached = SimpleNamespace(priority="Urgent", is_open=True, submitted_at=now - timedelta(hours=30), updated_at=now, resolved_at=None)
    closed_met = SimpleNamespace(priority="Medium", is_open=False, submitted_at=now - timedelta(hours=20), updated_at=now, resolved_at=now)
    assert compute_claim_sla_status(on_track, now=now)["state"] == "On Track"
    assert compute_claim_sla_status(due_soon, now=now)["state"] == "Due Soon"
    assert compute_claim_sla_status(breached, now=now)["state"] == "Breached"
    assert compute_claim_sla_status(closed_met, now=now)["within_sla"] is True


def test_warranty_health_score_bounds():
    assert calculate_warranty_health_score(0, 0, 0) == 100
    assert calculate_warranty_health_score(4, 0, 0) == 100
    assert calculate_warranty_health_score(1, 1, 2) == 38
    assert calculate_warranty_health_score(0, 0, 5) == 0
