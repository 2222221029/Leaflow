#!/bin/bash
set -euo pipefail

project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
developer_dir="$(xcode-select -p)"
icon_tool="$developer_dir/../Applications/Icon Composer.app/Contents/Executables/ictool"
output_dir="${1:-$project_root/build/icon-preview}"

if [[ ! -x "$icon_tool" ]]; then
    printf 'Icon Composer not found in the selected Xcode: %s\n' "$developer_dir" >&2
    exit 1
fi

mkdir -p "$output_dir"
for appearance in Default Dark TintedLight TintedDark ClearLight ClearDark; do
    "$icon_tool" "$project_root/Leaflow/AppIcon.icon" \
        --export-image \
        --output-file "$output_dir/$appearance.png" \
        --platform iOS --rendition "$appearance" \
        --width 1024 --height 1024 --scale 1
done
printf 'Icon Composer previews: %s\n' "$output_dir"
