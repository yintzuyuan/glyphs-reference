# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.2.0] - 2026-12-24

### Added

- `.claude-plugin/marketplace.json` — the repository can be added as a Claude Code plugin marketplace (`/plugin marketplace add yintzuyuan/glyphs-reference`). Merged in June 2026 and not recorded here at the time.
- `skills/glyphs-file-format` — file format version 4 (Glyphs 4): `query_spec.py --version 4`, the `glyphs-4` / `glyphs-autosave-4` / `fontinfo-4` / `fontinfo-autosave-4` schemas in `query_schema.py`, a v3 → v4 comparison in `SKILL.md`, and a rebuilt type index (49 definitions) in `references/format-overview.md`.
- `skills/glyphs-python-api` — Glyphs 3 / Glyphs 4 availability. Every class, member, function, and constant reports `availability` (`glyphs3+4` or `glyphs4-only`). `--glyphs-version 3` on `search_api.py` and `read_class.py` leaves out Glyphs 4-only symbols and refuses them when asked for by name. `search_api.py --glyphs3-diff` lists every difference. Class output lists `glyphs3_only_members` for symbols Glyphs 4 dropped.
- `skills/glyphs-python-api/references/glyphs3-api-baseline.json` — symbol names of the Glyphs 3 API (GlyphsSDK `Glyphs3` branch at `9dde7c5`), with `scripts/build_glyphs3_baseline.py` to regenerate it.
- `skills/glyphs-python-api` — `version_added`, `version_changed`, and `deprecated` fields, taken from upstream's Sphinx directives.
- `skills/glyphs-sdk-reference` — `search_methods.py` reports `availability` per plugin method, accepts `--glyphs-version 3`, and lists `glyphs3_only_methods`; baseline in `references/glyphs3-plugin-baseline.json`.
- `SKILL.md` of `glyphs-python-api` and `glyphs-sdk-reference`, and `agents/glyphs-meta-search.md` — a rule to establish the user's Glyphs version first and never offer Glyphs 4-only symbols to Glyphs 3 users.

- Glyphs 4 app support in the skills that read the installed app. `glyphs-localization`, `glyphs-packages`, `glyphs-vanilla-ui`, and `glyphs-light-table` look for Glyphs 4 first and fall back to Glyphs 3; `GLYPHS_VERSION=3|4` pins one (`GLYPHS_APP_PATH` for the localization scripts). `glyphs-localization` also reads Glyphs 4's `GlyphsApp.framework` strings and keeps one cache per app, rebuilt when the app build changes.
- `skills/glyphs-objc-headers` — Glyphs 4 header layout: plugin protocols and UI classes moved to `GlyphsApp.framework`, with the headers that were renamed or removed.

### Changed

- `GlyphsSDK` submodule — moved from the `Glyphs3` branch at `6fbba71` (2026-04-24) to the `Glyphs4` branch at `733fa23` (2026-11-24). Glyphs 4 is released and `Glyphs4` is now upstream's default branch. Glyphs 3 is covered by the availability marking above instead of a second checkout.
- `skills/glyphs-file-format` — default format version is now 4 (`query_spec.py`, `query_schema.py`). Pass `--version 3` / `--schema glyphs-3` for Glyphs 3 files.
- `skills/glyphs-python-api` — documentation is now built from the docstrings in `ObjectWrapper/GlyphsApp/__init__.py` instead of the committed Sphinx `index.rst`, which upstream last refreshed in February 2024. The API now shows 39 classes, 18 functions, and 139 constants. `index.rst` remains the fallback.
- `skills/glyphs-python-api` — members of `GSUserNotification`, which upstream documents under `GSApplication`, are listed under their own class.
- `skills/glyphs-python-api/references/class-index.md`, `skills/glyphs-sdk-reference/references/template-catalog.md`, and both `SKILL.md` files — counts and tables brought in line with the Glyphs 4 SDK (10 samples; `ReporterPlugin` 27 methods, `GeneralPlugin` 6).
- `skills/glyphs-file-format/SKILL.md` — validator instructions now describe `validate-schema.py SCHEMA PLIST` (requires `openstep_plist` and `jsonschema`); the previous `validate.py` never existed and the old `validator/` directory was removed upstream.
- `skills/glyphs-localization/tests` — tests marked `slow` (the cache rebuild, about 4.5 minutes) are skipped unless selected with `-m slow`.

