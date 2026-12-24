#!/usr/bin/env python3
"""Read Glyphs Python API class/member/function details.

Usage:
    read_class.py GSFont                   # Full class details
    read_class.py GSFont --member masters  # Specific member
    read_class.py GSFont --summary         # Names only
    read_class.py GSFont --relationships   # Cross-references
    read_class.py --function divideCurve   # Standalone function

Every class, member, and function carries an "availability" field:
"glyphs3+4" or "glyphs4-only". Add --glyphs-version 3 to leave out what
Glyphs 3 does not have; asking for a Glyphs 4-only symbol then returns an error.
"""

import argparse
from pathlib import Path

import _availability
import _sdk_utils
import _parse_rst

_GLYPHS3_ONLY_NOTE = (
    "Exists in Glyphs 3 but not in the Glyphs 4 API. Not documented in the bundled "
    "SDK; see the Glyphs3 branch of GlyphsSDK for details."
)


def _find_class(name: str, classes: list[dict]) -> dict | None:
    """Find a class by name (case-insensitive)."""
    name_lower = name.lower()
    for cls in classes:
        if cls["name"].lower() == name_lower:
            return cls
    return None


def _annotate_class(cls: dict, glyphs_version: int | None) -> dict:
    """Add availability to a class and its members; drop Glyphs 4-only members for Glyphs 3."""
    name = cls["name"]

    def members(items):
        result = []
        for item in items:
            availability = _availability.member_availability(name, item["name"])
            if _availability.allowed(availability, glyphs_version):
                result.append({**item, "availability": availability})
        return result

    current = {m["name"] for m in cls["properties"]} | {m["name"] for m in cls["methods"]}
    annotated = {
        **cls,
        "availability": _availability.class_availability(name),
        "properties": members(cls["properties"]),
        "methods": members(cls["methods"]),
    }
    removed = _availability.removed_members(name, current)
    if removed:
        annotated["glyphs3_only_members"] = removed
        annotated["glyphs3_only_note"] = _GLYPHS3_ONLY_NOTE
    return annotated


def _glyphs4_only_error(what: str) -> dict:
    return {
        "error": f"{what} is Glyphs 4-only and not available in Glyphs 3.",
        "availability": _availability.GLYPHS4_ONLY,
    }


def read_class_info(name: str, rst_path: Path, glyphs_version: int | None = None) -> dict | None:
    """Read full class details including all properties and methods."""
    classes = _parse_rst.parse_classes(rst_path)
    cls = _find_class(name, classes)
    if cls is None:
        return None
    if not _availability.allowed(_availability.class_availability(cls["name"]), glyphs_version):
        return _glyphs4_only_error(cls["name"])
    return _annotate_class(cls, glyphs_version)


def read_member(
    class_name: str, member_name: str, rst_path: Path, glyphs_version: int | None = None
) -> dict | None:
    """Read a specific property or method from a class."""
    classes = _parse_rst.parse_classes(rst_path)
    cls = _find_class(class_name, classes)
    if cls is None:
        return None

    member_lower = member_name.lower()
    found = None
    for prop in cls["properties"]:
        if prop["name"].lower() == member_lower:
            found = {**prop, "member_type": "property", "class": cls["name"]}
            break
    if found is None:
        for method in cls["methods"]:
            if method["name"].lower() == member_lower:
                found = {**method, "member_type": "method", "class": cls["name"]}
                break

    if found is None:
        current = {m["name"] for m in cls["properties"]} | {m["name"] for m in cls["methods"]}
        for removed in _availability.removed_members(cls["name"], current):
            if removed.lower() == member_lower:
                return {
                    "name": removed,
                    "class": cls["name"],
                    "availability": "glyphs3-only",
                    "note": _GLYPHS3_ONLY_NOTE,
                }
        return None

    availability = _availability.member_availability(cls["name"], found["name"])
    if not _availability.allowed(availability, glyphs_version):
        return _glyphs4_only_error(f"{cls['name']}.{found['name']}")
    return {**found, "availability": availability}


