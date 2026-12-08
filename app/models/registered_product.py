"""Customer registered product instance with purchase and serial details."""

from datetime import datetime, timezone
from extensions import db
from app.utils.constants import (
    WARRANTY_STATUS_ACTIVE,
    WARRANTY_STATUS_EXPIRED,
    WARRANTY_STATUS_EXPIRING,
)


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class RegisteredProduct(db.Model):
    __tablename__ = "registered_products"

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    product_id = db.Column(
        db.Integer, db.ForeignKey("products.id", ondelete="SET NULL"), nullable=True
    )
    category_id = db.Column(
        db.Integer, db.ForeignKey("product_categories.id"), nullable=False, index=True
    )
    product_name = db.Column(db.String(160), nullable=False)
    brand = db.Column(db.String(100), nullable=False, index=True)
    model_number = db.Column(db.String(100), nullable=False)
    serial_number = db.Column(db.String(120), nullable=False, index=True)
    purchase_date = db.Column(db.Date, nullable=False)
    purchase_price = db.Column(db.Float, default=0.0, nullable=False)
    currency = db.Column(db.String(10), default="USD", nullable=False)
    seller_name = db.Column(db.String(150), default="")
    seller_location = db.Column(db.String(150), default="")
    invoice_number = db.Column(db.String(80), default="")
    condition = db.Column(db.String(40), default="New", nullable=False)
    product_image = db.Column(db.String(255), default="")
    notes = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=_utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_utc_now, onupdate=_utc_now, nullable=False)

    customer = db.relationship("User", back_populates="registered_products")
    catalog_product = db.relationship("Product", back_populates="registrations")
    category = db.relationship("ProductCategory", back_populates="registered_products")
    warranties = db.relationship(
        "Warranty",
        back_populates="registered_product",
        cascade="all, delete-orphan",
        order_by="Warranty.expiry_date.desc()",
    )
    documents = db.relationship(
        "Document",
        back_populates="registered_product",
        cascade="all, delete-orphan",
        order_by="Document.uploaded_at.desc()",
    )
    claims = db.relationship(
        "Claim",
        back_populates="registered_product",
        cascade="all, delete-orphan",
        order_by="Claim.submitted_at.desc()",
    )
    service_records = db.relationship(
        "ServiceRecord",
        back_populates="registered_product",
        cascade="all, delete-orphan",
        order_by="ServiceRecord.service_date.desc()",
    )

    @property
    def primary_warranty(self):
        """Return latest-expiring warranty record if any exists."""
        if not self.warranties:
            return None
        return max(self.warranties, key=lambda w: w.expiry_date)

    @property
    def warranty_status(self) -> str:
        pw = self.primary_warranty
        if not pw:
            return "No Warranty"
        return pw.computed_status()

    @property
    def days_remaining(self) -> int | None:
        pw = self.primary_warranty
        if not pw:
            return None
        return pw.days_remaining()

    @property
    def has_active_coverage(self) -> bool:
        return self.warranty_status in (WARRANTY_STATUS_ACTIVE, WARRANTY_STATUS_EXPIRING)

    @property
    def status_badge_class(self) -> str:
        st = self.warranty_status
        if st == WARRANTY_STATUS_ACTIVE:
            return "badge-sage"
        if st == WARRANTY_STATUS_EXPIRING:
            return "badge-ochre"
        if st == WARRANTY_STATUS_EXPIRED:
            return "badge-brick"
        return "badge-stone"

    def __repr__(self) -> str:
        return f"<RegisteredProduct {self.brand} {self.product_name} ({self.serial_number})>"
