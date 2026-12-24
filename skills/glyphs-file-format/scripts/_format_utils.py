"""Shared utilities for GlyphsFileFormat query scripts.

Provides SDK path resolution, spec definition extraction, and JSON Schema
querying. Not meant to be executed directly.
"""

import json
import os
import re
import sys
from pathlib import Path

# Candidate relative paths from scripts/ to GlyphsSDK.
# Order: standalone repo layout first, then marketplace-embedded layout.
_SCRIPTS_DIR = Path(__file__).parent
_STANDALONE_SDK_PATH = _SCRIPTS_DIR.parent.parent.parent / "GlyphsSDK"
_MARKETPLACE_SDK_PATH = _SCRIPTS_DIR.parent.parent.parent.parent.parent / "GlyphsSDK"

# Supported format versions (Glyphs 2 writes v2, Glyphs 3 writes v3, Glyphs 4 writes v4)
SUPPORTED_VERSIONS = (2, 3, 4)

# Default format version: the one written by the current Glyphs release (Glyphs 4)
DEFAULT_VERSION = 4

# Version tag mapping: format version -> anchor tag version.
# The v2 spec uses "1" in its anchors and schema names (glyphs-1).
_VERSION_TAG = {2: "1", 3: "3", 4: "4"}


def get_sdk_path() -> Path:
    """Resolve GlyphsSDK path: GLYPHS_SDK_PATH env var > relative path."""
    env_path = os.environ.get("GLYPHS_SDK_PATH")
    if env_path:
        path = Path(env_path)
        if not path.is_dir():
            raise FileNotFoundError(f"GlyphsSDK not found at: {path}")
        return path

    for candidate in (_STANDALONE_SDK_PATH, _MARKETPLACE_SDK_PATH):
        if candidate.is_dir():
            return candidate

    raise FileNotFoundError(
        "GlyphsSDK not found. Set GLYPHS_SDK_PATH or ensure the submodule is cloned."
    )


def get_file_format_path() -> Path:
    """Return path to GlyphsSDK/GlyphsFileFormat/."""
    return get_sdk_path() / "GlyphsFileFormat"


def get_spec_path(version: int) -> Path:
    """Return path to GlyphsFileFormatv{version}.md."""
    return get_file_format_path() / f"GlyphsFileFormatv{version}.md"


def get_schema_path(schema_name: str) -> Path:
    """Return path to Schemas/{schema_name}.schema.json."""
    return get_file_format_path() / "Schemas" / f"{schema_name}.schema.json"


def extract_definition(spec_text: str, name: str, *, version: int) -> str | None:
    """Extract a single definition from spec markdown by name.

    Finds the anchor `<a name="spec-glyphs-{tag}-{name}">` and returns
    all text from that line up to (but not including) the next top-level
    definition anchor or `## ` heading.
    """
    tag = _VERSION_TAG.get(version, str(version))
    anchor = f'<a name="spec-glyphs-{tag}-{name}">'

    lines = spec_text.splitlines()
    start_idx = None

    for i, line in enumerate(lines):
        if anchor in line:
            start_idx = i
            break

    if start_idx is None:
        return None

    end_idx = len(lines)
    anchor_prefix = f'<a name="spec-glyphs-{tag}-'

    for i in range(start_idx + 1, len(lines)):
        line = lines[i]
        # Next top-level definition (starts with "- <a name=")
        if line.startswith("- ") and anchor_prefix in line:
            end_idx = i
            break
        # Next heading
        if line.startswith("## "):
            end_idx = i
            break

    return "\n".join(lines[start_idx:end_idx]).rstrip()


def list_definitions(spec_text: str, *, version: int) -> list[dict]:
    """List all definitions in the spec, returning [{name, gs_class}].

    A definition is a top-level list item carrying a `spec-glyphs-{tag}-{name}`
    anchor. The anchor may sit before the `<code>` element (older spec files)
    or after it (current spec files); both are accepted.
    """
    tag = _VERSION_TAG.get(version, str(version))
    pattern = re.compile(rf'<a name="spec-glyphs-{tag}-([^"]+)">')
    gs_class_pattern = re.compile(r"\(`(GS\w+)`\)")

    results = []
    for line in spec_text.splitlines():
        if not line.startswith("- "):
            continue
        match = pattern.search(line)
        if not match:
            continue
        name = match.group(1)
        gs_match = gs_class_pattern.search(line)
        gs_class = gs_match.group(1) if gs_match else None
        results.append({"name": name, "gs_class": gs_class})

    return results


def extract_schema_def(schema_data: dict, name: str) -> dict | None:
    """Extract a single definition from JSON Schema $defs."""
    defs = schema_data.get("$defs", {})
    return defs.get(name)


def list_schema_defs(schema_data: dict) -> list[str]:
    """List all $defs keys from a JSON Schema."""
    return sorted(schema_data.get("$defs", {}).keys())


def output_json(data):
    """Print data as indented JSON to stdout."""
    print(json.dumps(data, indent=2, ensure_ascii=False))


def output_error(message: str):
    """Print error as JSON and exit with code 1."""
    print(json.dumps({"error": message}, indent=2, ensure_ascii=False))
    sys.exit(1)
