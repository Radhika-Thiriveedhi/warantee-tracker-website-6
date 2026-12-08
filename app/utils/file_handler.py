"""Secure file upload, resolution, and deletion helpers."""

import mimetypes
import os
import uuid
from flask import current_app
from werkzeug.datastructures import FileStorage

from app.utils.constants import (
    ALLOWED_UPLOAD_EXTENSIONS,
    DOCUMENT_SUBFOLDER_MAP,
)
from app.utils.validators import is_allowed_file, sanitize_filename


def get_upload_subfolder(document_type: str) -> str:
    """Map document type to organized upload subdirectory."""
    return DOCUMENT_SUBFOLDER_MAP.get(document_type, "warranty_documents")


def save_uploaded_file(
    file_storage: FileStorage,
    subfolder: str = "invoices",
    allowed_extensions: set[str] | None = None,
) -> dict:
    """Validate and save an uploaded FileStorage to UPLOAD_FOLDER/<subfolder>.

    Returns dict with original_filename, stored_filename, relative_path,
    mime_type, and file_size_bytes.
    """
    if not file_storage or not file_storage.filename:
        raise ValueError("No file provided.")

    allowed = allowed_extensions or ALLOWED_UPLOAD_EXTENSIONS
    if not is_allowed_file(file_storage.filename, allowed):
        ext_list = ", ".join(sorted(allowed))
        raise ValueError(f"Unsupported file format. Allowed types: {ext_list}")

    safe_orig = sanitize_filename(file_storage.filename)
    ext = safe_orig.rsplit(".", 1)[1].lower() if "." in safe_orig else "bin"
    unique_name = f"{uuid.uuid4().hex[:12]}_{safe_orig}"
    if not unique_name.lower().endswith(f".{ext}"):
        unique_name = f"{unique_name}.{ext}"

    upload_root = os.path.abspath(current_app.config["UPLOAD_FOLDER"])
    target_dir = os.path.abspath(os.path.join(upload_root, subfolder))
    if not target_dir.startswith(upload_root):
        raise ValueError("Invalid upload subfolder.")

    os.makedirs(target_dir, exist_ok=True)
    full_path = os.path.join(target_dir, unique_name)
    file_storage.save(full_path)

    file_size = os.path.getsize(full_path)
    mime_type = (
        file_storage.mimetype
        or mimetypes.guess_type(safe_orig)[0]
        or "application/octet-stream"
    )

    return {
        "original_filename": file_storage.filename,
        "stored_filename": unique_name,
        "relative_path": f"{subfolder}/{unique_name}",
        "mime_type": mime_type,
        "file_size_bytes": file_size,
    }


def resolve_upload_path(relative_path: str) -> str | None:
    """Safely resolve a stored relative upload path without traversal."""
    if not relative_path:
        return None
    upload_root = os.path.abspath(current_app.config["UPLOAD_FOLDER"])
    normalized = relative_path.replace("\\", "/").lstrip("/")
    candidate = os.path.abspath(os.path.join(upload_root, normalized))
    if not candidate.startswith(upload_root + os.sep) and candidate != upload_root:
        return None
    return candidate


def delete_uploaded_file(relative_path: str) -> bool:
    """Remove an uploaded file if it exists safely under UPLOAD_FOLDER."""
    target = resolve_upload_path(relative_path)
    if target and os.path.isfile(target):
        os.remove(target)
        return True
    return False
