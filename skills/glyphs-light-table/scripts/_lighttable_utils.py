"""Shared utilities for glyphs-light-table scripts.

Provides Light Table path resolution and JSON output helpers.
Not meant to be executed directly.
"""

import json
import os
import sys
from pathlib import Path

_RELATIVE_LT_PATH = "Repositories/Light-Table"


def _app_support_candidates(relative: str) -> list[Path]:
    """Candidate locations under ~/Library/Application Support/Glyphs <N>/.

    GLYPHS_VERSION (3 or 4) pins one version. Otherwise Glyphs 4 is tried
    first, then Glyphs 3, and the first location that exists wins.
    """
    version = os.environ.get("GLYPHS_VERSION")
    versions = [version] if version else ["4", "3"]
    base = Path.home() / "Library" / "Application Support"
    return [base / f"Glyphs {v}" / relative for v in versions]


def get_lighttable_path() -> Path:
    """Resolve Light Table path.

    Order: GLYPHS_LIGHT_TABLE_PATH > the Glyphs 4 Repositories folder > the
    Glyphs 3 Repositories folder (GLYPHS_VERSION pins one of the two).
    """
    env_path = os.environ.get("GLYPHS_LIGHT_TABLE_PATH")
    if env_path:
        path = Path(env_path)
        if not path.is_dir():
            raise FileNotFoundError(f"Light Table not found at: {path}")
        return path

    candidates = _app_support_candidates(_RELATIVE_LT_PATH)
    for candidate in candidates:
        if candidate.is_dir():
            return candidate

    raise FileNotFoundError(
        "Light Table not found. Set GLYPHS_LIGHT_TABLE_PATH or install via "
        "Glyphs Plugin Manager. Looked in: " + ", ".join(str(c) for c in candidates)
    )


def get_api_source_path() -> Path:
    """Return path to Python API/lighttable/__init__.py."""
    return get_lighttable_path() / "Python API" / "lighttable" / "__init__.py"


def output_json(data):
    """Print data as indented JSON to stdout."""
    print(json.dumps(data, indent=2, ensure_ascii=False))


def output_error(message: str):
    """Print error as JSON and exit with code 1."""
    print(json.dumps({"error": message}, indent=2, ensure_ascii=False))
    sys.exit(1)
