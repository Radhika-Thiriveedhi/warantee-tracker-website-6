"""Master product catalog model for standard models & warranty defaults."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(
        db.Integer, db.ForeignKey("product_categories.id"), nullable=False
    )
    name = db.Column(db.String(150), nullable=False)
    brand = db.Column(db.String(100), nullable=False, index=True)
    model_number = db.Column(db.String(100), nullable=False)
    default_warranty_months = db.Column(db.Integer, default=12, nullable=False)
    manufacturer_support_url = db.Column(db.String(255), default="")
    manufacturer_phone = db.Column(db.String(40), default="")
    description = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=_utc_now, nullable=False)

    category = db.relationship("ProductCategory", back_populates="catalog_products")
    registrations = db.relationship("RegisteredProduct", back_populates="catalog_product")

    def __repr__(self) -> str:
        return f"<Product {self.brand} {self.name}>"
