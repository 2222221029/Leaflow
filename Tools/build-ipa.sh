#!/bin/bash
set -euo pipefail

# Build an unsigned device app and package it for sideloading tools to sign.
#
# Output file name is derived from the built app: <AppName>-<Version>(<Build>)-unsigned.ipa,
# for example Leaflow-1.0.1(1)-unsigned.ipa. Override the trailing marker with
# LEAFLOW_IPA_NAME_SUFFIX (set it to an empty string to drop it entirely).
project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
output_dir="${LEAFLOW_IPA_OUTPUT_DIR:-${QI_IPA_OUTPUT_DIR:-$project_root/dist}}"
derived_data="${LEAFLOW_DERIVED_DATA:-${QI_DERIVED_DATA:-$HOME/Library/Developer/Xcode/DerivedData/Leaflow-IPA}}"
name_suffix="${LEAFLOW_IPA_NAME_SUFFIX-unsigned}"
mkdir -p "$output_dir"
output_dir="$(cd "$output_dir" && pwd)"
staging_dir="$(mktemp -d "${TMPDIR:-/tmp}/leaflow-ipa.XXXXXX")"
trap 'rm -rf "$staging_dir"' EXIT

xcodebuild \
    -project "$project_root/Leaflow.xcodeproj" \
    -scheme Leaflow \
    -configuration Release \
    -sdk iphoneos \
    -destination 'generic/platform=iOS' \
    -derivedDataPath "$derived_data" \
    CODE_SIGNING_ALLOWED=NO \
    CODE_SIGNING_REQUIRED=NO \
    CODE_SIGN_IDENTITY= \
    "$@" \
    build

app_path="$derived_data/Build/Products/Release-iphoneos/Leaflow.app"
if [[ ! -d "$app_path" ]]; then
    printf 'Build product missing: %s\n' "$app_path" >&2
    exit 1
fi

# Name the IPA after the app itself so version and build number always match the binary.
plist_key() {
    xcrun plutil -extract "$1" raw -o - "$app_path/Info.plist" 2>/dev/null || true
}
app_name="$(plist_key CFBundleName)"
[[ -n "$app_name" ]] || app_name="$(plist_key CFBundleDisplayName)"
[[ -n "$app_name" ]] || app_name="$(basename "$app_path" .app)"
marketing_version="$(plist_key CFBundleShortVersionString)"
build_number="$(plist_key CFBundleVersion)"
if [[ -z "$marketing_version" || -z "$build_number" ]]; then
    printf 'Info.plist in %s has no CFBundleShortVersionString/CFBundleVersion\n' "$app_path" >&2
    exit 1
fi

# Keep the name filesystem-safe regardless of what the bundle declares.
app_name="${app_name//[\/:]/_}"
ipa_name="$app_name-$marketing_version($build_number)"
[[ -z "$name_suffix" ]] || ipa_name="$ipa_name-$name_suffix"
ipa_name="$ipa_name.ipa"

mkdir -p "$staging_dir/Payload"
ditto "$app_path" "$staging_dir/Payload/$app_name.app"
# Mark Unicode paths as UTF-8 so ZIP readers used by signing tools keep their names.
xcrun python3 - "$staging_dir" "$ipa_name" <<'PY'
from pathlib import Path
import os
import stat
import sys
import zipfile

root = Path(sys.argv[1])
payload = root / "Payload"
with zipfile.ZipFile(root / sys.argv[2], "w", zipfile.ZIP_DEFLATED) as archive:
    for path in [payload, *sorted(payload.rglob("*"))]:
        name = path.relative_to(root).as_posix()
        if path.is_symlink():
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = (stat.S_IFLNK | 0o777) << 16
            archive.writestr(info, os.readlink(path))
        else:
            archive.write(path, name)
PY
mv -f "$staging_dir/$ipa_name" "$output_dir/$ipa_name"
printf '\nUnsigned IPA: %s\n' "$output_dir/$ipa_name"
