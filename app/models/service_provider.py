"""Authorized service provider and repair workshop model."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class ServiceProvider(db.Model):
    __tablename__ = "service_providers"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=True
    )
    company_name = db.Column(db.String(150), nullable=False)
    contact_person = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(160), nullable=False, index=True)
    phone = db.Column(db.String(30), nullable=False)
    specialization = db.Column(db.String(160), nullable=False, default="General Electronics")
    supported_brands = db.Column(db.String(255), default="")
    service_city = db.Column(db.String(80), default="")
    service_state = db.Column(db.String(80), default="")
    address = db.Column(db.String(255), default="")
    certification_number = db.Column(db.String(80), default="")
    turnaround_days = db.Column(db.Integer, default=5, nullable=False)
    rating = db.Column(db.Float, default=4.7, nullable=False)
    is_verified = db.Column(db.Boolean, default=False, nullable=False)
    is_available = db.Column(db.Boolean, default=True, nullable=False)
    bio = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=_utc_now, nullable=False)

    user = db.relationship("User", back_populates="service_provider")
    assigned_claims = db.relationship(
        "Claim",
        back_populates="assigned_provider",
        lazy="dynamic",
    )
    service_records = db.relationship(
        "ServiceRecord",
        back_populates="service_provider",
        lazy="dynamic",
    )

    @property
    def brand_list(self) -> list[str]:
        if not self.supported_brands:
            return []
        return [b.strip() for b in self.supported_brands.split(",") if b.strip()]

    @property
    def active_claim_count(self) -> int:
        from app.utils.constants import (
            CLAIM_STATUS_APPROVED,
            CLAIM_STATUS_IN_PROGRESS,
            CLAIM_STATUS_SUBMITTED,
            CLAIM_STATUS_UNDER_REVIEW,
        )

        return self.assigned_claims.filter(
            db.text("status IN ('Submitted', 'Under Review', 'Approved', 'In Progress')")
        ).count()

    def __repr__(self) -> str:
        return f"<ServiceProvider {self.company_name}>"
