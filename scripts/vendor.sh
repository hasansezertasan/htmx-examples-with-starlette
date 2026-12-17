#!/bin/sh
# Copy the front-end files the app loads from node_modules into the package.
# Run `npm ci` first, or use `make vendor`, which does both.
set -eu

cd "$(dirname "$0")/.."

SOURCE="node_modules"
TARGET="src/app/static/vendor"

rm -rf "$TARGET"

echo "- Copying htmx"
mkdir -p "$TARGET/htmx"
cp "$SOURCE/htmx.org/dist/htmx.js" "$TARGET/htmx/htmx.js"
cp "$SOURCE/htmx.org/LICENSE" "$TARGET/htmx/LICENSE"

echo "- Copying Pico CSS"
mkdir -p "$TARGET/picocss"
cp "$SOURCE/@picocss/pico/css/pico.classless.min.css" "$TARGET/picocss/pico.classless.min.css"
cp "$SOURCE/@picocss/pico/LICENSE.md" "$TARGET/picocss/LICENSE.md"

echo "- Copying SweetAlert2"
mkdir -p "$TARGET/sweetalert2"
cp "$SOURCE/sweetalert2/dist/sweetalert2.all.min.js" "$TARGET/sweetalert2/sweetalert2.all.min.js"
cp "$SOURCE/sweetalert2/LICENSE" "$TARGET/sweetalert2/LICENSE"
