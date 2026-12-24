# Glyphs Python API — Class / Function / Constant Index

Quick navigation index for the classes, standalone functions, and constants exposed by the Glyphs.app Python Scripting API. Use this as a map before running `scripts/search_api.py` or `scripts/read_class.py`.

Numbers reflect the Glyphs 4 API (GlyphsSDK `Glyphs4` branch, November 2026): 39 classes, 18 functions, 139 constants. The scripts are authoritative; when a count here disagrees with their output, trust the scripts.

**Glyphs 3 vs Glyphs 4.** Items marked *(4)* exist in Glyphs 4 only. This index marks whole classes and functions; individual members are marked by the scripts (`"availability": "glyphs4-only"`). For the complete list of differences run `python3 scripts/search_api.py --glyphs3-diff`.

## Class index (39 classes by domain)

### Application

| Class | Props | Methods | Purpose |
|---|---:|---:|---|
| `GSApplication`None | 24 | 14 | Top-level `Glyphs` object — windows, fonts, callbacks |
| `GSDocument`None | 2 | 0 | Document container for a font |
| `GSUserNotification` *(4)* | 5 | 5 | User notification; set properties, then `deliver()` |

### Font · Master · Instance

| Class | Props | Methods | Purpose |
|---|---:|---:|---|
| `GSFont`None | 66 | 14 | The font object (most-used entry point) |
| `GSAxis`None | 5 | 0 | Variable font axis |
| `GSMetric`None | 7 | 0 | Linked metrics & stems |
| `GSFontMaster`None | 28 | 2 | Master in the "Masters" pane |
| `GSAlignmentZone`None | 2 | 0 | Master blue / other zones |
| `GSInstance`None | 62 | 3 | Instance in the "Exports" pane |
| `GSNameParticle` *(4)* | 9 | 2 | Building block of an instance name |
| `GSCustomParameter`None | 4 | 0 | Custom parameter name/value pair |

### OpenType definitions

| Class | Props | Methods | Purpose |
|---|---:|---:|---|
| `GSClass`None | 5 | 0 | OT class definition |
| `GSFeaturePrefix`None | 5 | 0 | Standalone lookup / pre-feature code |
| `GSFeature`None | 7 | 1 | OT feature definition |

### Glyph

| Class | Props | Methods | Purpose |
|---|---:|---:|---|
| `GSGlyph`None | 50 | 5 | Glyph in the font |
| `GSGlyphInfo`None | 17 | 0 | Glyph metadata (Unicode, category, script) |

### Layer & geometry

| Class | Props | Methods | Purpose |
|---|---:|---:|---|
| `GSLayer`None | 49 | 23 | Layer of a glyph (the geometry container) |
| `GSAnchor`None | 6 | 1 | Anchor point |
| `GSComponent`None | 24 | 3 | Component reference |
| `GSGlyphReference`None | 1 | 0 | Lightweight reference |
| `GSSmartComponentAxis`None | 4 | 0 | Smart-component axis |
| `GSShape`None | 2 | 0 | Base shape class |
| `GSPath`None | 11 | 4 | Closed/open path |
| `GSNode`None | 11 | 3 | Node on a path |
| `GSPathSegment`None | 2 | 12 | Bezier segment between two nodes |
| `GSGuide`None | 8 | 1 | Guide line |
| `GSAnnotation`None | 5 | 0 | Annotation marker |
| `GSHint`None | 20 | 0 | Hint (PostScript / TrueType / corner) |
| `GSBackgroundImage`None | 10 | 3 | Layer background image |
| `GSGradient`None | 6 | 0 | Gradient fill |

### View / UI

| Class | Props | Methods | Purpose |
|---|---:|---:|---|
| `GSEditViewController`None | 22 | 3 | Edit tab view controller |
| `PreviewTextWindow`None | 4 | 3 | Preview text window |

### Font Info value types

| Class | Props | Methods | Purpose |
|---|---:|---:|---|
| `GSInfoValueLocalized` *(4)* | 3 | 0 | Localized info value (per language) |
| `GSInfoValueSingle` *(4)* | 2 | 0 | Single-value info |
| `GSInfoValue` *(4)* | 3 | 0 | Generic info value |
| `GSMetricStore` *(4)* | 5 | 0 | Per-master metric value with type tag |

The Glyphs 3 API documents these four under different names: `GSFontInfoValueLocalized`, `GSFontInfoValueSingle`, `GSFontInfoValue`, and `GSMetricValue`. Those names are not in the bundled (Glyphs 4) documentation.

### Utility

| Class | Props | Methods | Purpose |
|---|---:|---:|---|
| `NSAffineTransform`None | 1 | 4 | Affine transform (Apple) |
| `NSMenu`None | 0 | 2 | Menu helpers (`append`, `insert`) |
| `NSMenuItem`None | 0 | 2 | Menu item constructor helper |

