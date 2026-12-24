---
name: glyphs-localization
description: "Translates Glyphs UI terms (Glyphs 3 or Glyphs 4) between 14 languages using Hub-and-Spoke architecture via English. Use when translating Glyphs menu items, finding localized UI strings for plugin development, or looking up how a feature is named in another language."
---

# Glyphs UI Localization Skill

Translate Glyphs UI terms between 14 languages using Hub-and-Spoke architecture. The strings come from the installed app, so results are those of the Glyphs version the scripts read.

## Which Glyphs version

UI wording differs between Glyphs 3 and Glyphs 4. Use the version the user works in. The scripts pick the app in this order:

1. `GLYPHS_APP_PATH` — full path to a Glyphs `.app` bundle
2. `GLYPHS_VERSION` — `3` or `4`, for `/Applications/Glyphs <N>.app`
3. `/Applications/Glyphs 4.app` if installed, otherwise `/Applications/Glyphs 3.app`

```bash
# Force Glyphs 3 strings when both apps are installed
GLYPHS_VERSION=3 ./scripts/translate-term.sh "Cancel" "zh-Hant"
```

When both versions are installed and the user's version is unknown, say which version an answer comes from (the search and extract scripts print it in their header).

> Run all scripts from this skill's base directory. Prepend the base directory path to `scripts/` when executing.

## Quick Start

```bash
# Auto-translate to English (from any language)
./scripts/translate-term.sh "取消"

# Translate to specific locale
./scripts/translate-term.sh "Cancel" "zh-Hant"

# Cross-language (goes through English hub)
./scripts/translate-term.sh "移除重疊" "ja"

# Rebuild cache after Glyphs update
./scripts/translate-term.sh --rebuild

# List available locales
./scripts/translate-term.sh --list-locales
```

## Output Format

```
key: Remove Overlap
source: en
target: zh-Hant
translation: 移除重疊
```

Simple key-value format for easy parsing.

## Supported Languages

See [references/language-codes.md](references/language-codes.md) for complete list.

Common locales: `en`, `zh-Hant`, `zh-Hans`, `ja`, `ko`, `de`, `fr`, `es`

## Architecture

**Hub-and-Spoke**: All translations go through English as the hub language.

```
zh-Hant → en → ja
         ↑
       (hub)
```

**Three-tier search**:
1. Main App: `<Glyphs app>/Contents/Resources/{lang}.lproj/`
2. Frameworks: `.../Frameworks/GlyphsCore.framework/.../Resources/{lang}.lproj/`, and in Glyphs 4 also `GlyphsApp.framework`
3. Plugins: `.../PlugIns/*/.../Resources/{lang}.lproj/`

**NIB integration**: English vocabulary includes terms from Base.lproj NIB files.

## Cache

Cache stored at `/tmp/glyphs-vocab-cache/<app name>/`, one per app (e.g. `Glyphs-3`, `Glyphs-4`). It builds on first use, which takes one to five minutes, and rebuilds by itself when the app's build number changes.

Force a rebuild:
```bash
./scripts/translate-term.sh --rebuild
```

## Other Tools

### search-glyphs-term.sh

Raw grep search for debugging:

```bash
./scripts/search-glyphs-term.sh "Remove Overlap" "zh-Hant"
./scripts/search-glyphs-term.sh --all-langs "Remove Overlap"
./scripts/search-glyphs-term.sh --format json "Filter" "ja"
```

### extract-nib-strings.sh

Extract strings from NIB files:

```bash
./scripts/extract-nib-strings.sh --term "Remove Overlap"
./scripts/extract-nib-strings.sh --lang zh-Hant --format csv
```
