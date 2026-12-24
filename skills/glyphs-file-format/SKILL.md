---
name: glyphs-file-format
description: "Queries GlyphsFileFormat specification (v2/v3/v4) and JSON Schema definitions from GlyphsSDK. Use when looking up .glyphs or .glyphspackage file type definitions, comparing v2 vs v3 vs v4 format changes (Glyphs 2, 3, and 4), browsing format structure, or querying JSON Schema for validation."
---

# GlyphsFileFormat Spec & Schema Skill

Query the `.glyphs` file format specification (v2, v3, and v4) and JSON Schema definitions from GlyphsSDK. Glyphs 2 writes v2, Glyphs 3 writes v3, and Glyphs 4 writes v4. This skill answers two distinct kinds of questions: (1) "What does field X mean and what type is it?" using the human-readable spec, and (2) "How do I validate this file?" using the JSON Schema.

> Run all scripts from this skill's base directory. Prepend the base directory path to `scripts/` when executing.

## Environment

```
${GLYPHS_SDK_PATH}  # Optional: Path to GlyphsSDK directory
```

If the variable is not set, the scripts use the `GlyphsSDK/` submodule at the plugin root (`${CLAUDE_PLUGIN_ROOT}/GlyphsSDK/`). If the variable is set but points to a missing directory, the scripts fail rather than fall back — unset it or fix it.

The v4 spec and the `*-4` schemas need a GlyphsSDK checkout from July 2026 or later. On an older checkout, `--version 4` reports a missing spec file; update the submodule (`git submodule update --remote GlyphsSDK`).

## Two data sources — which to use

| Question | Use | Reason |
|---|---|---|
| What does this key mean? | `query_spec.py` | Spec includes prose descriptions |
| What type is allowed for this key? | `query_spec.py` | Spec shows type + default + range |
| Is this file structurally valid? | `query_schema.py` + the validator script | JSON Schema is machine-checkable |
| What changed from v2 to v3? | `query_spec.py` with `--version 2` then `--version 3` | Spec is per-version |
| What changed from v3 to v4? | `query_spec.py` with `--version 3` then default v4 | v4-only properties carry a "new" badge in the v4 spec |

## Quick Start: Query a Type Definition

```bash
python3 scripts/query_spec.py glyph                # v4 definition (default, Glyphs 4)
python3 scripts/query_spec.py glyph --version 3    # v3 definition (Glyphs 3)
python3 scripts/query_spec.py glyph --version 2    # v2 definition (Glyphs 1 & 2)
```

The default is v4, the format written by the current Glyphs release. Many fonts in circulation are still v3: when the user is on Glyphs 3, or the file's `.formatVersion` is `3`, pass `--version 3` explicitly. If the version is unknown and the answer differs between versions, check the file or ask.

Returns the complete definition from the spec including all properties, types, defaults, and descriptions.

## Quick Start: List All Types

```bash
python3 scripts/query_spec.py --list                # All v4 definitions
python3 scripts/query_spec.py --list --version 3    # All v3 definitions
python3 scripts/query_spec.py --list --version 2    # All v2 definitions
```

Returns `[{name, gs_class}]` for every type in the spec. Use this to discover what's available before drilling into a specific type.

## Quick Start: Query JSON Schema

```bash
python3 scripts/query_schema.py layer                         # glyphs-4 schema (default)
python3 scripts/query_schema.py layer --schema glyphs-3       # v3 schema
python3 scripts/query_schema.py layer --schema glyphs-1       # v2 schema
python3 scripts/query_schema.py --list                         # List all $defs
python3 scripts/query_schema.py --list --schema fontinfo-4     # List fontinfo $defs
```

Available schemas:

| Schema id | Scope |
|---|---|
| `glyphs-1` | v2 main file |
| `glyphs-3` | v3 main file |
| `glyphs-4` | v4 main file |
| `glyphs-autosave-1` | v2 autosave variant |
| `glyphs-autosave-3` | v3 autosave variant |
| `glyphs-autosave-4` | v4 autosave variant |
| `fontinfo-3` | v3 package `fontinfo.plist` |
| `fontinfo-4` | v4 package `fontinfo.plist` |
| `fontinfo-autosave-3` | v3 package fontinfo autosave |
| `fontinfo-autosave-4` | v4 package fontinfo autosave |

Note the naming: the v2 format uses the suffix `-1` (format version 1), not `-2`.

## Quick Start: Validate a .glyphs File

The GlyphsSDK includes a validator that checks one plist file against one schema. It needs `openstep_plist` and `jsonschema` (pinned in `GlyphsFileFormat/requirements.txt`):

```bash
cd "${GLYPHS_SDK_PATH}/GlyphsFileFormat"
python3 validate-schema.py Schemas/glyphs-4.schema.json <file.glyphs>
```

Pick the schema that matches the file: read `.formatVersion` from the file (absent means `glyphs-1`, `3` means `glyphs-3`, `4` means `glyphs-4`), and use the `fontinfo-*` schema for the `fontinfo.plist` inside a `.glyphspackage`. The script prints nothing on success and raises `jsonschema.ValidationError` with the failing path on a mismatch.

## Worked workflow — "What does `kernTop` mean in v3 vs v2?"

