#!/usr/bin/env python3
"""Regenerate references/glyphs3-api-baseline.json (maintainer tool).

Usage:
    build_glyphs3_baseline.py <path-to-GlyphsSDK-checkout-of-Glyphs3-branch>

Get a checkout with:
    git clone --branch Glyphs3 --depth 1 https://github.com/schriftgestalt/GlyphsSDK.git

The baseline holds symbol names only. It lets the query scripts mark which
parts of the (Glyphs 4) API also exist in Glyphs 3.
"""

import json
import subprocess
import sys
from pathlib import Path

import _availability
import _parse_rst


def _git(sdk: Path, *args: str) -> str:
    try:
        return subprocess.run(
            ["git", "-C", str(sdk), *args], capture_output=True, text=True, check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sdk = Path(sys.argv[1]).expanduser().resolve()
    rst_path = sdk / "ObjectWrapper" / "Sphinx Documentation" / "sphinx folder" / "index.rst"
    init_py_path = sdk / "ObjectWrapper" / "GlyphsApp" / "__init__.py"
    if not init_py_path.is_file():
        sys.exit(f"Not a GlyphsSDK checkout: {sdk}")

    data = _availability.snapshot(
        _parse_rst.parse_classes(rst_path),
        _parse_rst.parse_standalone_functions(rst_path),
        _parse_rst.parse_constants(rst_path, init_py_path),
    )
    data = {
        "source": {
            "repository": "https://github.com/schriftgestalt/GlyphsSDK",
            "branch": "Glyphs3",
            "commit": _git(sdk, "rev-parse", "--short", "HEAD"),
            "commit_date": _git(sdk, "log", "-1", "--format=%ad", "--date=short"),
            "doc_source": _parse_rst.doc_source(rst_path),
        },
        **data,
    }
    out = _availability.BASELINE_PATH
    out.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"Wrote {out}: {len(data['classes'])} classes, "
        f"{len(data['functions'])} functions, {len(data['constants'])} constants"
    )


if __name__ == "__main__":
    main()
