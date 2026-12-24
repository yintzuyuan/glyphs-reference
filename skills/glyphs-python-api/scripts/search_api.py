#!/usr/bin/env python3
"""Search and list Glyphs Python API classes, members, and constants.

Usage:
    search_api.py                     # List all classes with counts
    search_api.py --search "layer"    # Cross-type search
    search_api.py --constants         # List all constants
    search_api.py --functions         # List standalone functions
    search_api.py --glyphs3-diff      # Everything that differs between Glyphs 3 and 4

Every result carries an "availability" field: "glyphs3+4" or "glyphs4-only".
Add --glyphs-version 3 to any query to leave out what Glyphs 3 does not have.
"""

import argparse
from pathlib import Path

import _availability
import _sdk_utils
import _parse_rst


def list_classes(rst_path: Path, glyphs_version: int | None = None) -> list[dict]:
    """List all classes with property/method counts."""
    classes = _parse_rst.parse_classes(rst_path)
    result = []
    for cls in classes:
        availability = _availability.class_availability(cls["name"])
        if not _availability.allowed(availability, glyphs_version):
            continue
        properties = [
            p for p in cls["properties"]
            if _availability.allowed(
                _availability.member_availability(cls["name"], p["name"]), glyphs_version
            )
        ]
        methods = [
            m for m in cls["methods"]
            if _availability.allowed(
                _availability.member_availability(cls["name"], m["name"]), glyphs_version
            )
        ]
        entry = {
            "name": cls["name"],
            "description": cls["description"][:120] + ("..." if len(cls["description"]) > 120 else ""),
            "property_count": len(properties),
            "method_count": len(methods),
            "availability": availability,
        }
        if cls.get("deprecated"):
            entry["deprecated"] = cls["deprecated"]
        result.append(entry)
    return result


def list_constants(
    rst_path: Path, init_py_path: Path, glyphs_version: int | None = None
) -> list[dict]:
    """List all constants with values and categories."""
    result = []
    for const in _parse_rst.parse_constants(rst_path, init_py_path):
        availability = _availability.constant_availability(const["name"])
        if _availability.allowed(availability, glyphs_version):
            result.append({**const, "availability": availability})
    return result


def list_functions(rst_path: Path, glyphs_version: int | None = None) -> list[dict]:
    """List all standalone functions."""
    functions = _parse_rst.parse_standalone_functions(rst_path)
    result = []
    for f in functions:
        availability = _availability.function_availability(f["name"])
        if not _availability.allowed(availability, glyphs_version):
            continue
        result.append({
            "name": f["name"],
            "params": f["params"],
            "description": f["description"][:120] + ("..." if len(f["description"]) > 120 else ""),
            "return_type": f.get("return_type", ""),
            "availability": availability,
        })
    return result


def search(
    query: str, rst_path: Path, init_py_path: Path, glyphs_version: int | None = None
) -> list[dict]:
    """Search across classes, properties, methods, constants, and functions."""
    q = query.lower()
    results = []

    def add(entry: dict, availability: str, source: dict | None = None):
        if not _availability.allowed(availability, glyphs_version):
            return
        entry["availability"] = availability
        if source:
            for key in ("version_added", "deprecated"):
                if source.get(key):
                    entry[key] = source[key]
        results.append(entry)

    # Search classes
    classes = _parse_rst.parse_classes(rst_path)
    for cls in classes:
        class_availability = _availability.class_availability(cls["name"])
        if q in cls["name"].lower():
            add(
                {"type": "class", "name": cls["name"], "description": cls["description"][:120]},
                class_availability,
                cls,
            )

        # Search properties
        for prop in cls["properties"]:
            if q in prop["name"].lower():
                add(
                    {
                        "type": "property",
                        "name": prop["name"],
                        "class": cls["name"],
                        "property_type": prop.get("type", ""),
                    },
                    _availability.member_availability(cls["name"], prop["name"]),
                    prop,
                )

        # Search methods
        for method in cls["methods"]:
            if q in method["name"].lower():
                add(
                    {
                        "type": "method",
                        "name": method["name"],
                        "class": cls["name"],
                        "params": method.get("params", ""),
                    },
                    _availability.member_availability(cls["name"], method["name"]),
                    method,
                )

    # Search standalone functions
    functions = _parse_rst.parse_standalone_functions(rst_path)
    for func in functions:
        if q in func["name"].lower():
            add(
                {"type": "function", "name": func["name"], "params": func["params"]},
                _availability.function_availability(func["name"]),
                func,
            )

    # Search constants
    constants = _parse_rst.parse_constants(rst_path, init_py_path)
    for const in constants:
        if q in const["name"].lower():
            add(
                {
                    "type": "constant",
                    "name": const["name"],
                    "value": const["value"],
                    "category": const["category"],
                },
                _availability.constant_availability(const["name"]),
            )

    return results


def glyphs3_diff(rst_path: Path, init_py_path: Path) -> dict:
    """Every symbol that exists in only one of Glyphs 3 and Glyphs 4."""
    current = _availability.snapshot(
        _parse_rst.parse_classes(rst_path),
        _parse_rst.parse_standalone_functions(rst_path),
        _parse_rst.parse_constants(rst_path, init_py_path),
    )
    return _availability.diff(current)


def main():
    parser = argparse.ArgumentParser(description="Search Glyphs Python API")
    parser.add_argument("--search", "-s", help="Search query")
    parser.add_argument("--constants", "-c", action="store_true", help="List all constants")
    parser.add_argument("--functions", "-f", action="store_true", help="List standalone functions")
    parser.add_argument(
        "--glyphs3-diff", action="store_true",
        help="List every symbol that exists in only one of Glyphs 3 and Glyphs 4",
    )
    parser.add_argument(
        "--glyphs-version", type=int, choices=[3, 4],
        help="Glyphs version the user works with; 3 leaves out Glyphs 4-only symbols",
    )
    args = parser.parse_args()

    try:
        rst_path = _sdk_utils.get_sphinx_rst_path()
        init_py_path = _sdk_utils.get_init_py_path()
    except FileNotFoundError as e:
        _sdk_utils.output_error(str(e))

    version = args.glyphs_version
    if args.glyphs3_diff:
        _sdk_utils.output_json(glyphs3_diff(rst_path, init_py_path))
    elif args.search:
        _sdk_utils.output_json(search(args.search, rst_path, init_py_path, version))
    elif args.constants:
        _sdk_utils.output_json(list_constants(rst_path, init_py_path, version))
    elif args.functions:
        _sdk_utils.output_json(list_functions(rst_path, version))
    else:
        _sdk_utils.output_json(list_classes(rst_path, version))


if __name__ == "__main__":
    main()
