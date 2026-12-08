"""Document vault routes for invoices, warranty certificates, and claim files."""

import os
from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, send_file, url_for
from flask_login import current_user, login_required

from extensions import db
from app.forms.service_provider_forms import DocumentUploadForm
from app.models.claim import Claim
from app.models.document import Document
from app.models.registered_product import RegisteredProduct
from app.services.document_service import remove_document, store_document
from app.utils.constants import DOCUMENT_TYPES
from app.utils.file_handler import resolve_upload_path
from app.utils.permissions import can_edit_product, get_accessible_products_for_user, get_document_or_404

document_bp = Blueprint("documents", __name__, url_prefix="/documents")


@document_bp.route("/")
@login_required
def document_list():
    doc_type = request.args.get("type", "").strip()
    query_text = request.args.get("q", "").strip()

    q = Document.query.join(RegisteredProduct)
    if current_user.is_customer:
        q = q.filter(RegisteredProduct.customer_id == current_user.id)
    elif current_user.is_provider and current_user.service_provider:
        pid = current_user.service_provider.id
        q = q.outerjoin(Claim, Document.claim_id == Claim.id).filter(
            db.or_(
                Claim.assigned_provider_id == pid,
                Document.uploaded_by_id == current_user.id,
            )
        )

    if doc_type:
        q = q.filter(Document.document_type == doc_type)
    if query_text:
        like = f"%{query_text}%"
        q = q.filter(
            db.or_(
                Document.title.ilike(like),
                Document.original_filename.ilike(like),
                RegisteredProduct.product_name.ilike(like),
            )
        )

    documents = q.order_by(Document.uploaded_at.desc()).all()
    return render_template(
        "documents/document_list.html",
        documents=documents,
        document_types=DOCUMENT_TYPES,
        selected_type=doc_type,
        q=query_text,
    )


@document_bp.route("/upload", methods=["GET", "POST"])
@login_required
def upload_document():
    form = DocumentUploadForm()
    if current_user.is_provider and current_user.service_provider:
        claims = Claim.query.filter_by(assigned_provider_id=current_user.service_provider.id).all()
        products = list({c.registered_product.id: c.registered_product for c in claims}.values())
    else:
        products = get_accessible_products_for_user(current_user)
        claims = (
            Claim.query.order_by(Claim.submitted_at.desc()).all()
            if current_user.is_admin
            else Claim.query.filter_by(customer_id=current_user.id).order_by(Claim.submitted_at.desc()).all()
        )

    if not products:
        flash("Please register a product before uploading invoices or documents.", "warning")
        return redirect(url_for("products.register_product"))

    form.registered_product_id.choices = [
        (p.id, f"{p.brand} {p.product_name} ({p.serial_number})") for p in products
    ]
    form.claim_id.choices = [(0, "— Not tied to a specific claim —")] + [
        (c.id, f"{c.claim_number} — {c.issue_title}") for c in claims
    ]

    if not form.is_submitted():
        prefill_prod = request.args.get("product_id", type=int)
        prefill_claim = request.args.get("claim_id", type=int)
        prefill_type = request.args.get("type", "")
        if prefill_prod:
            form.registered_product_id.data = prefill_prod
        if prefill_claim:
            form.claim_id.data = prefill_claim
        if prefill_type in DOCUMENT_TYPES:
            form.document_type.data = prefill_type

    if form.validate_on_submit():
        product = db.session.get(RegisteredProduct, form.registered_product_id.data)
        if not product:
            abort(404)
        claim = (
            db.session.get(Claim, form.claim_id.data)
            if form.claim_id.data and form.claim_id.data > 0
            else None
        )
        try:
            doc = store_document(
                registered_product=product,
                uploaded_by=current_user,
                file_storage=form.file.data,
                document_type=form.document_type.data,
                title=form.title.data,
                claim=claim,
                notes=form.notes.data or "",
            )
            flash(f"Uploaded '{doc.title}' safely.", "success")
            return redirect(url_for("documents.document_details", doc_id=doc.id))
        except ValueError as exc:
            flash(str(exc), "danger")

    return render_template("documents/upload_document.html", form=form)


@document_bp.route("/<int:doc_id>")
@login_required
def document_details(doc_id: int):
    document = get_document_or_404(doc_id, current_user)
    return render_template("documents/document_details.html", document=document)


@document_bp.route("/<int:doc_id>/download")
@login_required
def download_document(doc_id: int):
    document = get_document_or_404(doc_id, current_user)
    path = resolve_upload_path(document.file_path)
    if not path or not os.path.isfile(path):
        flash("Stored file could not be found on disk.", "danger")
        return redirect(url_for("documents.document_details", doc_id=doc_id))
    return send_file(
        path,
        as_attachment=True,
        download_name=document.original_filename,
        mimetype=document.mime_type,
    )


@document_bp.route("/<int:doc_id>/preview")
@login_required
def preview_document(doc_id: int):
    document = get_document_or_404(doc_id, current_user)
    path = resolve_upload_path(document.file_path)
    if not path or not os.path.isfile(path):
        abort(404)
    return send_file(path, mimetype=document.mime_type)


@document_bp.route("/<int:doc_id>/delete", methods=["POST"])
@login_required
def delete_document(doc_id: int):
    document = db.session.get(Document, doc_id)
    if not document:
        abort(404)
    if not (
        current_user.is_admin
        or document.uploaded_by_id == current_user.id
        or can_edit_product(current_user, document.registered_product)
    ):
        abort(403)
    product_id = document.registered_product_id
    remove_document(document, actor_id=current_user.id)
    flash("Document removed.", "info")
    return redirect(
        request.referrer or url_for("products.product_details", product_id=product_id)
    )


@document_bp.route("/api/list")
@login_required
def api_list_documents():
    """Return JSON inventory of uploaded documents accessible to current user."""
    docs = Document.query.join(RegisteredProduct)
    if current_user.is_customer:
        docs = docs.filter(RegisteredProduct.customer_id == current_user.id)
    elif current_user.is_provider and current_user.service_provider:
        pid = current_user.service_provider.id
        docs = docs.outerjoin(Claim, Document.claim_id == Claim.id).filter(
            db.or_(Claim.assigned_provider_id == pid, Document.uploaded_by_id == current_user.id)
        )
    rows = docs.order_by(Document.uploaded_at.desc()).all()
    return jsonify([
        {
            "id": d.id,
            "title": d.title,
            "document_type": d.document_type,
            "filename": d.original_filename,
            "size_bytes": d.file_size_bytes,
        }
        for d in rows
    ])
