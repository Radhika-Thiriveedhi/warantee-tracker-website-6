"""Integration tests for report formats, invalid type 400/404 guards, and PDF outputs."""

from tests.conftest import login_as


def test_report_routes_and_invalid_export_guards(client):
    login_as(client, "customer@test.com", "secret123")
    for path in ("/reports/", "/reports/warranties", "/reports/claims", "/reports/services"):
        assert client.get(path).status_code == 200
    assert client.get("/reports/export/warranties/xlsx").status_code == 400
    assert client.get("/reports/export/unknown/csv").status_code == 404
    for rtype in ("warranties", "claims", "services"):
        pdf = client.get(f"/reports/export/{rtype}/pdf")
        assert pdf.status_code == 200 and pdf.data.startswith(b"%PDF")