```bash
# 1. Confirm the field exists in v3 spec
python3 scripts/query_spec.py glyph --version 3 | grep -A2 kernTop

# 2. Pull the v2 spec for comparison
python3 scripts/query_spec.py glyph --version 2 | grep -A2 kernTop

# 3. If v2 has a different name, query the schema for the legal type
python3 scripts/query_schema.py glyph --schema glyphs-1

# 4. For prose context, fall back to the handbook (see glyphs-web-search skill)
```

This workflow is the canonical pattern for migration questions: spec for semantics, schema for typing, handbook for narrative.

## v2 vs v3 — common migration friction points

| Area | v2 → v3 change | Where to verify |
|---|---|---|
| Format version key | `.formatVersion = 2` → `3` | Spec top-level metadata |
| Master metrics | Flat keys (`ascender`, `capHeight`, …) | `master` definition |
| Metrics in v3 | Indexed `metricValues` array tied to font-level `metrics` definitions | `metric` + `metricValues` |
| Axes | Implicit weight/width | Explicit `axes` array with `name` + `tag` |
| Number values | Floats serialized as strings | Schema relaxes — both float and string accepted in v3 |
| Layers | `associatedMasterId` always required | Now optional for backup / virtual layers |
| Shape model | `paths` + `components` | Unified `shapes` array with `shape` discriminator |

When in doubt, run `query_spec.py` for both versions side-by-side and diff the output.

## v3 vs v4 — what Glyphs 4 changes

| Area | v3 → v4 change | Where to verify |
|---|---|---|
| Format version key | `.formatVersion = 3` → `4` | Spec top-level metadata |
| Context kerning | New top-level `kerningContext` | `kerningContext` definition |
| Package layout | Kerning, font note, and feature code leave `fontinfo.plist` for `kerning.plist`, `note.md`, `features/*.fea` | "File Format Flavors" section of the v4 spec |
| Colors | Components normalized to 0…1; palette references allowed | `color` |
| Gradients | Conic gradients, `extend` mode, radial radii and angle | `gradient`, `gradientExtend` |
| Shapes | `shapeGroup` joins the shape union; new `shapeAttr` keys (`group`, `hidden`, `opacity`, `compositing`, `mask`, `lineJoin`, `strokeGradient`) | `shape`, `shapeAttr`, `shapeGroup` |
| Nodes | Optional fourth element with node attributes (e.g. `hoi`) | `node`, `nodeAttr` |

New definitions in v4: `gradientExtend`, `kerningContext`, `nodeAttr`, `shapeGroup`. See `references/format-overview.md` for the full list including smaller additions.

## Common edge cases

- **SDK not found** → both scripts print a JSON error. Either `GLYPHS_SDK_PATH` points to a missing directory, or the `GlyphsSDK/` submodule is not initialized (`git submodule update --init`).
- **`--list` returns `count: 0`** → the spec file's markup changed upstream and the parser no longer recognizes it. Report it; fall back to `Grep 'spec-glyphs-'` on the spec file directly.
- **Definition names differ between versions** → names get renamed and split across spec revisions (`attrShape` became `shapeAttr`; `metric` was split into `metric`, `metricNumber`, `metricStem`). Run `--list` for the version in question instead of assuming.
- **Type not found in `query_spec.py`** → run `--list` to see canonical names; the spec uses lowerCamelCase (e.g. `infoValue`, not `InfoValue` or `GSInfoValue`).
- **Schema lookup returns nothing for a known field** → JSON Schema uses `$defs` indirection; many fields live under a `$ref` rather than inline. Use `query_schema.py --list` to discover the actual `$def` name.
- **Spec says type is `string` but schema accepts `number`** → v3 is intentionally permissive on numeric fields; both serialise to the same in-memory value when loaded by Glyphs.

## Cross-skill collaboration

| Question | Use this skill | Use instead | Reason |
|---|---|---|---|
| "What field stores X in the file?" | ✅ | — | This is the spec's job |
| "How do I read field X from Python?" | — | `glyphs-python-api` | Python wrapper is the runtime API |
| "How do I write a custom file format that exports to `.glyphs`?" | — | `glyphs-sdk-reference` (FileFormatPlugin) | Plugin lifecycle is in the SDK skill |
| "Show me the chapter explaining glyph names" | — | `glyphs-web-search` | Handbook prose is the right surface |

## Common Workflow

0. **Pin the version** → read `.formatVersion` from the file in question (absent = v2, `3`, or `4`)
1. **Browse structure** → `Read references/format-overview.md` for type index and v2/v3/v4 comparison
2. **Look up definition** → `python3 scripts/query_spec.py <type>` for human-readable spec
3. **Check schema** → `python3 scripts/query_schema.py <type>` for machine-readable JSON Schema
4. **Compare versions** → Query the same name with `--version 2`, `--version 3`, and default v4 to see differences

## Reference

See [references/format-overview.md](references/format-overview.md) for the complete type index and format overview.

## Requirements

- Python 3.10+ (standard library only)
- GlyphsSDK submodule initialized, or `GLYPHS_SDK_PATH` pointing to a GlyphsSDK checkout
- For `validate-schema.py` only: `openstep_plist` and `jsonschema`
