#!/bin/sh
# Builds the Linux archive and the programs archive, and checksums everything that goes
# into the release.
#
#   package.sh VERSION BINARIES_DIR OUT_DIR [APPS_DIR]
#
# BINARIES_DIR holds micropython-linux and MICROPYTHON-LICENSE (what
# emulator/build_micropython.sh makes, see release.yml).
# APPS_DIR, if given, holds the macOS .dmg and Windows .zip that packaging/build_app.py made
# on those systems; they are copied to OUT_DIR so SHA256SUMS covers them.
# Run it from the repository root. OUT_DIR gets, for version v1.2.3:
#   fx-cg100-python-v1.2.3-macos-arm64.dmg       the macOS app           (from APPS_DIR)
#   fx-cg100-python-v1.2.3-windows-x64.zip       the Windows app         (from APPS_DIR)
#   fx-cg100-python-v1.2.3-linux-x64.tar.gz      emulator + programs + docs, run with Python
#   fx-cg100-python-v1.2.3-programs.zip          only storage/, to copy to the calculator
#   SHA256SUMS
set -eu

VERSION=$1
BIN=$(cd "$2" && pwd)
mkdir -p "$3"
OUT=$(cd "$3" && pwd)
NAME="fx-cg100-python-$VERSION"
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

# Tracked files only: no caches, no virtualenvs, no old builds.
mkdir "$WORK/$NAME"
git archive HEAD | tar -x -C "$WORK/$NAME"

bundle() {   # PLATFORM BINARY-FILE: stage-PLATFORM/NAME/ = the files + that platform's binary
    stage="$WORK/stage-$1"
    mkdir "$stage"
    cp -R "$WORK/$NAME" "$stage/$NAME"
    mkdir -p "$stage/$NAME/emulator/build"
    cp "$BIN/$2" "$BIN/MICROPYTHON-LICENSE" "$stage/$NAME/emulator/build/"
    chmod +x "$stage/$NAME/emulator/build/$2"
}

bundle linux-x64 micropython-linux

(cd "$WORK/stage-linux-x64" && tar -czf "$OUT/$NAME-linux-x64.tar.gz" "$NAME")
(cd "$WORK/$NAME" && zip -qr "$OUT/$NAME-programs.zip" storage)

if [ -n "${4:-}" ]; then
    cp "$4"/* "$OUT/"
fi

cd "$OUT"
if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$NAME"-* > SHA256SUMS
else
    shasum -a 256 "$NAME"-* > SHA256SUMS
fi
ls -l "$OUT"
