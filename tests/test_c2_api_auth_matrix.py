"""Authorization matrix verifying protected API routes reject anonymous access."""

import pytest


@pytest.mark.parametrize("endpoint", [
    "/products/api/list",
    "/warranties/api/list",
    "/warranties/api/health-score",
    "/claims/api/list",
    "/documents/api/list",
    "/providers/api/list",
    "/service-history/api/list",
    "/reports/api/summary",
    "/admin/api/overview",
])
def test_protected_json_apis_require_authentication(client, endpoint):
    res = client.get(endpoint)
    assert res.status_code in (302, 401, 403)
