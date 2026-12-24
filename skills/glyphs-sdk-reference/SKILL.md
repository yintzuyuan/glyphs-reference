---
name: glyphs-sdk-reference
description: "Queries GlyphsSDK plugin development reference with AST-based analysis of 7 plugin base classes, marking which methods exist in Glyphs 3, Glyphs 4, or both. Use when looking up plugin lifecycle methods, browsing Python Templates and Samples, understanding GlyphsReporter/GlyphsFilter/GlyphsPalette base class APIs for plugin development, or migrating a plugin from Glyphs 3 to Glyphs 4."
---

# GlyphsSDK Reference

Plugin development reference extracted from GlyphsSDK. Covers plugin base class methods, templates, and sample implementations.

## Glyphs 3 or Glyphs 4 — settle this first

The bundled SDK is the **Glyphs 4** branch. Many plugin authors still target Glyphs 3. Before writing plugin code, find out which version the plugin must run on (what the user said, an existing `Info.plist`, what is installed under `/Applications`), and ask if it is unclear.

- **Base class methods** carry `"availability": "glyphs3+4"` or `"glyphs4-only"`. For a Glyphs 3 plugin pass `--glyphs-version 3` to `search_methods.py`; Glyphs 4-only methods are then left out. Never have a Glyphs 3 plugin rely on a `glyphs4-only` method.
- **Methods Glyphs 3 has but Glyphs 4 dropped** appear as `glyphs3_only_methods` on the class (currently `GeneralPlugin.title`).
- **Templates and samples are the Glyphs 4 versions and are not marked per version.** They differ from the Glyphs 3 templates in small ways: return type annotations such as `-> GSFont | None` (needs Python 3.10+), `from Cocoa import …` in place of `from AppKit import …`, and no `UpdateFeedURL` / `productPageURL` / `productReleaseNotes` keys in `Info.plist`. For a plugin that must run in Glyphs 3, use the templates from the `Glyphs3` branch: `https://github.com/schriftgestalt/GlyphsSDK/tree/Glyphs3/Python%20Templates`.
- **Migrating a plugin to Glyphs 4:** read `${GLYPHS_SDK_PATH}/Python Samples/Migrate to Glyphs 4.md` (short, and upstream still marks it work in progress).

## Scripts

> Run all scripts from this skill's base directory. Prepend the base directory path to `scripts/` when executing.

| Script | Purpose | Output |
|--------|---------|--------|
| `search_methods.py` | AST analysis of plugins.py — 7 plugin base classes and their methods | Classes + methods with type classification |
| `list_templates.py` | List all Python Templates (9) and Samples (10) | Name + type + plugin_type + path |
| `read_template.py` | Read template/sample source code + README + AST info | Source + classes + imports + readme |

## Usage

### Plugin Methods

```bash
# List all 7 plugin base classes with methods
python3 scripts/search_methods.py

# Methods for a specific plugin type
python3 scripts/search_methods.py --plugin reporter

# Same, limited to what Glyphs 3 has
python3 scripts/search_methods.py --plugin reporter --glyphs-version 3

# Search methods across all classes
python3 scripts/search_methods.py --search foreground

# Identify a specific method
python3 scripts/search_methods.py --method drawForegroundForLayer_options_
```

**Method type classification:**

| Type | Meaning | AST rule |
|------|---------|----------|
| `protocol` | ObjC protocol method | Name ends with `_` |
| `python_helper` | Python convenience method | Has `@objc.python_method` decorator |
| `python_wrapped` | Python method override | Other methods |

### Templates & Samples

```bash
# List all templates + samples
python3 scripts/list_templates.py

# Only templates
python3 scripts/list_templates.py --type template

# Only samples
python3 scripts/list_templates.py --type sample
```

### Read Source Code

```bash
# Read a template (with README)
python3 scripts/read_template.py reporter

# Filter with specific variant
python3 scripts/read_template.py filter --variant "without dialog"

# Read a sample by name
python3 scripts/read_template.py "Smiley Panel Plugin"

# Read drawingTools.py
python3 scripts/read_template.py --drawing-tools
```

## Workflow Example

```
User: "How do I implement a Reporter plugin?"

1. Check available methods:
   $ python3 scripts/search_methods.py --plugin reporter
   → All methods with types and docstrings

2. Get the template:
   $ python3 scripts/read_template.py reporter
   → Source code + README guide

3. Check a sample for real-world patterns:
   $ python3 scripts/read_template.py "Smiley Panel Plugin"
   → Working example with AST analysis
```

## Templates Available

| Name | Plugin Type | Variant |
|------|-------------|---------|
| Reporter | Reporter | — |
| Palette | Palette | — |
| General Plugin | General | — |
| SelectTool | SelectTool | — |
| TemplateBinarySource | TemplateBinarySource | — |
| Filter (without dialog) | Filter | without dialog |
| Filter (dialog with xib) | Filter | dialog with xib |
| File Format (dialog with vanilla) | FileFormat | dialog with vanilla |
| File Format (dialog with xib) | FileFormat | dialog with xib |

## Samples Available

| Name | Type |
|------|------|
| Callback for context menu | Standalone script |
| Document exported | Standalone script |
| Draw In Font View Example | Reporter bundle |
| Feature Code Generator | General bundle |
| Kern Table Subsetter | General bundle |
| MultipleTools | SelectTool bundle |
| Plugin Preferences | README only |
| Plugin With Window | General bundle |
| Smiley Panel Plugin | Palette bundle |
| Update Feature.glyphsPlugin | General bundle |

Upstream adds samples from time to time; `list_templates.py --type sample` is authoritative.

## Additional Resources

- **`references/template-catalog.md`** — Catalog of the 7 plugin base classes (with method counts), 9 Python Templates with variants, and the working samples. Includes method-type classification rules (`protocol` / `python_helper` / `python_wrapped`) and cross-references to companion skills. Read this first to pick the right base class.

## Requirements

- Python 3.10+ (standard library only)
- GlyphsSDK submodule initialized, or `GLYPHS_SDK_PATH` pointing to a GlyphsSDK checkout
