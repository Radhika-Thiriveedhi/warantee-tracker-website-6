"""Date, currency, and warranty timeline calculation utilities."""

from datetime import date, datetime
from dateutil.relativedelta import relativedelta


def today_date() -> date:
    """Return today's local date."""
    return date.today()


def calculate_expiry_date(start_date: date, duration_months: int) -> date:
    """Calculate exact calendar expiry date from start_date + duration_months."""
    if not isinstance(start_date, date):
        raise ValueError("start_date must be a date object")
    if duration_months < 1:
        raise ValueError("duration_months must be at least 1")
    return start_date + relativedelta(months=duration_months)


def calculate_days_remaining(expiry_date: date, as_of: date | None = None) -> int:
    """Return signed day count until expiry (negative if expired)."""
    ref = as_of or date.today()
    return (expiry_date - ref).days


def warranty_progress_percent(
    start_date: date, expiry_date: date, as_of: date | None = None
) -> int:
    """Return elapsed warranty percentage clamped between 0 and 100."""
    ref = as_of or date.today()
    total_days = (expiry_date - start_date).days
    if total_days <= 0:
        return 100
    elapsed = (ref - start_date).days
    pct = int(round((elapsed / total_days) * 100))
    return max(0, min(100, pct))


def format_date_human(value: date | datetime | None, fmt: str = "%d %b %Y") -> str:
    """Format a date/datetime nicely for human reading."""
    if value is None:
        return "—"
    return value.strftime(fmt)


def format_days_label(days: int) -> str:
    """Human-readable remaining or overdue duration label."""
    if days < 0:
        overdue = abs(days)
        return f"Expired {overdue} day{'s' if overdue != 1 else ''} ago"
    if days == 0:
        return "Expires today"
    if days == 1:
        return "1 day remaining"
    return f"{days} days remaining"


def format_currency(amount: float | int | None, currency: str = "USD") -> str:
    """Format numeric monetary values consistently."""
    val = float(amount or 0.0)
    symbol = "$" if currency == "USD" else f"{currency} "
    return f"{symbol}{val:,.2f}"


def parse_iso_date(value: str | None) -> date | None:
    """Safely parse YYYY-MM-DD date string or return None."""
    if not value:
        return None
    try:
        return datetime.strptime(value.strip(), "%Y-%m-%d").date()
    except ValueError:
        return None


def is_within_days(expiry_date: date, window_days: int = 30, as_of: date | None = None) -> bool:
    """Return True when expiry_date falls between today and today + window_days inclusive."""
    rem = calculate_days_remaining(expiry_date, as_of=as_of)
    return 0 <= rem <= max(0, window_days)


def format_duration_months(months: int) -> str:
    """Return human-readable warranty term (e.g. '2 yrs 6 mos')."""
    total = max(1, int(months or 1))
    yrs, rem = divmod(total, 12)
    parts = []
    if yrs:
        parts.append(f"{yrs} yr{'s' if yrs != 1 else ''}")
    if rem:
        parts.append(f"{rem} mo{'s' if rem != 1 else ''}")
    return " ".join(parts)
