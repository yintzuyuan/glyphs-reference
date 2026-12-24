# Glyphs 3 Language Codes

## Supported Locales

| Code | Language | Native Name |
|------|----------|-------------|
| `en` | English | English |
| `de` | German | Deutsch |
| `fr` | French | Français |
| `es` | Spanish | Español |
| `it` | Italian | Italiano |
| `pt` | Portuguese | Português |
| `ru` | Russian | Русский |
| `cs` | Czech | Čeština |
| `zh-Hant` | Traditional Chinese | 繁體中文 |
| `zh-Hans` | Simplified Chinese | 简体中文 |
| `ja` | Japanese | 日本語 |
| `ko` | Korean | 한국어 |
| `ar` | Arabic | العربية |
| `tr` | Turkish | Türkçe |

## Search Paths

`{APP}` is `/Applications/Glyphs 3.app` or `/Applications/Glyphs 4.app`. The scripts choose it from `GLYPHS_APP_PATH`, then `GLYPHS_VERSION`, then whichever is installed (Glyphs 4 first).

### Main Application
```
{APP}/Contents/Resources/{LANG}.lproj/
```

### Frameworks
```
{APP}/Contents/Frameworks/GlyphsCore.framework/Versions/A/Resources/{LANG}.lproj/
{APP}/Contents/Frameworks/GlyphsApp.framework/Versions/A/Resources/{LANG}.lproj/    # Glyphs 4 only
```

### Built-in Plugins
```
{APP}/Contents/PlugIns/{PLUGIN}/Contents/Resources/{LANG}.lproj/
```

## Quick Commands

```bash
# List available locales
./scripts/translate-term.sh --list-locales

# Check if locale exists
./scripts/translate-term.sh --list-locales | grep -x "zh-Hant" && echo "exists"
```