### Fixed

- `skills/glyphs-light-table/SKILL.md` — enum members matched nothing in the plugin: `DocumentState` is `UNKNOWN` / `NO_FILE` / `NO_REPOSITORY` / `ERROR` / `OPERATIONAL` and `ObjectStatus` is `UNKNOWN` / `UNMODIFIED` / `ADDED` / `MODIFIED`. The commit-listing example used a `VersionRecord` type and `commit_summary` / `date` attributes that do not exist, and a one-argument load callback; it now uses `Record.commit` and `callback(version, error)`. Notes that release 0.18.2 spells the member `MODIFED`.
- `skills/glyphs-remote-scripts/SKILL.md` — examples called `application()` without its required `appName`, imported a `font` name that does not exist, used `instance.generate()` without options, and read a return value from `RunScript()`, which returns nothing. Rewritten after `testExternal.py`. Adds what is and is not known about the Glyphs 4 port.
- `agents/glyphs-meta-search.md` — pointed to Obj-C headers at `GlyphsSDK/GlyphsHeaders/`, which does not exist (headers ship inside the app), and gave `docu.glyphsapp.com` as the handbook (it is the Python API site; the handbook is `handbook.glyphsapp.com`).
- `SKILL.md` of `glyphs-sdk-reference` and `glyphs-web-search`, and script usage text — commands use `python3`; plain `python` is not on the PATH of a stock macOS.
- `.claude-plugin/marketplace.json` — `$schema` pointed to a URL that returns 404; now the SchemaStore URL that `anthropics/claude-code` uses.
- `README.md`, `README.zh-TW.md`, `docs/index.html` — requirements list Python and both Glyphs versions; the Claude Code link points to `code.claude.com`; migration step covers removing the MCP server from Claude Code as well as Claude Desktop.
- `skills/glyphs-file-format/scripts/_format_utils.py` — `list_definitions()` returned zero definitions against the current upstream specs, which now place the anchor after the `<code>` element. Both layouts are accepted.
- `skills/glyphs-file-format` and `skills/glyphs-python-api` — SDK path fallback now checks the standalone-repo layout (`<repo>/GlyphsSDK/`) before the marketplace-embedded layout, matching `glyphs-sdk-reference`. The same fix in both `tests/conftest.py` files un-skips 27 and 72 tests that never ran in a standalone clone.
- `skills/glyphs-python-api/scripts/_parse_rst.py` — constant values were empty for the Glyphs 4 wrapper, which writes `NAME: type = value`.
- `skills/glyphs-sdk-reference/scripts/list_templates.py` — the `images/` asset folder under `Python Samples/` was listed as a sample.

## [1.1.0] - 2026-05-12

### Added

- `plugin.json` — `homepage` field pointing to `https://erikyin.net/glyphs-reference/`.
- `skills/glyphs-python-api/references/class-index.md` — index of 35 classes (grouped by domain), 16 standalone functions (5 categories), and 133 constants (12 categories).
- `skills/glyphs-sdk-reference/references/template-catalog.md` — catalog of 7 plugin base classes with method counts, 9 Python Templates, and 6+ Samples; includes method-type classification rules.
- `skills/glyphs-web-search/references/content-index.md` — domain map for the 4 official web sources, handbook chapter-area overview, custom-parameter groupings (~10 domains), and a query-intent → script routing table.

### Changed