## Standalone function index (18 functions, 5 categories)

| Category | Functions |
|---|---|
| Bezier geometry | `divideCurve`, `pointOnLine` *(4)*, `pointOnQuadratic` *(4)*, `distance`, `addPoints`, `subtractPoints`, `scalePoint` |
| Path ops | `removeOverlap`, `subtractPaths`, `intersectPaths` |
| File dialogs | `GetSaveFile`, `GetOpenFile`, `GetFolder` |
| UI dialogs | `Message`, `AskString`, `PickGlyphs` |
| Logging | `LogToConsole`, `LogError` |

## Constants index (139 constants, 17 categories)

Category names are the ones `search_api.py --constants` reports.

| Category | Count | Examples |
|---|---:|---|
| Node Types | 4 | `LINE`, `CURVE`, `QCURVE`, `OFFCURVE` |
| Path Attributes | 18 | `FILL`, `FILLCOLOR`, `STROKEWIDTH`, `GRADIENT`, `SHADOW`, `INNERSHADOW`, `MASK` |
| File Format Versions | 4 | `GSFormatVersion1`, `GSFormatVersion3`, `GSFormatVersion4` *(4)*, `GSFormatVersionCurrent` |
| Export Formats | 7 | `OTF`, `TTF`, `VARIABLE`, `UFO`, `WOFF`, `WOFF2`, `PLAIN` |
| Info Property Keys | 26 | `GSPropertyNameFamilyNamesKey`, `GSPropertyNameVendorIDKey`, … |
| Instance Types | 2 | `INSTANCETYPESINGLE`, `INSTANCETYPEVARIABLE` |
| Hint Types | 13 | `STEM`, `CORNER`, `CAP`, `BRUSH`, `TTSNAP`, `TTSTEM`, `GSHintTypeTopGhost` *(4)*, … |
| Hint Option | 5 | TrueType hint options |
| Menu Tags | 10 | `APP_MENU`, `FILE_MENU`, `EDIT_MENU`, … `HELP_MENU` |
| Menu States | 3 | `ONSTATE`, `OFFSTATE`, `MIXEDSTATE` |
| Callback Keys | 15 | `DRAWFOREGROUND`, `DRAWBACKGROUND`, `MOUSEMOVED`, `UPDATEINTERFACE`, `DOCUMENTOPENED`, `TABDIDOPEN`, … |
| Writing Directions | 5 | `GSBIDI`, `GSLTR`, `GSRTL`, `GSVertical`, … |
| Shape Type | 2 | `GSShapeTypePath`, `GSShapeTypeComponent` |
| Annotation Types | 5 | `TEXT`, `ARROW`, `CIRCLE`, … |
| Inspector Sizes | 4 | `GSInspectorSizeSmall`, … |
| Metrics Types | 10 | `GSMetricsTypeAscender`, `GSMetricsTypeCapHeight`, … |
| Component Alignment | 6 | `GSAlignmentDefault` *(4)*, `GSAlignmentForce` *(4)*, … (all six are Glyphs 4-only) |

Renamed between versions: Glyphs 3 has `TOPGHOST` / `BOTTOMGHOST`, Glyphs 4 has `GSHintTypeTopGhost` / `GSHintTypeBottomGhost`; three PostScript-name property keys are spelled differently (`--glyphs3-diff` lists them). `GSFormatVersion4`, `GSHintTypeTopGhost`, `GSHintTypeBottomGhost`, and `GSAlignmentDisable` are documented upstream but have no value assigned in the wrapper source, so the scripts report an empty value for them.

For exact values, run `python3 scripts/search_api.py --constants` and filter by name.

## Cross-references to other skills

- **Third-party plugin APIs** — Light Table adds `lt_*` properties to `GSFont`, `GSGlyph`, `GSLayer`. See `glyphs-light-table` skill for the full surface.
- **Objective-C surface** — Every Python class wraps an Obj-C counterpart. See `glyphs-objc-headers` for the underlying selectors and properties.
- **Plugin scaffolding** — For plugin entry-point classes (Reporter, Filter, Palette, Tool, File Format), see `glyphs-sdk-reference`.
- **Remote-process control** — For driving Glyphs from an external Python process, see `glyphs-remote-scripts`.

## Recommended lookup workflow

1. Identify the class domain from the **Class index** above.
2. Run `scripts/search_api.py --search <keyword>` for fuzzy match.
3. Run `scripts/read_class.py <ClassName> --summary` to list members. The summary lists `glyphs4_only_members` and `glyphs3_only_members` separately.
4. Run `scripts/read_class.py <ClassName> --member <name>` for full details (description, type, examples).
5. Run `scripts/read_class.py <ClassName> --relationships` to discover what links to it.
