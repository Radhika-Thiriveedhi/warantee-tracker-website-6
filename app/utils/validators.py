"""Input and domain validation helpers."""

import re
from datetime import date
from werkzeug.utils import secure_filename

from app.utils.constants import ALLOWED_IMAGE_EXTENSIONS, ALLOWED_UPLOAD_EXTENSIONS

SERIAL_RE = re.compile(r"^[A-Za-z0-9\-_./]{3,64}$")
PHONE_RE = re.compile(r"^[+()\-\s0-9]{7,20}$")


def is_valid_serial_number(serial: str) -> bool:
    """Check serial number format (3-64 safe alphanumeric/separator chars)."""
    if not serial:
        return False
    return bool(SERIAL_RE.match(serial.strip()))


def is_valid_phone(phone: str) -> bool:
    """Allow optional blank or reasonable phone characters."""
    if not phone:
        return True
    return bool(PHONE_RE.match(phone.strip()))


def is_allowed_file(filename: str, allowed_extensions: set[str] | None = None) -> bool:
    """Validate file extension against allowlist."""
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    pool = allowed_extensions or ALLOWED_UPLOAD_EXTENSIONS
    return ext in pool


def is_allowed_image(filename: str) -> bool:
    """Validate image extension."""
    return is_allowed_file(filename, ALLOWED_IMAGE_EXTENSIONS)


def sanitize_filename(filename: str) -> str:
    """Clean uploaded filename safely."""
    cleaned = secure_filename(filename or "")
    return cleaned or "document"


def validate_purchase_date(purchase_date: date) -> tuple[bool, str]:
    """Ensure purchase date is realistic (not absurdly old)."""
    if purchase_date.year < 1995:
        return False, "Purchase date must be from 1995 or later."
    return True, ""
