#!/bin/bash
# verify-appicons.sh — check an .xcarchive / .app / .ipa for App Store icon compliance.
# Catches ASC errors 90022 (120x120), 90023 (152x152), 91111 (1024x1024).
# Usage: ./verify-appicons.sh <path-to.xcarchive|path-to.app|path-to.ipa>

set -uo pipefail
TARGET="${1:-}"
[ -z "$TARGET" ] && { echo "usage: $0 <path.xcarchive|path.app|path.ipa>"; exit 2; }
[ -e "$TARGET" ] || { echo "ERROR: not found: $TARGET"; exit 2; }

WORK=""
cleanup() { [ -n "$WORK" ] && rm -rf "$WORK"; }
trap cleanup EXIT

case "$TARGET" in
  *.xcarchive) APP=$(/usr/bin/find "$TARGET/Products/Applications" -maxdepth 1 -name '*.app' 2>/dev/null | head -1) ;;
  *.ipa)       WORK=$(mktemp -d); unzip -q "$TARGET" -d "$WORK" || { echo "ERROR: bad ipa"; exit 2; }
               APP=$(/usr/bin/find "$WORK/Payload" -maxdepth 1 -name '*.app' 2>/dev/null | head -1) ;;
  *.app)       APP="$TARGET" ;;
  *)           echo "ERROR: unrecognised target"; exit 2 ;;
esac
[ -n "$APP" ] && [ -d "$APP" ] || { echo "ERROR: no .app found inside $TARGET"; exit 2; }

echo "App bundle : $(basename "$APP")"
echo "Path       : $APP"

PL="$APP/Info.plist"
printf 'Version    : %s (%s)\n' \
  "$(/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' "$PL" 2>/dev/null)" \
  "$(/usr/libexec/PlistBuddy -c 'Print :CFBundleVersion' "$PL" 2>/dev/null)"
printf 'Min iOS    : %s\n' "$(/usr/libexec/PlistBuddy -c 'Print :MinimumOSVersion' "$PL" 2>/dev/null)"
echo

fail=0

# --- 1. loose fallback icons (exact pixel size + no alpha) -------------------
check_png() { # <file> <expected px> <label>
  local f="$1" want="$2" label="$3"
  if [ ! -f "$f" ]; then
    printf 'MISSING  %-34s %s\n' "$(basename "$f")" "$label"; fail=1; return
  fi
  local w h a
  w=$(sips -g pixelWidth  "$f" 2>/dev/null | awk -F': ' '/pixelWidth/{print $2}')
  h=$(sips -g pixelHeight "$f" 2>/dev/null | awk -F': ' '/pixelHeight/{print $2}')
  a=$(sips -g hasAlpha    "$f" 2>/dev/null | awk -F': ' '/hasAlpha/{print $2}')
  if [ "$w" = "$want" ] && [ "$h" = "$want" ] && [ "$a" = "no" ]; then
    printf 'OK       %-34s %sx%s, no alpha  (%s)\n' "$(basename "$f")" "$w" "$h" "$label"
  else
    printf 'INVALID  %-34s got %sx%s alpha=%s, want %sx%s alpha=no  (%s)\n' \
      "$(basename "$f")" "$w" "$h" "$a" "$want" "$want" "$label"; fail=1
  fi
}
echo "--- loose icons (exact size + opaque) ---"
check_png "$APP/AppIcon60x60@2x.png"       120 "error 90022 iPhone"
check_png "$APP/AppIcon76x76@2x~ipad.png"  152 "error 90023 iPad"

# --- 2. asset catalog: 1024 marketing icon ----------------------------------
echo
echo "--- asset catalog ---"
if [ -f "$APP/Assets.car" ]; then
  info=$(xcrun --sdk iphoneos assetutil --info "$APP/Assets.car" 2>/dev/null)
  if printf '%s' "$info" | grep -q '"PixelWidth" : 1024'; then
    echo "OK       Assets.car contains a 1024x1024 marketing icon   (error 91111)"
  else
    echo "INVALID  Assets.car has no 1024x1024 icon                  (error 91111)"; fail=1
  fi
  n=$(printf '%s' "$info" | grep -c '"Name" : "AppIcon"')
  echo "INFO     AppIcon renditions in Assets.car: $n"
else
  echo "MISSING  Assets.car                                        (error 91111)"; fail=1
fi

# --- 3. Info.plist icon keys -------------------------------------------------
echo
echo "--- Info.plist ---"
for k in "CFBundleIcons" "CFBundleIcons~ipad" "CFBundleIcons:CFBundlePrimaryIcon:CFBundleIconName"; do
  if /usr/libexec/PlistBuddy -c "Print :$k" "$PL" >/dev/null 2>&1; then
    echo "OK       $k"
  else
    echo "MISSING  $k"; fail=1
  fi
done

echo
if [ "$fail" -eq 0 ]; then
  echo "RESULT: PASS — bundle satisfies 90022 / 90023 / 91111 requirements."
else
  echo "RESULT: FAIL — see MISSING/INVALID lines above."
fi
exit $fail
