---
name: glyphs-python-api
description: "Queries the Glyphs Python Scripting API reference (classes, functions, constants) built from the GlyphsSDK wrapper source, and marks which symbols exist in Glyphs 3, Glyphs 4, or both. Use when looking up GSFont/GSLayer/GSGlyph Python API properties, searching for scripting methods, reading class documentation, finding code examples for Glyphs Python scripting, or checking whether an API is available in Glyphs 3 versus Glyphs 4."
---

# Glyphs Python API Reference

Python Scripting API reference built from the GlyphsSDK wrapper source. Covers all wrapper classes, standalone helper functions, and constants with their actual values.

## Glyphs 3 or Glyphs 4 — settle this first

The bundled SDK documents the **Glyphs 4** API. Many people still work in Glyphs 3, and code that uses a Glyphs 4-only symbol fails there. Before recommending any API:

1. **Find out which version the user targets.** Use what they said, what the project shows (a `.glyphs` file's `.formatVersion`, a plugin's stated minimum version), or what is installed (`ls /Applications | grep -i glyphs`). If both are installed or nothing settles it, ask.
2. **Glyphs 3 user → pass `--glyphs-version 3` to every query.** Glyphs 4-only symbols are then left out, and asking for one by name returns an error instead of documentation.
3. **Version unknown, or the code must run on both → query without the flag and read `availability`.** Every class, member, function, and constant carries `"availability": "glyphs3+4"` or `"glyphs4-only"`. Do not put a `glyphs4-only` symbol into code for a Glyphs 3 user. If it is the only way to do something, say so and offer a guarded form (`if Glyphs.versionNumber >= 4:`).
4. **Glyphs 3-only symbols** (removed or renamed in Glyphs 4) show up as `glyphs3_only_members` in class output. Their documentation is not bundled; point to the `Glyphs3` branch of GlyphsSDK. Do not use them in code meant for Glyphs 4.

Availability comes from comparing the Glyphs 4 API against symbol names taken from the `Glyphs3` branch (`references/glyphs3-api-baseline.json`), not from upstream's `versionadded` notes, which cover only about a quarter of the Glyphs 4 additions. It reflects what is *documented* for each version. If the baseline file is missing, availability reads `"unknown"`: treat that as unverified, not as available.

```bash
# Everything that differs between Glyphs 3 and Glyphs 4, in one call
python3 scripts/search_api.py --glyphs3-diff
```

## Scripts

> Run all scripts from this skill's base directory. Prepend the base directory path to `scripts/` when executing.

| Script | Purpose | Output |
|--------|---------|--------|
| `search_api.py` | Search/list classes, members, constants, functions | Classes with counts, or search results |
| `read_class.py` | Read class/member/function details | Full properties, methods, types, examples |

## Usage

### Browse Classes

```bash
# List all classes with property/method counts
python3 scripts/search_api.py

# Same, as a Glyphs 3 user sees it
python3 scripts/search_api.py --glyphs-version 3

# Search across classes, properties, methods, constants
python3 scripts/search_api.py --search "layer"

# List all constants with values
python3 scripts/search_api.py --constants

# List standalone functions
python3 scripts/search_api.py --functions
```

### Read Details

```bash
# Full class details (properties + methods + descriptions)
python3 scripts/read_class.py GSFont

# Specific member (type, description, examples, availability)
python3 scripts/read_class.py GSFont --member masters

# Summary (names only, with glyphs4_only_members / glyphs3_only_members)
python3 scripts/read_class.py GSFontMaster --summary

# Cross-reference relationships
python3 scripts/read_class.py GSFont --relationships

# Standalone function details
python3 scripts/read_class.py --function divideCurve

# Glyphs 3 user: Glyphs 4-only symbols are refused
python3 scripts/read_class.py GSFontMaster --member gridMainHorizontal --glyphs-version 3
# → {"error": "GSFontMaster.gridMainHorizontal is Glyphs 4-only and not available in Glyphs 3.", ...}
```

Members also report `version_added` and `deprecated` when upstream documents them.

## Workflow Example

```
User: "How do I access font masters in Python?"

1. Search for relevant classes:
   $ python3 scripts/search_api.py --search "master"
   → GSFontMaster class + related properties

2. Read the class overview:
   $ python3 scripts/read_class.py GSFontMaster --summary
   → All property/method names

3. Get specific member details:
   $ python3 scripts/read_class.py GSFontMaster --member customParameters
   → Description, type, code examples

4. Check relationships:
   $ python3 scripts/read_class.py GSFontMaster --relationships
   → Referenced by GSFont, GSLayer, etc.
```

## Data Sources

| Source | Content |
|--------|---------|
| `ObjectWrapper/GlyphsApp/__init__.py` docstrings | Class descriptions, property types, method params, examples, cross-references, version notes |
| `__init__.py` assignments | Constant actual values (e.g., `LINE = "line"`, `STEM = 0`) |
| `references/glyphs3-api-baseline.json` | Symbol names of the Glyphs 3 API, for the `availability` field |

The documentation is rebuilt from the wrapper docstrings on each run, the same way upstream generates its Sphinx pages. The `index.rst` committed to GlyphsSDK is a stale build product (last refreshed February 2024) and is used only as a fallback when the wrapper source is missing.

## Third-party Plugin APIs

- **Light Table** (Git version control): See the `glyphs-light-table` skill for `lt_*` extensions on GSFont/GSGlyph/GSLayer

## Additional Resources

- **`references/class-index.md`** — Index of all classes grouped by domain (Application / Font / Glyph / Layer-geometry / View / FontInfo / Utility), standalone functions by category, and constants by category, with Glyphs 4-only classes and functions marked. Read this first to navigate quickly before running the search scripts.

## Requirements

- Python 3.10+ (standard library only)
- GlyphsSDK submodule initialized, or `GLYPHS_SDK_PATH` pointing to a GlyphsSDK checkout. A set but wrong `GLYPHS_SDK_PATH` is an error, not a fallback.

## Maintenance

After the `Glyphs3` branch of GlyphsSDK changes, regenerate the baseline from a checkout of that branch:

```bash
python3 scripts/build_glyphs3_baseline.py /path/to/GlyphsSDK-Glyphs3
```
