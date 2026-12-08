"""Detailed repair, replacement, and maintenance service record model."""

from datetime import date, datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class ServiceRecord(db.Model):
    __tablename__ = "service_records"

    id = db.Column(db.Integer, primary_key=True)
    claim_id = db.Column(
        db.Integer, db.ForeignKey("claims.id", ondelete="SET NULL"), nullable=True, index=True
    )
    registered_product_id = db.Column(
        db.Integer,
        db.ForeignKey("registered_products.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    service_provider_id = db.Column(
        db.Integer,
        db.ForeignKey("service_providers.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    performed_by_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    service_date = db.Column(db.Date, default=date.today, nullable=False)
    service_type = db.Column(db.String(80), nullable=False, default="Warranty Repair")
    diagnosis = db.Column(db.Text, nullable=False)
    work_performed = db.Column(db.Text, nullable=False)
    parts_replaced = db.Column(db.String(255), default="")
    labor_cost = db.Column(db.Float, default=0.0, nullable=False)
    parts_cost = db.Column(db.Float, default=0.0, nullable=False)
    total_cost = db.Column(db.Float, default=0.0, nullable=False)
    covered_by_warranty = db.Column(db.Boolean, default=True, nullable=False)
    technician_name = db.Column(db.String(120), default="")
    warranty_on_repair_days = db.Column(db.Integer, default=90, nullable=False)
    next_service_date = db.Column(db.Date, nullable=True)
    completion_notes = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=_utc_now, nullable=False)

    claim = db.relationship("Claim", back_populates="service_records")
    registered_product = db.relationship(
        "RegisteredProduct", back_populates="service_records"
    )
    service_provider = db.relationship(
        "ServiceProvider", back_populates="service_records"
    )
    performed_by = db.relationship("User")

    def compute_total(self) -> float:
        self.total_cost = round(float(self.labor_cost or 0.0) + float(self.parts_cost or 0.0), 2)
        return self.total_cost

    def __repr__(self) -> str:
        return f"<ServiceRecord {self.service_type} product={self.registered_product_id}>"
