"""Claim SLA target calculation and warranty coverage health scoring."""

from datetime import datetime, timezone

CLAIM_SLA_HOURS = {
    "Urgent": 24,
    "High": 48,
    "Medium": 96,
    "Low": 168,
}


def compute_claim_sla_status(claim, now: datetime | None = None) -> dict:
    """Compute elapsed hours, SLA target window, and breach status for a Claim."""
    ref = now or datetime.now(timezone.utc).replace(tzinfo=None)
    target_hours = CLAIM_SLA_HOURS.get(claim.priority or "Medium", 96)
    if not claim.is_open:
        end_time = claim.resolved_at or claim.updated_at or ref
        elapsed = max(0.0, (end_time - claim.submitted_at).total_seconds() / 3600.0)
        return {
            "target_hours": target_hours,
            "elapsed_hours": round(elapsed, 1),
            "within_sla": elapsed <= target_hours,
            "state": "Met" if elapsed <= target_hours else "Exceeded",
        }

    elapsed = max(0.0, (ref - claim.submitted_at).total_seconds() / 3600.0)
    remaining = target_hours - elapsed
    state = "Breached" if remaining < 0 else ("Due Soon" if remaining <= 12 else "On Track")
    return {
        "target_hours": target_hours,
        "elapsed_hours": round(elapsed, 1),
        "remaining_hours": round(remaining, 1),
        "within_sla": remaining >= 0,
        "state": state,
    }


def calculate_warranty_health_score(active_count: int, expiring_count: int, expired_count: int) -> int:
    """Return portfolio warranty readiness score (0-100)."""
    total = active_count + expiring_count + expired_count
    if total <= 0:
        return 100
    weighted = active_count * 1.0 + expiring_count * 0.5
    return max(0, min(100, int(round((weighted / total) * 100))))
