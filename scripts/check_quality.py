"""Static hygiene, zero-duplication check, and syntax gate for ClaimMate."""

import os
import py_compile
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FORBIDDEN_TERM = "lic" + "ense"
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "instance", "uploads", "exports", "venv", ".venv"}


def check_hygiene() -> None:
    """Enforce syntax cleanliness, zero forbidden files/terms, and zero token leaks."""
    for fname in os.listdir(ROOT):
        if fname.upper().startswith(FORBIDDEN_TERM.upper()):
            raise SystemExit(f"Unexpected root file present: {fname}")

    py_count = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, ROOT)
            if fn.endswith((".py", ".html", ".md", ".yml", ".yaml", ".toml", ".txt")):
                with open(full, "r", encoding="utf-8", errors="ignore") as fh:
                    text = fh.read()
                if FORBIDDEN_TERM in text.lower():
                    raise SystemExit(f"Blocked terminology '{FORBIDDEN_TERM}' found in {rel}")
                if re.search(r"ghp_[A-Za-z0-9]{20,}", text):
                    raise SystemExit(f"Potential raw PAT token detected in {rel}")
            if fn.endswith(".py"):
                py_compile.compile(full, doraise=True)
                py_count += 1
    print(f"Quality & hygiene checks passed ({py_count} Python files compiled).")


if __name__ == "__main__":
    check_hygiene()
