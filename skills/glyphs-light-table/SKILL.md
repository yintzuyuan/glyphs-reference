---
name: glyphs-light-table
description: "Queries Light Table plugin's Python and Objective-C API for Git version control in Glyphs. Use when scripting with Light Table version history, checking glyph/layer modification status (lt_status), loading previous font versions (lt_load_version), restoring glyphs from Git history, or mapping Python API calls to Objective-C selectors (LightTableInterface)."
---

# Light Table API

Git version control for Glyphs via the Light Table plugin (`com.formkunft.LightTable`). The plugin extends `GSFont`, `GSGlyph`, and `GSLayer` with `lt_*` attributes that bridge through a private `_LightTableInterface` Obj-C singleton.

Use this skill whenever the question involves the plugin's version-history surface — checking modification state, listing past commits, loading an older font snapshot, or restoring a single glyph from history.

## Path Resolution

Resolved in this order; the first location that exists is used:

1. `$GLYPHS_LIGHT_TABLE_PATH`
2. `~/Library/Application Support/Glyphs 4/Repositories/Light-Table`
3. `~/Library/Application Support/Glyphs 3/Repositories/Light-Table`

Set `GLYPHS_VERSION=3` or `GLYPHS_VERSION=4` to look in one version's folder only.

API source: `{path}/Python API/lighttable/__init__.py`

The skill exits with a clear error, listing the locations it tried, if none holds the plugin. The script reads whatever copy is installed, so its output reflects that copy's version of the API.

## Scripts

> Run all scripts from this skill's base directory. Prepend the base directory path to `scripts/` when executing.

| Script | Purpose | Output |
|--------|---------|--------|
| `read_api.py` | Parse/search Light Table Python API | JSON: types, extensions, ObjC selectors |

## Usage

```bash
# List all types and extensions
python3 scripts/read_api.py

# Detail for a specific type (enum, GS class, ObjC class, dataclass)
python3 scripts/read_api.py DocumentState
python3 scripts/read_api.py GSFont
python3 scripts/read_api.py RestorationInfo

# Search across all types
python3 scripts/read_api.py --search "restore"
python3 scripts/read_api.py --search "version"
```

## Core concepts

### Two state enums

| Enum | Scope | Values | Used by |
|---|---|---|---|
| `DocumentState` | Font-level repo status | `UNKNOWN`, `NO_FILE`, `NO_REPOSITORY`, `ERROR`, `OPERATIONAL` | `font.lt_document_state` |
| `ObjectStatus` | Per-glyph / per-layer modification | `UNKNOWN`, `UNMODIFIED`, `ADDED`, `MODIFIED` | `glyph.lt_status`, `layer.lt_status` |

A font must reach `DocumentState.OPERATIONAL` before any other `lt_*` call returns meaningful data. Both enums read `UNKNOWN` shortly after a document opens, while Light Table is still gathering information.

There is no "removed" status: a deleted glyph is no longer in `font.glyphs`, so it has nothing to report a status on. Use `font.lt_glyph_changeset_of_record(record)` to compare against a past version.

**Spelling caveat.** Older Light Table releases spell the last member `ObjectStatus.MODIFED` (a typo in the plugin source); the official documentation and newer releases use `MODIFIED`. Run `python3 scripts/read_api.py ObjectStatus` to see which the installed copy has, and in code meant to run on either, compare by value: `glyph.lt_status.value == 3`.

### Data types

| Type | Attributes |
|---|---|
| `Record` | `commit`, `filepath`. A wrapper around a Git commit; it holds no font. |
| `Commit` | `id`, `summary`, `author`, `committer` |
| `Signature` | `name`, `email_address`, `datetime` |
| `Version` | `font` (a `GSFont`), `record`. Obtained by loading a `Record`. |

### Bridge architecture

- `import lighttable` monkey-patches `GSFont`, `GSGlyph`, and `GSLayer` with `lt_*` attributes
- All `lt_*` properties and methods route through the private `_LightTableInterface` Obj-C singleton
- Python's `_` separator maps to Obj-C `:` (see selector mapping below)

### Restoration vs. version loading

