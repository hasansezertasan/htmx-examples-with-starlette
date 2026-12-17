#!/bin/sh
# Copy the front-end files the app loads from node_modules into the package.
# Run `npm ci` first, or use `mise run vendor`, which does both.
set -eu

cd "$(dirname "$0")/.."

SOURCE="node_modules"
TARGET="src/htmx_examples_with_starlette/static/vendor"
# Copy into a staging folder and swap it in at the end, so a failed copy
# never leaves the served folder half-filled.
STAGE="$TARGET.tmp"

rm -rf "$STAGE"

echo "- Copying htmx"
mkdir -p "$STAGE/htmx"
cp "$SOURCE/htmx.org/dist/htmx.js" "$STAGE/htmx/htmx.js"
cp "$SOURCE/htmx.org/LICENSE" "$STAGE/htmx/LICENSE"

echo "- Copying Pico CSS"
mkdir -p "$STAGE/picocss"
cp "$SOURCE/@picocss/pico/css/pico.classless.min.css" "$STAGE/picocss/pico.classless.min.css"
cp "$SOURCE/@picocss/pico/LICENSE.md" "$STAGE/picocss/LICENSE.md"

echo "- Copying SweetAlert2"
mkdir -p "$STAGE/sweetalert2"
cp "$SOURCE/sweetalert2/dist/sweetalert2.all.min.js" "$STAGE/sweetalert2/sweetalert2.all.min.js"
cp "$SOURCE/sweetalert2/LICENSE" "$STAGE/sweetalert2/LICENSE"

# make checks this marker to know every file above was copied.
touch "$STAGE/.complete"
rm -rf "$TARGET"
mv "$STAGE" "$TARGET"
