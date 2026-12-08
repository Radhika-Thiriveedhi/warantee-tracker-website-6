"""Exact hour threshold boundary tests for SLA evaluator."""

from datetime import datetime, timedelta
from types import SimpleNamespace
from app.utils.sla import compute_claim_sla_status


def test_sla_exact_due_soon_and_unknown_priority_fallback():
    now = datetime(2026, 7, 1, 12, 0, 0)
    exact_12h = SimpleNamespace(priority="Urgent", is_open=True, submitted_at=now - timedelta(hours=12), updated_at=now, resolved_at=None)
    fallback = SimpleNamespace(priority="Custom", is_open=True, submitted_at=now - timedelta(hours=2), updated_at=now, resolved_at=None)
    res_12 = compute_claim_sla_status(exact_12h, now=now)
    assert res_12["state"] == "Due Soon" and res_12["within_sla"] is True
    res_fb = compute_claim_sla_status(fallback, now=now)
    assert res_fb["target_hours"] == 96 and res_fb["state"] == "On Track"
