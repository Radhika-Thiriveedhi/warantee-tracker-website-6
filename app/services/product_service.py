"""Product registration, editing, deletion, and search service."""

from datetime import date
from flask import url_for
from extensions import db
from app.models.registered_product import RegisteredProduct
from app.services.document_service import store_document
from app.services.notification_service import create_notification, log_activity
from app.services.warranty_service import create_warranty
from app.utils.constants import ALLOWED_IMAGE_EXTENSIONS
from app.utils.date_helpers import format_date_human
from app.utils.file_handler import delete_uploaded_file, save_uploaded_file


def _populate_product_attributes(product: RegisteredProduct, attrs: dict) -> None:
    """Assign normalized metadata fields onto a RegisteredProduct model instance."""
    product.category_id = attrs["category_id"]
    product.product_name = attrs["product_name"].strip()
    product.brand = attrs["brand"].strip()
    product.model_number = attrs["model_number"].strip()
    product.serial_number = attrs["serial_number"].strip()
    product.purchase_date = attrs["purchase_date"]
    product.purchase_price = float(attrs.get("purchase_price") or 0.0)
    product.seller_name = (attrs.get("seller_name") or "").strip()
    product.seller_location = (attrs.get("seller_location") or "").strip()
    product.invoice_number = (attrs.get("invoice_number") or "").strip()
    product.condition = attrs.get("condition") or "New"
    product.notes = (attrs.get("notes") or "").strip()


def register_product_with_warranty(
    customer,
    category_id: int,
    product_name: str,
    brand: str,
    model_number: str,
    serial_number: str,
    purchase_date: date,
    purchase_price: float = 0.0,
    seller_name: str = "",
    seller_location: str = "",
    invoice_number: str = "",
    condition: str = "New",
    notes: str = "",
    catalog_product_id: int | None = None,
    warranty_type: str = "Manufacturer",
    warranty_provider: str = "Manufacturer Standard",
    warranty_duration_months: int = 12,
    warranty_policy_number: str = "",
    invoice_file=None,
    product_image_file=None,
) -> RegisteredProduct:
    """Register a product, compute its initial warranty, and attach optional files."""
    image_rel_path = ""
    if product_image_file and getattr(product_image_file, "filename", ""):
        img_meta = save_uploaded_file(
            product_image_file,
            subfolder="product_images",
            allowed_extensions=ALLOWED_IMAGE_EXTENSIONS,
        )
        image_rel_path = img_meta["relative_path"]

    product = RegisteredProduct(
        customer_id=customer.id,
        product_id=catalog_product_id if catalog_product_id and catalog_product_id > 0 else None,
        product_image=image_rel_path,
    )
    _populate_product_attributes(product, {
        "category_id": category_id, "product_name": product_name, "brand": brand,
        "model_number": model_number, "serial_number": serial_number, "purchase_date": purchase_date,
        "purchase_price": purchase_price, "seller_name": seller_name, "seller_location": seller_location,
        "invoice_number": invoice_number, "condition": condition, "notes": notes,
    })
    db.session.add(product)
    db.session.flush()

    warranty = create_warranty(
        registered_product=product,
        warranty_type=warranty_type or "Manufacturer",
        provider_name=warranty_provider or f"{brand.strip()} Warranty",
        start_date=purchase_date,
        duration_months=int(warranty_duration_months or 12),
        policy_number=warranty_policy_number or "",
        actor_id=customer.id,
        commit=False,
    )

    if invoice_file and getattr(invoice_file, "filename", ""):
        store_document(
            registered_product=product,
            uploaded_by=customer,
            file_storage=invoice_file,
            document_type="Invoice",
            title=f"{product.product_name} — Purchase Invoice",
            notes=f"Invoice #{invoice_number}" if invoice_number else "",
            commit=False,
        )

    try:
        link = url_for("products.product_details", product_id=product.id)
    except RuntimeError:
        link = ""

    create_notification(
        customer.id,
        "Product Registered",
        f"{product.brand} {product.product_name} registered. Warranty valid until {format_date_human(warranty.expiry_date)}.",
        category="system",
        link_url=link,
    )
    log_activity(
        customer.id,
        "PRODUCT_REGISTERED",
        "RegisteredProduct",
        product.id,
        f"Registered {product.brand} {product.product_name} (S/N: {product.serial_number})",
    )
    db.session.commit()
    return product


def update_registered_product(
    product: RegisteredProduct,
    actor,
    category_id: int,
    product_name: str,
    brand: str,
    model_number: str,
    serial_number: str,
    purchase_date: date,
    purchase_price: float = 0.0,
    seller_name: str = "",
    seller_location: str = "",
    invoice_number: str = "",
    condition: str = "New",
    notes: str = "",
    product_image_file=None,
) -> RegisteredProduct:
    """Update product fields and optionally replace product image."""
    _populate_product_attributes(product, {
        "category_id": category_id, "product_name": product_name, "brand": brand,
        "model_number": model_number, "serial_number": serial_number, "purchase_date": purchase_date,
        "purchase_price": purchase_price, "seller_name": seller_name, "seller_location": seller_location,
        "invoice_number": invoice_number, "condition": condition, "notes": notes,
    })

    if product_image_file and getattr(product_image_file, "filename", ""):
        if product.product_image:
            delete_uploaded_file(product.product_image)
        img_meta = save_uploaded_file(
            product_image_file,
            subfolder="product_images",
            allowed_extensions=ALLOWED_IMAGE_EXTENSIONS,
        )
        product.product_image = img_meta["relative_path"]

    log_activity(
        actor.id,
        "PRODUCT_UPDATED",
        "RegisteredProduct",
        product.id,
        f"Updated details for {product.brand} {product.product_name}",
    )
    db.session.commit()
    return product


def delete_registered_product(product: RegisteredProduct, actor) -> None:
    """Delete registered product, associated uploaded files, warranties, and claims."""
    if product.product_image:
        delete_uploaded_file(product.product_image)
    for doc in product.documents:
        delete_uploaded_file(doc.file_path)

    pid = product.id
    label = f"{product.brand} {product.product_name}"
    db.session.delete(product)
    log_activity(
        actor.id,
        "PRODUCT_DELETED",
        "RegisteredProduct",
        pid,
        f"Deleted registered product {label}",
    )
    db.session.commit()


def search_registered_products(
    user,
    query_text: str = "",
    category_id: int | None = None,
    warranty_status: str = "",
) -> list[RegisteredProduct]:
    """Filter registered products for customer or admin."""
    q = RegisteredProduct.query
    if user.is_customer:
        q = q.filter(RegisteredProduct.customer_id == user.id)
    if category_id:
        q = q.filter(RegisteredProduct.category_id == category_id)
    if query_text:
        like = f"%{query_text.strip()}%"
        q = q.filter(
            db.or_(
                RegisteredProduct.product_name.ilike(like),
                RegisteredProduct.brand.ilike(like),
                RegisteredProduct.model_number.ilike(like),
                RegisteredProduct.serial_number.ilike(like),
                RegisteredProduct.seller_name.ilike(like),
            )
        )
    items = q.order_by(RegisteredProduct.created_at.desc()).all()
    if warranty_status:
        items = [p for p in items if p.warranty_status == warranty_status]
    return items
