"""Glyphs 3 vs Glyphs 4 availability of Python API symbols.

The bundled GlyphsSDK tracks the Glyphs 4 branch. Upstream marks most additions
with `.. versionadded:: 4`, but not all of them, and removals or renames are
rarely marked at all. To tell Glyphs 3 users reliably what they can use, this
module compares the current API against a baseline of symbol names taken from
the GlyphsSDK `Glyphs3` branch (`references/glyphs3-api-baseline.json`,
regenerated with `scripts/build_glyphs3_baseline.py`).

Not meant to be executed directly.
"""

import json
from functools import lru_cache
from pathlib import Path

BASELINE_PATH = Path(__file__).parent.parent / "references" / "glyphs3-api-baseline.json"

BOTH = "glyphs3+4"
GLYPHS4_ONLY = "glyphs4-only"
UNKNOWN = "unknown"


@lru_cache(maxsize=1)
def load_baseline() -> dict | None:
    """Load the Glyphs 3 baseline, or None if the file is missing or unreadable."""
    try:
        return json.loads(BASELINE_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def snapshot(classes: list[dict], functions: list[dict], constants: list[dict]) -> dict:
    """Reduce parsed API data to symbol names (the shape stored in the baseline)."""
    return {
        "classes": {
            cls["name"]: sorted(
                {p["name"] for p in cls["properties"]} | {m["name"] for m in cls["methods"]}
            )
            for cls in classes
        },
        "functions": sorted(f["name"] for f in functions),
        "constants": sorted(c["name"] for c in constants),
    }


def class_availability(class_name: str) -> str:
    baseline = load_baseline()
    if baseline is None:
        return UNKNOWN
    return BOTH if class_name in baseline["classes"] else GLYPHS4_ONLY


def member_availability(class_name: str, member_name: str) -> str:
    """Availability of a property or method. Properties and methods share one namespace."""
    baseline = load_baseline()
    if baseline is None:
        return UNKNOWN
    members = baseline["classes"].get(class_name)
    if members is None:
        return GLYPHS4_ONLY
    return BOTH if member_name in members else GLYPHS4_ONLY


def function_availability(name: str) -> str:
    baseline = load_baseline()
    if baseline is None:
        return UNKNOWN
    return BOTH if name in baseline["functions"] else GLYPHS4_ONLY


def constant_availability(name: str) -> str:
    baseline = load_baseline()
    if baseline is None:
        return UNKNOWN
    return BOTH if name in baseline["constants"] else GLYPHS4_ONLY


def removed_members(class_name: str, current_members: set[str]) -> list[str]:
    """Members a class has in Glyphs 3 that the Glyphs 4 API no longer documents."""
    baseline = load_baseline()
    if baseline is None:
        return []
    return sorted(set(baseline["classes"].get(class_name, [])) - current_members)


def allowed(availability: str, glyphs_version: int | None) -> bool:
    """Whether a symbol may be offered to a user on the given Glyphs version."""
    return not (glyphs_version == 3 and availability == GLYPHS4_ONLY)


def diff(current: dict) -> dict:
    """Full Glyphs 3 -> Glyphs 4 difference in symbol names."""
    baseline = load_baseline()
    if baseline is None:
        return {"error": f"Glyphs 3 baseline not found at {BASELINE_PATH}"}

    old_classes, new_classes = baseline["classes"], current["classes"]
    changed = {}
    for name in sorted(set(old_classes) & set(new_classes)):
        added = sorted(set(new_classes[name]) - set(old_classes[name]))
        removed = sorted(set(old_classes[name]) - set(new_classes[name]))
        if added or removed:
            changed[name] = {"glyphs4_only": added, "glyphs3_only": removed}

    def names(key):
        old, new = set(baseline[key]), set(current[key])
        return {"glyphs4_only": sorted(new - old), "glyphs3_only": sorted(old - new)}

    return {
        "baseline": baseline.get("source", {}),
        "classes": {
            "glyphs4_only": sorted(set(new_classes) - set(old_classes)),
            "glyphs3_only": sorted(set(old_classes) - set(new_classes)),
        },
        "members": changed,
        "functions": names("functions"),
        "constants": names("constants"),
    }
