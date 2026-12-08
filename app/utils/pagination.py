"""Reusable slice-based pagination helper for lists and JSON APIs."""

from math import ceil
from app.utils.validators import safe_int


def paginate_items(items: list, page: int | str = 1, per_page: int | str = 20) -> dict:
    """Slice an in-memory sequence safely and return pagination metadata."""
    safe_per = safe_int(per_page, default=20, minimum=1, maximum=100)
    total = len(items)
    total_pages = max(1, ceil(total / safe_per))
    safe_page = safe_int(page, default=1, minimum=1, maximum=total_pages)
    start = (safe_page - 1) * safe_per
    end = start + safe_per
    return {
        "items": items[start:end],
        "page": safe_page,
        "per_page": safe_per,
        "total": total,
        "total_pages": total_pages,
        "has_prev": safe_page > 1,
        "has_next": safe_page < total_pages,
    }
