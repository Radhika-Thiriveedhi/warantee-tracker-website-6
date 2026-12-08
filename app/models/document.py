"""Stored invoice, warranty certificate, and claim attachment model."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Document(db.Model):
    __tablename__ = "documents"

    id = db.Column(db.Integer, primary_key=True)
    registered_product_id = db.Column(
        db.Integer,
        db.ForeignKey("registered_products.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    claim_id = db.Column(
        db.Integer, db.ForeignKey("claims.id", ondelete="SET NULL"), nullable=True, index=True
    )
    uploaded_by_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    document_type = db.Column(db.String(60), nullable=False, default="Invoice")
    title = db.Column(db.String(160), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    stored_filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)
    mime_type = db.Column(db.String(100), default="application/octet-stream")
    file_size_bytes = db.Column(db.Integer, default=0, nullable=False)
    notes = db.Column(db.Text, default="")
    uploaded_at = db.Column(db.DateTime, default=_utc_now, nullable=False)

    registered_product = db.relationship("RegisteredProduct", back_populates="documents")
    claim = db.relationship("Claim", back_populates="documents")
    uploaded_by = db.relationship("User")

    @property
    def is_image(self) -> bool:
        return (self.mime_type or "").startswith("image/") or self.original_filename.lower().endswith(
            (".png", ".jpg", ".jpeg", ".webp")
        )

    @property
    def is_pdf(self) -> bool:
        return self.mime_type == "application/pdf" or self.original_filename.lower().endswith(".pdf")

    @property
    def human_size(self) -> str:
        size = float(self.file_size_bytes or 0)
        for unit in ("B", "KB", "MB"):
            if size < 1024.0:
                return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} GB"

    def __repr__(self) -> str:
        return f"<Document {self.document_type}: {self.title}>"
