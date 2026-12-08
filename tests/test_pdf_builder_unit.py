"""Unit tests for ClaimMate ReportLab PDF table builder utility."""

import os
import tempfile
from app.utils.pdf_report import render_tabular_pdf


def test_render_tabular_pdf_non_empty_and_empty_rows():
    with tempfile.TemporaryDirectory() as tmp:
        out_rows = os.path.join(tmp, "sample.pdf")
        render_tabular_pdf(out_rows, "Warranty Export", "Summary subtitle", ["Col A", "Col B"], [["One", "Two"]])
        assert os.path.isfile(out_rows) and os.path.getsize(out_rows) > 500
        out_empty = os.path.join(tmp, "empty.pdf")
        render_tabular_pdf(out_empty, "Empty Report", "Zero items", ["Col A", "Col B"], [])
        assert os.path.isfile(out_empty) and os.path.getsize(out_empty) > 400
