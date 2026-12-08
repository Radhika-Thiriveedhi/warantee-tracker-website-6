"""Document storage and retrieval business logic."""

from extensions import db
from app.models.document import Document
from app.services.notification_service import log_activity
from app.utils.file_handler import (
    delete_uploaded_file,
    get_upload_subfolder,
    save_uploaded_file,
)


def store_document(
    registered_product,
    uploaded_by,
    file_storage,
    document_type: str = "Invoice",
    title: str = "",
    claim=None,
    notes: str = "",
    commit: bool = True,
) -> Document:
    """Persist an uploaded invoice, certificate, or attachment and link metadata."""
    subfolder = get_upload_subfolder(document_type)
    file_meta = save_uploaded_file(file_storage, subfolder=subfolder)

    doc_title = (title or "").strip() or file_meta["original_filename"]
    document = Document(
        registered_product_id=registered_product.id,
        claim_id=claim.id if claim else None,
        uploaded_by_id=uploaded_by.id,
        document_type=document_type,
        title=doc_title,
        original_filename=file_meta["original_filename"],
        stored_filename=file_meta["stored_filename"],
        file_path=file_meta["relative_path"],
        mime_type=file_meta["mime_type"],
        file_size_bytes=file_meta["file_size_bytes"],
        notes=notes or "",
    )
    db.session.add(document)
    db.session.flush()

    log_activity(
        uploaded_by.id,
        "DOCUMENT_UPLOADED",
        "Document",
        document.id,
        f"Uploaded {document_type} '{doc_title}' for {registered_product.product_name}",
    )
    if commit:
        db.session.commit()
    return document


def remove_document(document: Document, actor_id: int | None = None) -> None:
    """Delete a stored document file and database row."""
    delete_uploaded_file(document.file_path)
    doc_id = document.id
    doc_title = document.title
    db.session.delete(document)
    if actor_id:
        log_activity(
            actor_id,
            "DOCUMENT_DELETED",
            "Document",
            doc_id,
            f"Deleted document '{doc_title}'",
        )
    db.session.commit()
