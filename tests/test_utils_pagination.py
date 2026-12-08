"""Unit tests for reusable sequence pagination helper."""

from app.utils.pagination import paginate_items


def test_paginate_items_bounds_and_slices():
    data = list(range(1, 46))
    p1 = paginate_items(data, page=1, per_page=20)
    assert len(p1["items"]) == 20 and p1["has_prev"] is False and p1["has_next"] is True
    p_clamped = paginate_items(data, page=999, per_page=20)
    assert p_clamped["page"] == 3 and len(p_clamped["items"]) == 5 and p_clamped["has_next"] is False
    empty = paginate_items([], page=0, per_page=10)
    assert empty["page"] == 1 and empty["total_pages"] == 1 and empty["items"] == []
