"""Unit tests for ClaimMate validation, numeric clamping, and CSV sanitization."""

from datetime import date
from app.utils.validators import (
    clamp_rating,
    is_allowed_file,
    is_allowed_image,
    is_valid_email,
    is_valid_phone,
    is_valid_serial_number,
    safe_float,
    safe_int,
    sanitize_csv_cell,
    sanitize_filename,
    truncate_text,
    validate_purchase_date,
)


def test_serial_phone_and_email_validators():
    assert is_valid_serial_number("SN-2026/A9") is True
    assert is_valid_serial_number("x") is False
    assert is_valid_phone("+1 (555) 234-5678") is True
    assert is_valid_phone("") is True
    assert is_valid_phone("abc") is False
    assert is_valid_email("user@claimmate.app") is True
    assert is_valid_email("bad-email") is False


def test_file_extension_and_csv_sanitization():
    assert is_allowed_file("receipt.PDF") is True
    assert is_allowed_file("script.exe") is False
    assert is_allowed_image("photo.webp") is True
    assert is_allowed_image("doc.pdf") is False
    assert sanitize_filename("../../../etc/passwd") == "etc_passwd"
    assert sanitize_filename("") == "document"
    assert sanitize_csv_cell("=SUM(A1:A5)") == "'=SUM(A1:A5)"
    assert sanitize_csv_cell("+cmd|'/C calc'!A0").startswith("'")
    assert sanitize_csv_cell("Dell Monitor") == "Dell Monitor"


def test_numeric_bounds_rating_truncate_and_purchase_date():
    assert safe_int("42", minimum=1, maximum=10) == 10
    assert safe_int("bad", default=5, minimum=1) == 5
    assert safe_float("nan", default=2.5) == 2.5
    assert clamp_rating(9.4) == 5.0
    assert clamp_rating(-1.0) == 1.0
    assert truncate_text("Short", 20) == "Short"
    assert truncate_text("A very long warranty summary string", 15).endswith("…")
    assert validate_purchase_date(date(1990, 1, 1))[0] is False
    assert validate_purchase_date(date(2024, 5, 1))[0] is True
