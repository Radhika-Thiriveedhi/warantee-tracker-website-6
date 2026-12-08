"""Registered product CRUD, catalog quick-fill, and product image routes."""

from datetime import date
import os
from flask import (
    Blueprint,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    send_file,
    url_for,
)
from flask_login import current_user, login_required

from extensions import db
from app.forms.product_forms import EditProductForm, RegisterProductForm
from app.models.product import Product
from app.models.product_category import ProductCategory
from app.models.registered_product import RegisteredProduct
from app.services.product_service import (
    delete_registered_product,
    register_product_with_warranty,
    search_registered_products,
    update_registered_product,
)
from app.utils.decorators import role_required
from app.utils.constants import (
    ROLE_ADMIN,
    ROLE_CUSTOMER,
    WARRANTY_STATUS_ACTIVE,
    WARRANTY_STATUS_EXPIRED,
    WARRANTY_STATUS_EXPIRING,
)
from app.utils.file_handler import resolve_upload_path
from app.utils.permissions import can_edit_product, can_view_product

product_bp = Blueprint("products", __name__, url_prefix="/products")


def _populate_product_form_choices(form, include_catalog: bool = False):
    categories = ProductCategory.query.order_by(ProductCategory.name.asc()).all()
    form.category_id.choices = [(c.id, c.name) for c in categories]
    if include_catalog:
        catalog = Product.query.order_by(Product.brand.asc(), Product.name.asc()).all()
        form.catalog_product_id.choices = [(0, "— Enter custom product details —")] + [
            (p.id, f"{p.brand} {p.name} ({p.model_number})") for p in catalog
        ]


@product_bp.route("/")
@login_required
def product_list():
    query_text = request.args.get("q", "").strip()
    category_id = request.args.get("category_id", type=int)
    warranty_status = request.args.get("status", "").strip()

    if current_user.is_provider and current_user.service_provider:
        pid = current_user.service_provider.id
        products = (
            RegisteredProduct.query.join(RegisteredProduct.claims)
            .filter_by(assigned_provider_id=pid)
            .distinct()
            .all()
        )
    else:
        products = search_registered_products(
            current_user,
            query_text=query_text,
            category_id=category_id,
            warranty_status=warranty_status,
        )

    categories = ProductCategory.query.order_by(ProductCategory.name.asc()).all()
    return render_template(
        "products/product_list.html",
        products=products,
        categories=categories,
        q=query_text,
        selected_category_id=category_id,
        selected_status=warranty_status,
        warranty_statuses=(
            WARRANTY_STATUS_ACTIVE,
            WARRANTY_STATUS_EXPIRING,
            WARRANTY_STATUS_EXPIRED,
        ),
    )


@product_bp.route("/register", methods=["GET", "POST"])
@login_required
@role_required(ROLE_CUSTOMER, ROLE_ADMIN)
def register_product():
    form = RegisterProductForm()
    _populate_product_form_choices(form, include_catalog=True)
    if not form.is_submitted():
        form.purchase_date.data = date.today()

    if form.validate_on_submit():
        try:
            product = register_product_with_warranty(
                customer=current_user,
                category_id=form.category_id.data,
                product_name=form.product_name.data,
                brand=form.brand.data,
                model_number=form.model_number.data,
                serial_number=form.serial_number.data,
                purchase_date=form.purchase_date.data,
                purchase_price=form.purchase_price.data or 0.0,
                seller_name=form.seller_name.data or "",
                seller_location=form.seller_location.data or "",
                invoice_number=form.invoice_number.data or "",
                condition=form.condition.data or "New",
                notes=form.notes.data or "",
                catalog_product_id=form.catalog_product_id.data,
                warranty_type=form.warranty_type.data,
                warranty_provider=form.warranty_provider.data,
                warranty_duration_months=form.warranty_duration_months.data,
                warranty_policy_number=form.warranty_policy_number.data or "",
                invoice_file=form.invoice_file.data,
                product_image_file=form.product_image.data,
            )
            flash(
                f"'{product.brand} {product.product_name}' registered and warranty activated.",
                "success",
            )
            return redirect(url_for("products.product_details", product_id=product.id))
        except ValueError as exc:
            flash(str(exc), "danger")

    return render_template("products/register_product.html", form=form)


