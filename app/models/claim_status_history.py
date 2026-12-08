"""Audit trail of status transitions on a claim."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class ClaimStatusHistory(db.Model):
    __tablename__ = "claim_status_history"

    id = db.Column(db.Integer, primary_key=True)
    claim_id = db.Column(
        db.Integer, db.ForeignKey("claims.id", ondelete="CASCADE"), nullable=False, index=True
    )
    old_status = db.Column(db.String(40), default="")
    new_status = db.Column(db.String(40), nullable=False)
    changed_by_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    notes = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=_utc_now, nullable=False)

    claim = db.relationship("Claim", back_populates="status_history")
    changed_by = db.relationship("User")

    def __repr__(self) -> str:
        return f"<ClaimStatusHistory claim={self.claim_id} {self.old_status}->{self.new_status}>"