def read_class_summary(name: str, rst_path: Path, glyphs_version: int | None = None) -> dict | None:
    """Read class summary (property/method names only)."""
    info = read_class_info(name, rst_path, glyphs_version)
    if info is None or "error" in info:
        return info
    summary = {
        "name": info["name"],
        "description": info["description"],
        "availability": info["availability"],
        "properties": [p["name"] for p in info["properties"]],
        "methods": [m["name"] for m in info["methods"]],
    }
    glyphs4_only = sorted(
        m["name"] for m in info["properties"] + info["methods"]
        if m["availability"] == _availability.GLYPHS4_ONLY
    )
    if glyphs4_only:
        summary["glyphs4_only_members"] = glyphs4_only
    for key in ("glyphs3_only_members", "glyphs3_only_note", "deprecated"):
        if key in info:
            summary[key] = info[key]
    return summary


def read_relationships(name: str, rst_path: Path) -> dict | None:
    """Read cross-reference relationships for a class."""
    classes = _parse_rst.parse_classes(rst_path)
    cls = _find_class(name, classes)
    if cls is None:
        return None

    # Forward references (classes this class mentions)
    references = cls.get("cross_references", [])

    # Reverse references (classes that mention this class)
    referenced_by = []
    for other in classes:
        if other["name"] == cls["name"]:
            continue
        if cls["name"] in other.get("cross_references", []):
            referenced_by.append(other["name"])

    return {
        "name": cls["name"],
        "references": references,
        "referenced_by": sorted(referenced_by),
    }


def read_function(name: str, rst_path: Path, glyphs_version: int | None = None) -> dict | None:
    """Read a standalone function by name."""
    functions = _parse_rst.parse_standalone_functions(rst_path)
    name_lower = name.lower()
    for func in functions:
        if func["name"].lower() == name_lower:
            availability = _availability.function_availability(func["name"])
            if not _availability.allowed(availability, glyphs_version):
                return _glyphs4_only_error(f"{func['name']}()")
            return {**func, "availability": availability}
    return None


def _glyphs3_only_class(name: str) -> dict | None:
    """Describe a class that Glyphs 3 documents and the Glyphs 4 API does not."""
    baseline = _availability.load_baseline()
    if baseline is None:
        return None
    for known, members in baseline["classes"].items():
        if known.lower() == name.lower():
            return {
                "name": known,
                "availability": "glyphs3-only",
                "members": members,
                "note": _GLYPHS3_ONLY_NOTE,
            }
    return None


def _output(result: dict | None, not_found: str, class_name: str | None = None):
    if result is None and class_name:
        result = _glyphs3_only_class(class_name)
    if result is None:
        _sdk_utils.output_error(not_found)
    if "error" in result:
        _sdk_utils.output_json(result)
        raise SystemExit(1)
    _sdk_utils.output_json(result)


def main():
    parser = argparse.ArgumentParser(description="Read Glyphs Python API details")
    parser.add_argument("class_name", nargs="?", help="Class name (e.g., GSFont)")
    parser.add_argument("--member", "-m", help="Specific member name")
    parser.add_argument("--summary", "-s", action="store_true", help="Names only")
    parser.add_argument("--relationships", "-r", action="store_true", help="Cross-references")
    parser.add_argument("--function", "-f", dest="func_name", help="Standalone function name")
    parser.add_argument(
        "--glyphs-version", type=int, choices=[3, 4],
        help="Glyphs version the user works with; 3 leaves out Glyphs 4-only symbols",
    )
    args = parser.parse_args()
    version = args.glyphs_version

    try:
        rst_path = _sdk_utils.get_sphinx_rst_path()
    except FileNotFoundError as e:
        _sdk_utils.output_error(str(e))

    if args.func_name:
        _output(read_function(args.func_name, rst_path, version), f"Function not found: {args.func_name}")
        return

    if not args.class_name:
        _sdk_utils.output_error("Provide a class name or --function")

    if args.member:
        _output(
            read_member(args.class_name, args.member, rst_path, version),
            f"Member not found: {args.class_name}.{args.member}",
        )
    elif args.summary:
        _output(
            read_class_summary(args.class_name, rst_path, version),
            f"Class not found: {args.class_name}", args.class_name,
        )
    elif args.relationships:
        _output(read_relationships(args.class_name, rst_path), f"Class not found: {args.class_name}")
    else:
        _output(
            read_class_info(args.class_name, rst_path, version),
            f"Class not found: {args.class_name}", args.class_name,
        )


if __name__ == "__main__":
    main()
