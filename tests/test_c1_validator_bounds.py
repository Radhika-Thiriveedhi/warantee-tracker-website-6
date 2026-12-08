"""Negative/edge validator behavior assertions."""

from app.utils.validators import is_allowed_file, sanitize_csv_cell, safe_float, truncate_text


def test_edge_csv_and_float_guards():
    assert sanitize_csv_cell("@SUM(1+1)") == "'@SUM(1+1)"
    assert sanitize_csv_cell(None) == ""
    assert safe_float("-99", default=1.0, minimum=0.0) == 0.0
    assert is_allowed_file("no_extension") is False
    assert truncate_text("   spaced text   ", 50) == "spaced text"
