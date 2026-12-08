"""Extreme input boundary checks for pagination utility."""

from app.utils.pagination import paginate_items


def test_pagination_handles_invalid_strings_and_large_per_page():
    res = paginate_items(list(range(12)), page="bad", per_page="500")
    assert res["page"] == 1 and res["per_page"] == 100 and len(res["items"]) == 12
