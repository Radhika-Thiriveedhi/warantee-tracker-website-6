"""Unit tests for ClaimMate date calculation, formatting, and timeline utilities."""

from datetime import date
import pytest
from app.utils.date_helpers import (
    calculate_days_remaining,
    calculate_expiry_date,
    format_currency,
    format_date_human,
    format_days_label,
    format_duration_months,
    is_within_days,
    parse_iso_date,
    warranty_progress_percent,
)


def test_expiry_and_progress_calculations():
    assert calculate_expiry_date(date(2024, 1, 31), 1) == date(2024, 2, 29)
    with pytest.raises(ValueError):
        calculate_expiry_date(date(2024, 1, 1), 0)
    assert calculate_days_remaining(date(2026, 1, 15), as_of=date(2026, 1, 10)) == 5
    assert warranty_progress_percent(date(2026, 1, 1), date(2026, 1, 11), as_of=date(2026, 1, 6)) == 50
    assert warranty_progress_percent(date(2026, 1, 1), date(2026, 1, 1)) == 100


def test_formatting_and_iso_parsing_helpers():
    assert parse_iso_date("2026-08-19") == date(2026, 8, 19)
    assert parse_iso_date("not-a-date") is None
    assert is_within_days(date(2026, 1, 20), 15, as_of=date(2026, 1, 10)) is True
    assert format_duration_months(30) == "2 yrs 6 mos"
    assert format_date_human(None) == "—"
    assert format_days_label(-3) == "Expired 3 days ago"
    assert format_days_label(0) == "Expires today"
    assert format_currency(1250.5, "USD") == "$1,250.50"