- `agents/glyphs-meta-search.md` — restructured as a **meta-dispatcher**:
  - `model: sonnet` → `model: inherit`.
  - `description` expanded to 3 `<example>` blocks with `<commentary>` (including a counter-example showing when *not* to use the agent).
  - System prompt now leads with a routing matrix (query type → skills to consult) instead of duplicating skill-level search logic.
  - `$GLYPHS_SDK_PATH` resolution now documents a `${CLAUDE_PLUGIN_ROOT}/GlyphsSDK/` fallback.
- `skills/glyphs-file-format/SKILL.md` — expanded with worked workflow, v2/v3 migration table, edge cases, and cross-skill matrix (328 → 985 words).
- `skills/glyphs-light-table/SKILL.md` — added concept tables (`DocumentState` vs `ObjectStatus`, restoration vs version load), two worked workflows, edge cases, and cross-skill matrix (317 → 895 words).
- `skills/glyphs-objc-headers/SKILL.md` — added "this skill vs. Python skill" decision table, two worked workflows, selector ↔ Python mapping, edge cases, and cross-skill matrix (381 → 935 words).
- `skills/glyphs-remote-scripts/SKILL.md` — added "remote vs in-Glyphs" decision table, two worked workflows, Obj-C selector translation table, edge cases, and cross-skill matrix (436 → 925 words).
- `plugin.json` — removed redundant `"agents": "./agents"` (auto-discovery covers this).

### Fixed

- `skills/glyphs-sdk-reference/scripts/_sdk_utils.py` — relative-path SDK resolution now checks both the standalone-repo layout (`<repo>/GlyphsSDK/`) and the marketplace-embedded layout. Previously only the embedded layout resolved, causing failures in standalone clones when `GLYPHS_SDK_PATH` was unset.
- `skills/glyphs-sdk-reference/tests/test_list_templates.py` — sample-count assertions are now forward-compatible (`>= 6`) so upstream additions to the GlyphsSDK `Python Samples/` directory no longer break the suite.

## [1.0.1] - 2026-05-11

### Changed

- Translated remaining Chinese content to English for the public release:
  - `agents/glyphs-meta-search.md` — full agent system prompt translated.
  - `.claude-plugin/plugin.json` — `description` field translated.
  - `skills/glyphs-objc-headers/references/header-categories.md` — category guide translated.
  - `skills/glyphs-vanilla-ui/references/component-categories.md` — component guide translated.
  - `skills/glyphs-packages/references/repository-guide.md` — repository structure guide translated.
  - `skills/glyphs-localization/scripts/translate-term.sh` — usage comment translated.
- Preserved intentional Chinese: `README.zh-TW.md`, bilingual `docs/` landing page, Unicode test fixtures, native language names in `language-codes.md`, and the localization skill's own translation examples.

## [1.0.0] - 2026-05-09

### Added

- Initial public release of `glyphs-reference` plugin.
- 10 Skills covering Glyphs.app documentation:
  - `glyphs-python-api` — Python scripting API reference
  - `glyphs-objc-headers` — Objective-C plugin headers
  - `glyphs-sdk-reference` — Plugin SDK reference, templates, samples
  - `glyphs-vanilla-ui` — Vanilla UI library
  - `glyphs-file-format` — `.glyphs` / `.glyphspackage` format
  - `glyphs-light-table` — Light Table extension API
  - `glyphs-localization` — Glyphs localization data
  - `glyphs-packages` — Package management
  - `glyphs-remote-scripts` — Remote script API
  - `glyphs-web-search` — Glyphs handbook web search
- Meta-search agent at `agents/glyphs-meta-search.md`
- `GlyphsSDK` submodule for `glyphs-sdk-reference` skill

### Migration

- Public successor to legacy [`glyphs-info-mcp`](https://github.com/yintzuyuan/glyphs-info-mcp) MCP server.
- ~98% lower token usage via Skills progressive disclosure.
- Original MCP enters maintenance mode; new users should install this plugin instead.

### Infrastructure

- `tests/conftest.py` for `glyphs-sdk-reference` uses deployment-aware path resolution
  (supports both standalone repo layout and marketplace-embedded layout, with `GLYPHS_SDK_PATH` env var override).
