"""System-wide audit and activity log model."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class ActivityLog(db.Model):
    __tablename__ = "activity_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    action = db.Column(db.String(80), nullable=False, index=True)
    entity_type = db.Column(db.String(60), default="")
    entity_id = db.Column(db.Integer, nullable=True)
    description = db.Column(db.Text, nullable=False)
    ip_address = db.Column(db.String(64), default="")
    created_at = db.Column(db.DateTime, default=_utc_now, nullable=False, index=True)

    user = db.relationship("User", back_populates="activity_logs")

    def __repr__(self) -> str:
        return f"<ActivityLog {self.action}: {self.entity_type}#{self.entity_id}>"