@product_bp.route("/<int:product_id>")
@login_required
def product_details(product_id: int):
    product = db.session.get(RegisteredProduct, product_id)
    if not product:
        abort(404)
    if not can_view_product(current_user, product):
        abort(403)
    return render_template("products/product_details.html", product=product)


@product_bp.route("/<int:product_id>/edit", methods=["GET", "POST"])
@login_required
def edit_product(product_id: int):
    product = db.session.get(RegisteredProduct, product_id)
    if not product:
        abort(404)
    if not can_edit_product(current_user, product):
        abort(403)

    form = EditProductForm()
    _populate_product_form_choices(form, include_catalog=False)

    if form.validate_on_submit():
        try:
            update_registered_product(
                product=product,
                actor=current_user,
                category_id=form.category_id.data,
                product_name=form.product_name.data,
                brand=form.brand.data,
                model_number=form.model_number.data,
                serial_number=form.serial_number.data,
                purchase_date=form.purchase_date.data,
                purchase_price=form.purchase_price.data or 0.0,
                seller_name=form.seller_name.data or "",
                seller_location=form.seller_location.data or "",
                invoice_number=form.invoice_number.data or "",
                condition=form.condition.data or "New",
                notes=form.notes.data or "",
                product_image_file=form.product_image.data,
            )
            flash("Product details updated.", "success")
            return redirect(url_for("products.product_details", product_id=product.id))
        except ValueError as exc:
            flash(str(exc), "danger")

    if not form.is_submitted():
        form.category_id.data = product.category_id
        form.product_name.data = product.product_name
        form.brand.data = product.brand
        form.model_number.data = product.model_number
        form.serial_number.data = product.serial_number
        form.purchase_date.data = product.purchase_date
        form.purchase_price.data = product.purchase_price
        form.seller_name.data = product.seller_name
        form.seller_location.data = product.seller_location
        form.invoice_number.data = product.invoice_number
        form.condition.data = product.condition
        form.notes.data = product.notes

    return render_template("products/edit_product.html", form=form, product=product)


@product_bp.route("/<int:product_id>/delete", methods=["GET", "POST"])
@login_required
def delete_product(product_id: int):
    product = db.session.get(RegisteredProduct, product_id)
    if not product:
        abort(404)
    if not can_edit_product(current_user, product):
        abort(403)

    if request.method == "POST":
        label = f"{product.brand} {product.product_name}"
        delete_registered_product(product, current_user)
        flash(f"Removed '{label}' and its attached records.", "info")
        return redirect(url_for("products.product_list"))

    return render_template("products/delete_product.html", product=product)


@product_bp.route("/<int:product_id>/image")
@login_required
def product_image(product_id: int):
    product = db.session.get(RegisteredProduct, product_id)
    if not product:
        abort(404)
    if not can_view_product(current_user, product):
        abort(403)
    if not product.product_image:
        abort(404)
    resolved = resolve_upload_path(product.product_image)
    if not resolved or not os.path.isfile(resolved):
        abort(404)
    return send_file(resolved)


@product_bp.route("/api/catalog/<int:catalog_id>")
@login_required
def catalog_item_json(catalog_id: int):
    item = db.session.get(Product, catalog_id)
    if not item:
        return jsonify({"error": "Not found"}), 404
    return jsonify(
        {
            "id": item.id,
            "category_id": item.category_id,
            "name": item.name,
            "brand": item.brand,
            "model_number": item.model_number,
            "default_warranty_months": item.default_warranty_months,
        }
    )
