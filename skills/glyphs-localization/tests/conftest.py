"""Shared fixtures for glyphs-localization tests."""

from pathlib import Path

import pytest

# Skill root (glyphs-localization/)
SKILL_ROOT = Path(__file__).parent.parent

# Scripts directory
SCRIPTS_DIR = SKILL_ROOT / "scripts"

# Whether a Glyphs app the scripts can use is installed (Glyphs 4 or Glyphs 3)
GLYPHS_INSTALLED = any(
    Path(f"/Applications/Glyphs {v}.app").is_dir() for v in ("4", "3")
)


def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line("markers", "slow: slow tests, skipped unless selected with '-m slow'")
    config.addinivalue_line("markers", "requires_glyphs: marks tests requiring a Glyphs installation")


def pytest_collection_modifyitems(config, items):
    """Skip slow tests unless asked for, and requires_glyphs tests without Glyphs."""
    # Slow tests run only when the -m expression names them, e.g. `pytest -m slow`.
    if "slow" not in (config.getoption("markexpr") or ""):
        skip_slow = pytest.mark.skip(reason="slow test; run with: pytest -m slow")
        for item in items:
            if "slow" in item.keywords:
                item.add_marker(skip_slow)

    if GLYPHS_INSTALLED:
        return
    skip_marker = pytest.mark.skip(reason="Glyphs not installed")
    for item in items:
        if "requires_glyphs" in item.keywords:
            item.add_marker(skip_marker)


@pytest.fixture
def scripts_dir():
    """Return the scripts directory path."""
    return SCRIPTS_DIR


@pytest.fixture
def translate_script(scripts_dir):
    """Return path to translate-term.sh."""
    return scripts_dir / "translate-term.sh"


@pytest.fixture
def search_script(scripts_dir):
    """Return path to search-glyphs-term.sh."""
    return scripts_dir / "search-glyphs-term.sh"


@pytest.fixture
def extract_script(scripts_dir):
    """Return path to extract-nib-strings.sh."""
    return scripts_dir / "extract-nib-strings.sh"
