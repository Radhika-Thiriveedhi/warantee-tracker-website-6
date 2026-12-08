"""Customer profile details and notification preferences."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class CustomerProfile(db.Model):
    __tablename__ = "customer_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    address_line1 = db.Column(db.String(200), default="")
    address_line2 = db.Column(db.String(200), default="")
    city = db.Column(db.String(80), default="")
    state = db.Column(db.String(80), default="")
    postal_code = db.Column(db.String(24), default="")
    country = db.Column(db.String(80), default="United States")
    preferred_contact = db.Column(db.String(20), default="email")
    reminder_days_before = db.Column(db.Integer, default=30, nullable=False)
    notes = db.Column(db.Text, default="")
    updated_at = db.Column(db.DateTime, default=_utc_now, onupdate=_utc_now, nullable=False)

    user = db.relationship("User", back_populates="customer_profile")

    @property
    def formatted_address(self) -> str:
        parts = [
            p
            for p in [
                self.address_line1,
                self.address_line2,
                self.city,
                self.state,
                self.postal_code,
                self.country,
            ]
            if p
        ]
        return ", ".join(parts) if parts else "No address added yet"

    def __repr__(self) -> str:
        return f"<CustomerProfile user_id={self.user_id}>"
