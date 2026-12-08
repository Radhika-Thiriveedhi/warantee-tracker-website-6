"""Warranty tracking model supporting standard and extended warranties."""

from datetime import date, datetime, timezone
from extensions import db
from app.utils.constants import (
    WARRANTY_STATUS_ACTIVE,
    WARRANTY_STATUS_EXPIRED,
    WARRANTY_STATUS_EXPIRING,
)
from app.utils.date_helpers import (
    calculate_days_remaining,
    calculate_expiry_date,
    warranty_progress_percent,
)


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Warranty(db.Model):
    __tablename__ = "warranties"

    id = db.Column(db.Integer, primary_key=True)
    registered_product_id = db.Column(
        db.Integer,
        db.ForeignKey("registered_products.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    warranty_type = db.Column(db.String(60), nullable=False, default="Manufacturer")
    provider_name = db.Column(db.String(140), default="Manufacturer Standard")
    policy_number = db.Column(db.String(80), default="")
    start_date = db.Column(db.Date, nullable=False)
    duration_months = db.Column(db.Integer, nullable=False, default=12)
    expiry_date = db.Column(db.Date, nullable=False, index=True)
    coverage_details = db.Column(
        db.Text, default="Parts and labor coverage against manufacturing defects."
    )
    deductible_amount = db.Column(db.Float, default=0.0, nullable=False)
    is_extended = db.Column(db.Boolean, default=False, nullable=False)
    status = db.Column(db.String(30), default=WARRANTY_STATUS_ACTIVE, nullable=False)
    reminder_sent_30 = db.Column(db.Boolean, default=False, nullable=False)
    reminder_sent_7 = db.Column(db.Boolean, default=False, nullable=False)
    notes = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=_utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_utc_now, onupdate=_utc_now, nullable=False)

    registered_product = db.relationship("RegisteredProduct", back_populates="warranties")
    claims = db.relationship("Claim", back_populates="warranty")

    def sync_expiry_and_status(self, threshold_days: int = 30) -> None:
        """Recalculate expiry_date from start_date + duration_months and sync status."""
        if self.start_date and self.duration_months:
            self.expiry_date = calculate_expiry_date(self.start_date, int(self.duration_months))
        self.status = self.computed_status(threshold_days=threshold_days)

    def days_remaining(self, as_of: date | None = None) -> int:
        return calculate_days_remaining(self.expiry_date, as_of=as_of)

    def progress_percent(self, as_of: date | None = None) -> int:
        return warranty_progress_percent(self.start_date, self.expiry_date, as_of=as_of)

    def computed_status(self, as_of: date | None = None, threshold_days: int = 30) -> str:
        days = self.days_remaining(as_of=as_of)
        if days < 0:
            return WARRANTY_STATUS_EXPIRED
        if days <= threshold_days:
            return WARRANTY_STATUS_EXPIRING
        return WARRANTY_STATUS_ACTIVE

    @property
    def is_active_today(self) -> bool:
        return self.days_remaining() >= 0

    def __repr__(self) -> str:
        return f"<Warranty {self.warranty_type} exp={self.expiry_date}>"
