"""Repair and replacement warranty claim model."""

from datetime import datetime, timezone
from extensions import db
from app.utils.constants import (
    CLAIM_STATUS_APPROVED,
    CLAIM_STATUS_CANCELLED,
    CLAIM_STATUS_IN_PROGRESS,
    CLAIM_STATUS_REJECTED,
    CLAIM_STATUS_RESOLVED,
    CLAIM_STATUS_SUBMITTED,
    CLAIM_STATUS_UNDER_REVIEW,
    CLAIM_WORKFLOW_STEPS,
)


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Claim(db.Model):
    __tablename__ = "claims"

    id = db.Column(db.Integer, primary_key=True)
    claim_number = db.Column(db.String(40), unique=True, nullable=False, index=True)
    registered_product_id = db.Column(
        db.Integer,
        db.ForeignKey("registered_products.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    warranty_id = db.Column(
        db.Integer, db.ForeignKey("warranties.id", ondelete="SET NULL"), nullable=True
    )
    customer_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    assigned_provider_id = db.Column(
        db.Integer,
        db.ForeignKey("service_providers.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    claim_type = db.Column(db.String(40), nullable=False, default="Repair")
    issue_category = db.Column(db.String(80), nullable=False, default="Hardware Failure")
    issue_title = db.Column(db.String(180), nullable=False)
    issue_description = db.Column(db.Text, nullable=False)
    priority = db.Column(db.String(20), nullable=False, default="Medium")
    status = db.Column(
        db.String(40), nullable=False, default=CLAIM_STATUS_SUBMITTED, index=True
    )
    provider_decision = db.Column(db.String(30), nullable=False, default="Pending")
    rejection_reason = db.Column(db.Text, default="")
    estimated_cost = db.Column(db.Float, default=0.0, nullable=False)
    covered_amount = db.Column(db.Float, default=0.0, nullable=False)
    resolution_summary = db.Column(db.Text, default="")
    submitted_at = db.Column(db.DateTime, default=_utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_utc_now, onupdate=_utc_now, nullable=False)
    resolved_at = db.Column(db.DateTime, nullable=True)

    registered_product = db.relationship("RegisteredProduct", back_populates="claims")
    warranty = db.relationship("Warranty", back_populates="claims")
    customer = db.relationship(
        "User", back_populates="claims", foreign_keys=[customer_id]
    )
    assigned_provider = db.relationship(
        "ServiceProvider", back_populates="assigned_claims"
    )
    status_history = db.relationship(
        "ClaimStatusHistory",
        back_populates="claim",
        cascade="all, delete-orphan",
        order_by="ClaimStatusHistory.created_at.asc()",
    )
    documents = db.relationship("Document", back_populates="claim")
    service_records = db.relationship(
        "ServiceRecord",
        back_populates="claim",
        order_by="ServiceRecord.service_date.desc()",
    )

    @property
    def status_badge_class(self) -> str:
        mapping = {
            CLAIM_STATUS_SUBMITTED: "badge-stone",
            CLAIM_STATUS_UNDER_REVIEW: "badge-ochre",
            CLAIM_STATUS_APPROVED: "badge-sage-soft",
            CLAIM_STATUS_IN_PROGRESS: "badge-amber",
            CLAIM_STATUS_RESOLVED: "badge-sage",
            CLAIM_STATUS_REJECTED: "badge-brick",
            CLAIM_STATUS_CANCELLED: "badge-stone",
        }
        return mapping.get(self.status, "badge-stone")

    @property
    def workflow_step_index(self) -> int:
        if self.status in CLAIM_WORKFLOW_STEPS:
            return CLAIM_WORKFLOW_STEPS.index(self.status)
        return -1

    @property
    def is_open(self) -> bool:
        return self.status not in (
            CLAIM_STATUS_RESOLVED,
            CLAIM_STATUS_REJECTED,
            CLAIM_STATUS_CANCELLED,
        )

    def __repr__(self) -> str:
        return f"<Claim {self.claim_number} ({self.status})>"
