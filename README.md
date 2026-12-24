**English** | [繁體中文](README.zh-TW.md)

# glyphs-reference

[![Site](https://img.shields.io/badge/site-live-87f32e?labelColor=2b372a)](https://erikyin.net/glyphs-reference/) [![License: MIT](https://img.shields.io/badge/license-MIT-2b372a)](LICENSE)

A Claude Code plugin providing 10 Skills covering Glyphs.app documentation: Python/Obj-C API, file format, SDK reference, Vanilla UI, packages, localization, and web search.

> Replaces the legacy [`glyphs-info-mcp`](https://github.com/yintzuyuan/glyphs-info-mcp) MCP server with ~98% lower token usage via Claude's Skills progressive disclosure.

## What's inside

| Skill | Covers |
|-------|--------|
| `glyphs-python-api` | Python scripting API reference |
| `glyphs-objc-headers` | Objective-C plugin headers |
| `glyphs-sdk-reference` | Plugin SDK reference, templates, and samples |
| `glyphs-vanilla-ui` | Vanilla UI library (used in Glyphs plugin UI) |
| `glyphs-file-format` | `.glyphs` / `.glyphspackage` format spec |
| `glyphs-light-table` | Light Table extension API |
| `glyphs-localization` | Glyphs localization data and language codes |
| `glyphs-packages` | Package management workflows |
| `glyphs-remote-scripts` | Remote script API reference |
| `glyphs-web-search` | Glyphs handbook web search |

Plus a meta-search agent (`agents/glyphs-meta-search.md`) for cross-skill queries.

## Requirements

- [Claude Code](https://code.claude.com/docs) installed
- macOS (for Glyphs.app development workflows)
- Python 3.10 or later as `python3`
- Glyphs 3 or Glyphs 4. The bundled references follow Glyphs 4 and mark what is Glyphs 4-only, so Glyphs 3 users get answers that fit their version. Skills that read the installed app (`glyphs-objc-headers`, `glyphs-localization`, `glyphs-packages`, `glyphs-vanilla-ui`, `glyphs-light-table`) use Glyphs 4 when present, otherwise Glyphs 3; set `GLYPHS_VERSION=3` to pin Glyphs 3 when both are installed
- [`GlyphsSDK`](https://github.com/schriftgestalt/GlyphsSDK) (`Glyphs4` branch) — included as a submodule; `glyphs-python-api`, `glyphs-sdk-reference`, `glyphs-file-format`, and `glyphs-remote-scripts` read from it

## Installation

### Via marketplace (recommended)

This repo is also a Claude Code plugin marketplace. In Claude Code (or Claude Desktop), run:

```
/plugin marketplace add yintzuyuan/glyphs-reference
/plugin install glyphs-reference@glyphs-reference
```

Note: four skills rely on the bundled `GlyphsSDK` submodule, which the marketplace install fetches with the repo.

### Direct from this repo (for local development)

Clone with submodules to get GlyphsSDK:

```bash
git clone --recurse-submodules https://github.com/yintzuyuan/glyphs-reference.git
```

Or if already cloned without submodules:

```bash
git submodule update --init --recursive
```

Then point Claude Code at the cloned directory as a local plugin source.

## Migration from glyphs-info-mcp

If you previously used [`glyphs-info-mcp`](https://github.com/yintzuyuan/glyphs-info-mcp) (the MCP server):

- The MCP is in **maintenance mode**; this plugin is the recommended path forward
- Same data, ~98% lower token usage via Skills progressive disclosure
- Migration steps:
  1. Remove the `glyphs-info-mcp` server: in Claude Code run `claude mcp remove glyphs-info-mcp`; in Claude Desktop delete its entry from `claude_desktop_config.json`. Left in place, both load side by side and the token saving is lost
  2. Install this plugin (see Installation above)
  3. The skills are auto-discovered; no manual configuration needed

## Why Skills over MCP?

The original `glyphs-info-mcp` was a stdio MCP server. Every Claude Code session would eager-load all 150K+ tokens of API documentation, regardless of whether the user actually queried Glyphs APIs.

Skills with progressive disclosure load only what's needed: ~2K tokens of skill descriptions upfront, full content fetched on demand. For typical sessions, this saves about 98% of token budget.

This mirrors Anthropic's published rationale for progressive disclosure: "loading all tool definitions upfront and passing intermediate results through the context window slows down agents and increases costs" ([Anthropic engineering blog: Code execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp)). Their reference example reports a reduction from 150,000 to 2,000 tokens — about 98.7%.

## Contributing

PRs and issues welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT — see [LICENSE](LICENSE).

## Acknowledgements

- Glyphs SDK by [Schriftgestaltung GbR](https://glyphsapp.com/)
- Inspired by Anthropic's [progressive disclosure design](https://www.anthropic.com/engineering/code-execution-with-mcp)
- Built with [Claude Code](https://docs.claude.com/en/docs/claude-code)
