"""Verify script and CLI smoke checks for ClaimMate."""

from scripts.verify_platform import run_verification


def test_verify_platform_executes_cleanly(capsys):
    run_verification()
    captured = capsys.readouterr()
    assert "All ClaimMate platform checks passed." in captured.out
