# GlyphsFileFormat Overview

Counts and names below reflect the GlyphsSDK spec as of the 18 November 2026 revision. The spec keeps changing; when a number here disagrees with `query_spec.py --list`, trust the script.

## File Format Flavors

| Flavor | Extension | Description |
|--------|-----------|-------------|
| Single File | `.glyphs` | All font data in one OpenStep plist file |
| Package | `.glyphspackage` | Bundle that splits the same data across several files |

Package contents by format version:

| File | v3 | v4 | Content |
|------|----|----|---------|
| `fontinfo.plist` | yes | yes | Main font data |
| `order.plist` | yes | yes | Glyph names in order |
| `UIState.plist` | yes | yes | `displayStrings` |
| `glyphs/*.glyph` | yes | yes | One file per glyph |
| `kerning.plist` | — | yes | `kerningLTR` / `kerningRTL` / `kerningVertical` / `kerningContext`; omitted when there is no kerning |
| `note.md` | — | yes | Font note as UTF-8 Markdown; omitted when empty |
| `features/*.fea` | — | yes | One file per class (`@Name.fea`), prefix (`_Name.fea`), and feature (`tag.fea`) |

## Format Versions

| Version | `--version` | Anchor tag | Schema suffix | Used by | Spec file |
|---------|-------------|-----------|---------------|---------|-----------|
| v2 (format 1) | `2` | `spec-glyphs-1-` | `-1` | Glyphs 1 & 2 | `GlyphsFileFormatv2.md` |
| v3 | `3` | `spec-glyphs-3-` | `-3` | Glyphs 3 | `GlyphsFileFormatv3.md` |
| v4 | `4` (default) | `spec-glyphs-4-` | `-4` | Glyphs 4 | `GlyphsFileFormatv4.md` |

A file without `.formatVersion` is version 1 (the v2 spec).

## Document Top-Level Properties

Required in v3 and v4: `.appVersion`, `.formatVersion`, `fontMaster`, `glyphs`, `unitsPerEm`, `versionMajor`, `versionMinor`.

- **Added in v3**: `axes`, `kerningLTR` / `kerningRTL` / `kerningVertical`, `metrics`, `numbers`, `properties`, `settings`, `stems`, `note`.
- **Added in v4**: `kerningContext`.

## Type Definitions Index

35 definitions in v2, 45 in v3, 49 in v4. The "Since" column gives the first format version that defines the name.

| Name | GS Class | Since | Description |
|------|----------|-------|-------------|
| anchor | GSAnchor | v2 | Anchor point on a glyph layer |
| annotation | GSAnnotation | v2 | Text/arrow/circle annotation |
| attr | - | v2 | Generic attributes dictionary |
| axis | GSAxis | v2 | Designspace variation axis |
| class | GSClass | v2 | OpenType layout class |
| color | - | v2 | RGB / gray / CMYK value or palette reference |
| colorLabel | - | v2 | Color label (index or color) |
| component | GSComponent | v2 | Reference to another glyph |
| customParameter | GSCustomParameter | v2 | Custom parameter key-value |
| displayStrings | - | v2 | Edit View tab strings |
| feature | GSFeature | v2 | OpenType feature |
| featurePrefix | GSFeaturePrefix | v2 | Feature prefix code block |
| fontMaster | GSFontMaster | v2 | Master definition |
| glyph | GSGlyph | v2 | Glyph with layers |
| gradient | GSGradient | v3 | Linear / radial gradient (conic added in v4) |
| gradientColors | - | v3 | Gradient color stop list |
| gradientColorStop | GSColorStop | v3 | One gradient color stop |
| gradientExtend | - | v4 | Gradient behaviour outside its range |
| guide | GSGuide | v2 | Guide line |
| hint | GSHint | v2 | TrueType/PostScript hint |
| image | GSImage | v2 | Background image |
| indexPath | - | v2 | Node index path reference |
| infoProperty | GSInfoProperty | v2 | Font info property |
| infoValue | GSInfoValue | v2 | Localized info value |
| instance | GSInstance | v2 | Export instance |
| kerning | - | v2 | Maps master IDs to kerning definitions |
| kerningContext | - | v4 | Maps kerning contexts to kerning definitions |
| layer | GSLayer | v2 | Glyph layer with shapes |
| layerAttr | - | v3 | Layer attributes |
| lineCap | - | v3 | Stroke cap style |
| metric | GSMetric | v3 | Font-wide metric definition (alignment zone, italic angle, …) |
| metricNumber | GSMetric | v3 | Font-wide named number, usable in feature code |
| metricStem | GSMetric | v3 | Font-wide stem definition |
| metricStore | GSMetricStore | v3 | Per-master metric values |
| node | GSNode | v2 | Path node (point) |
| nodeAttr | - | v4 | Node attributes (e.g. higher-order interpolation) |
| orientation | GSElementOrientation | v2 | Left/center/right orientation |
| palettes | GSPalettes | v2 | `Color Palettes` custom parameter structure |
| partProperty | GSPartProperty | v2 | Smart component property |
| path | GSPath | v2 | Bezier path |
| pos | - | v2 | Position tuple [x, y] |
| scale | - | v2 | Scale tuple [x, y] |
| shadow | GSShadow | v3 | Shape shadow |
| shape | GSShape | v2 | Union of path, component, image and (v4) shape group |
| shapeAttr | - | v3 | Shape drawing attributes |
| shapeGroup | GSShapeGroup | v4 | Group of shapes |
| size | - | v2 | Size tuple [width, height] |
| slant | - | v2 | Slant tuple |
| userData | - | v2 | Custom user data dictionary |

