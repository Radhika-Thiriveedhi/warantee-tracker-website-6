"""Product category lookup model (Laptop, Mobile, TV, Appliances, etc.)."""

from extensions import db


class ProductCategory(db.Model):
    __tablename__ = "product_categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    slug = db.Column(db.String(90), unique=True, nullable=False)
    icon = db.Column(db.String(60), default="bi-box-seam")
    default_warranty_months = db.Column(db.Integer, default=12, nullable=False)
    description = db.Column(db.String(255), default="")

    catalog_products = db.relationship(
        "Product",
        back_populates="category",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )
    registered_products = db.relationship(
        "RegisteredProduct",
        back_populates="category",
        lazy="dynamic",
    )

    def __repr__(self) -> str:
        return f"<ProductCategory {self.name}>"
