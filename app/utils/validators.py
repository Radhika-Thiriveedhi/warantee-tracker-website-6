"""Input, security, and domain validation helpers."""

import re
from datetime import date
from werkzeug.utils import secure_filename

from app.utils.constants import ALLOWED_IMAGE_EXTENSIONS, ALLOWED_UPLOAD_EXTENSIONS

SERIAL_RE = re.compile(r"^[A-Za-z0-9\-_./]{3,64}$")
PHONE_RE = re.compile(r"^[+()\-\s0-9]{7,20}$")
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
CSV_DANGEROUS_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def is_valid_serial_number(serial: str) -> bool:
    """Check serial number format (3-64 safe alphanumeric/separator chars)."""
    return bool(serial and SERIAL_RE.match(serial.strip()))


def is_valid_phone(phone: str) -> bool:
    """Allow optional blank or reasonable phone characters."""
    return True if not phone else bool(PHONE_RE.match(phone.strip()))


def is_valid_email(email: str) -> bool:
    """Validate basic syntactical email structure."""
    return bool(email and EMAIL_RE.match(email.strip()))


def is_allowed_file(filename: str, allowed_extensions: set[str] | None = None) -> bool:
    """Validate file extension against allowlist."""
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in (allowed_extensions or ALLOWED_UPLOAD_EXTENSIONS)


def is_allowed_image(filename: str) -> bool:
    """Validate image extension."""
    return is_allowed_file(filename, ALLOWED_IMAGE_EXTENSIONS)


def sanitize_filename(filename: str) -> str:
    """Clean uploaded filename safely."""
    return secure_filename(filename or "") or "document"


def sanitize_csv_cell(value) -> str:
    """Defend CSV exports against spreadsheet formula injection."""
    text = str(value if value is not None else "")
    if text and text[0] in CSV_DANGEROUS_PREFIXES:
        return "'" + text
    return text


def _clamp_bounds(num, minimum=None, maximum=None):
    if minimum is not None:
        num = max(minimum, num)
    if maximum is not None:
        num = min(maximum, num)
    return num


def safe_int(value, default: int = 0, minimum: int | None = None, maximum: int | None = None) -> int:
    """Parse integer safely with optional lower/upper bounds."""
    try:
        num = int(value)
    except (TypeError, ValueError):
        num = default
    return _clamp_bounds(num, minimum, maximum)


def safe_float(value, default: float = 0.0, minimum: float | None = None, maximum: float | None = None) -> float:
    """Parse finite float safely with optional bounds."""
    try:
        num = float(value)
        if num != num:  # NaN guard
            num = default
    except (TypeError, ValueError):
        num = default
    return _clamp_bounds(num, minimum, maximum)


def clamp_rating(value: float, low: float = 1.0, high: float = 5.0) -> float:
    """Clamp partner rating between low and high rounded to 2 decimal places."""
    return round(safe_float(value, default=high, minimum=low, maximum=high), 2)


def truncate_text(text: str, max_len: int = 120) -> str:
    """Truncate long labels safely with an ellipsis."""
    clean = (text or "").strip()
    if len(clean) <= max_len:
        return clean
    return clean[: max(1, max_len - 1)].rstrip() + "…"


def validate_purchase_date(purchase_date: date) -> tuple[bool, str]:
    """Ensure purchase date is realistic (not absurdly old)."""
    if purchase_date.year < 1995:
        return False, "Purchase date must be from 1995 or later."
    return True, ""