| Goal | Call | Scope |
|---|---|---|
| Load entire font at a past commit | `font.lt_load_version(record, callback)` | Asynchronous; hands a `Version` holding a separate `GSFont` to the callback |
| Get a handle to restore a single glyph | `glyph.lt_restoration_info()` → `RestorationInfo` | Glyph-level, surgical |
| Restore one glyph from history | `info.restore_glyph_as_replacement()` | Single glyph, keeps rest of font intact |

Use `lt_load_version` for browsing; use `RestorationInfo` for cherry-picking changes.

## Worked workflow — "Show me what's modified in this glyph since the last commit"

```python
import lighttable
from lighttable import DocumentState, ObjectStatus

font = Glyphs.font

# 1. Guard: is the font actually under Light Table control?
if font.lt_document_state != DocumentState.OPERATIONAL:
    raise SystemExit("Font not in an operational Light Table repo.")

# 2. Iterate glyphs and surface modifications
# (ObjectStatus.MODIFIED has value 3; older plugin copies spell it MODIFED)
modified = [g for g in font.glyphs if g.lt_status.value == 3]
print(f"{len(modified)} modified glyphs:")
for g in modified:
    print(f"  {g.name}")

# 3. To roll back one glyph
target = font.glyphs["A"]
info = target.lt_restoration_info()
if info:
    info.restore_glyph_as_replacement()
```

This is the canonical pattern: check `DocumentState` first, then filter on `ObjectStatus`, then act with `RestorationInfo` for fine-grained restores.

## Worked workflow — "List the last N commits and load one"

```python
import lighttable

font = Glyphs.font
records = font.lt_available_records   # list[Record], or None outside a Git repository

# Show last 5
for r in (records or [])[:5]:
    print(r.commit.id, r.commit.summary, r.commit.author.datetime)

# Load the second-most-recent
def on_loaded(version, error):
    if error is not None:
        print("Load failed:", error)
        return
    print("Loaded:", version.font, "from", version.record.commit.summary)

font.lt_load_version(records[1], on_loaded)
```

The callback runs asynchronously after Light Table finishes the load. It receives two arguments: a `Version` and an `NSError`. On success the error is `None`; on failure the version is `None`.

## ObjC selector mapping

Python's `_` maps to Obj-C `:`. Trailing `_` keeps the trailing colon. Examples:

| Python | Obj-C selector |
|---|---|
| `documentStateOfFont_` | `documentStateOfFont:` |
| `font_loadVersionForRecord_completionHandler_` | `font:loadVersionForRecord:completionHandler:` |
| `lt_restoration_info` | (Python helper; no direct selector) |

Run `python3 scripts/read_api.py <TypeName>` and look at the `objc_selector` fields to see all bridges.

## Common edge cases

- **Light Table not installed** → `import lighttable` raises `ModuleNotFoundError`. Catch and degrade gracefully.
- **Font not saved, or not in a Git repo** → `font.lt_document_state` is `DocumentState.NO_FILE` or `DocumentState.NO_REPOSITORY`, and `font.lt_available_records` is `None`; do not proceed with history calls.
- **Repository problem** → `DocumentState.ERROR`.
- **Right after opening** → states read `UNKNOWN` until Light Table has evaluated the document. Re-query after a short delay.
- **`lt_restoration_info()` returns `None`** → the glyph is unchanged or has no recoverable history; this is expected, not an error.
- **`lt_load_version` callback never fires** → ensure the script holds a strong reference to the callback; weak references get collected before Light Table's async load completes.

## Cross-skill collaboration

| Question | Use this skill | Use instead | Reason |
|---|---|---|---|
| "What `lt_*` properties does GSGlyph have?" | ✅ | — | Light Table-specific surface |
| "What does `glyph.layers` do (no `lt_` prefix)?" | — | `glyphs-python-api` | Core Python API |
| "What's the Obj-C selector for `lt_load_version`?" | ✅ | — | This skill exposes selector mapping |
| "What's the Obj-C protocol of `_LightTableInterface`?" | partial | `glyphs-objc-headers` | Header search for the underlying protocol declarations |
| "Where do I install Light Table?" | — | `glyphs-packages` | Plugin discovery + install |

## Prerequisites

- Light Table installed in Glyphs (`com.formkunft.LightTable`)
- Font in a Git repository
- Script runs in Glyphs context (`import lighttable`)

## Reference

See [references/api-overview.md](references/api-overview.md) for architecture details, full Python↔ObjC mapping patterns, and ObjC runtime class list.
