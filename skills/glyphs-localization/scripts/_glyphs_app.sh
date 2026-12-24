#!/bin/bash
# Shared Glyphs app resolution for the localization scripts. Source it; do not run it.
#
# Resolution order:
#   1. GLYPHS_APP_PATH   full path to a Glyphs .app bundle
#   2. GLYPHS_VERSION    3 or 4 -> /Applications/Glyphs <N>.app
#   3. /Applications/Glyphs 4.app, then /Applications/Glyphs 3.app (first one installed)
#
# Sets:
#   GLYPHS_APP                  path to the app bundle
#   GLYPHS_APP_NAME             e.g. "Glyphs 4"
#   GLYPHS_FRAMEWORK_RESOURCES  array of framework Resources dirs that hold .lproj folders
#                               (GlyphsCore in Glyphs 3; GlyphsCore and GlyphsApp in Glyphs 4)
#
# On failure prints an error to stderr and returns 1.

resolve_glyphs_app() {
    GLYPHS_APP=""
    if [[ -n "${GLYPHS_APP_PATH:-}" ]]; then
        GLYPHS_APP="${GLYPHS_APP_PATH%/}"
        if [[ ! -d "$GLYPHS_APP" ]]; then
            echo "Error: GLYPHS_APP_PATH is set but no app found at $GLYPHS_APP" >&2
            return 1
        fi
    elif [[ -n "${GLYPHS_VERSION:-}" ]]; then
        GLYPHS_APP="/Applications/Glyphs ${GLYPHS_VERSION}.app"
        if [[ ! -d "$GLYPHS_APP" ]]; then
            echo "Error: GLYPHS_VERSION=${GLYPHS_VERSION} but $GLYPHS_APP is not installed" >&2
            return 1
        fi
    else
        local candidate
        for candidate in "/Applications/Glyphs 4.app" "/Applications/Glyphs 3.app"; do
            if [[ -d "$candidate" ]]; then
                GLYPHS_APP="$candidate"
                break
            fi
        done
        if [[ -z "$GLYPHS_APP" ]]; then
            echo "Error: Glyphs not found in /Applications (looked for Glyphs 4.app and Glyphs 3.app). Set GLYPHS_APP_PATH." >&2
            return 1
        fi
    fi

    GLYPHS_APP_NAME="$(basename "$GLYPHS_APP" .app)"

    GLYPHS_FRAMEWORK_RESOURCES=()
    local framework dir
    for framework in GlyphsCore GlyphsApp; do
        dir="$GLYPHS_APP/Contents/Frameworks/${framework}.framework/Versions/A/Resources"
        if [[ -d "$dir" ]]; then
            GLYPHS_FRAMEWORK_RESOURCES+=("$dir")
        fi
    done
    return 0
}