v2-only: `legacyPosition` (string format `"{x, y}"`). Several definitions keep the same name across versions but have a different shape in v2; compare with `query_spec.py <name> --version 2`.

Renames to watch for when reading older notes or code: `attrShape` is now `shapeAttr`; the former single `metric` definition is split into `metric`, `metricNumber`, and `metricStem`.

## v2 vs v3 Key Differences

- **Format marker**: v3 has `.formatVersion = 3`; v2 omits it (implies format 1)
- **Axes**: v3 has top-level `axes` array; v2 uses `customParameters`
- **Kerning**: v3 splits into `kerningLTR`/`kerningRTL`/`kerningVertical`; v2 uses `kerning`/`vertKerning`
- **Positions**: v3 uses `pos: array [x, y]`; v2 uses `position: string "{x, y}"`
- **Components**: v3 has `ref` property; v2 uses `name`
- **Settings**: v3 groups grid/keyboard settings under `settings`; v2 has them at top level
- **Properties**: v3 uses structured `properties` array; v2 uses top-level keys (`designer`, `copyright`, etc.)

## v3 vs v4 Key Differences

- **Format marker**: `.formatVersion = 4`
- **Context kerning**: new top-level `kerningContext` dictionary and `kerningContext` definition
- **Package layout**: kerning, the font note, and feature code move out of `fontinfo.plist` into `kerning.plist`, `note.md`, and `features/*.fea`
- **Colors**: color components are normalized to the range 0…1; a color can also reference the `Color Palettes` custom parameter
- **Gradients**: conic gradients (`GSConicGradient`), `extend` mode (`gradientExtend`), radial `startRadius` / `endRadius` / `angle`
- **Shapes**: `shapeGroup` joins the `shape` union; `shapeAttr` gains `group`, `hidden`, `opacity`, `compositing`, `mask`, `lineJoin`, `strokeGradient`
- **Nodes**: optional fourth element holding `nodeAttr` (e.g. `hoi` for higher-order interpolation)
- **Line caps**: three new axis-aligned cap options (`4`, `5`, `6`)
- **Smaller additions**: `axis.names` and `axis.userData`, `fontMaster.active`, `layer.active`, `instance.id`, `glyph.axes` / `group` / `groupIdx`, `component.traverseAnchors`, `guide.attr` / `slope`, `image.attr`
- **Anchors**: from v4 on, anchor `attr` also holds the user data

In the v4 spec, properties new in v4 carry a "new" badge. `query_spec.py <name>` returns the raw spec text, so look for `alt="new"` in the output.

## JSON Schemas

| Schema | Purpose |
|--------|---------|
| `glyphs-4.schema.json` | v4 single file validation |
| `glyphs-3.schema.json` | v3 single file validation |
| `glyphs-1.schema.json` | v2 single file validation |
| `glyphs-autosave-4.schema.json` | v4 autosave validation |
| `glyphs-autosave-3.schema.json` | v3 autosave validation |
| `glyphs-autosave-1.schema.json` | v2 autosave validation |
| `fontinfo-4.schema.json` | v4 package `fontinfo.plist` |
| `fontinfo-3.schema.json` | v3 package `fontinfo.plist` |
| `fontinfo-autosave-4.schema.json` | v4 package autosave `fontinfo.plist` |
| `fontinfo-autosave-3.schema.json` | v3 package autosave `fontinfo.plist` |

## Validation Tools

Located at `GlyphsSDK/GlyphsFileFormat/`:

- `validate-schema.py` — validates one plist file against one schema: `python3 validate-schema.py SCHEMA PLIST`. Exits silently on success; raises `jsonschema.ValidationError` on a mismatch.
- `requirements.txt` — the validator's dependencies (`openstep_plist`, `jsonschema`).
- `Schemas/` — the JSON Schema files listed above.
- `GlyphsFileFormatv2.glyphs`, `GlyphsFileFormatv3.glyphs`, `GlyphsFileFormatv3.glyphspackage` — example files.

The older `validator/` directory (`validateKeys.py`, `Glyphs2FileSchema.json`, `Glyphs3FileSchema.json`) was removed upstream in July 2026.
