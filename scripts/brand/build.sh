#!/usr/bin/env bash
# Rebuilds the logo, app icons, splash, favicon, Play banner and all store screenshots from the game as it is now.
#   bash scripts/brand/build.sh [--icons]     (--icons skips the screenshots, which take a few minutes)
# Needs python with pillow and numpy, Chrome, and playwright-core (NODE_PATH can point at a copy outside the project).
# If the hero's model changed, first run: blender -b --python scripts/blender/hero.py -- --brand
set -euo pipefail
cd "$(dirname "$0")/../.."
T=$(mktemp -d)
npx expo export --platform web --output-dir "$T/dist"
node scripts/brand/screenshots.js "$T/dist" "$T" scene
cp "$T/scene/feature-scene.png" "$T/"
python scripts/brand/prepare.py "$T"
node scripts/brand/render.js "$T"
python scripts/brand/place.py "$T"
[ "${1:-}" = --icons ] || node scripts/brand/screenshots.js "$T/dist" store/screenshots ios-6.7,ios-6.7-fr,ios-6.7-ar,android-phone
rm -rf "$T"
echo done
