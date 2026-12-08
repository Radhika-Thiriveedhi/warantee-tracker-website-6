"""Ensure ClaimMate repository passes static quality and hygiene checks."""

from scripts.check_quality import check_hygiene


def test_quality_and_hygiene_gate_passes(capsys):
    check_hygiene()
    out = capsys.readouterr().out
    assert "Quality & hygiene checks passed" in out
