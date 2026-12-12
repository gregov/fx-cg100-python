#!/bin/sh
# Builds the release archives from the committed files plus the MicroPython binaries.
#
#   package.sh VERSION BINARIES_DIR OUT_DIR
#
# BINARIES_DIR holds micropython-windows.exe, micropython-linux, micropython-macos and
# MICROPYTHON-LICENSE (what emulator/build_micropython.sh makes, see release.yml).
# Run it from the repository root. OUT_DIR gets, for version v1.2.3:
#   fx-cg100-python-v1.2.3-windows-x64.zip       emulator + programs + docs, Windows
#   fx-cg100-python-v1.2.3-macos-arm64.tar.gz    the same, macOS (Apple silicon)
#   fx-cg100-python-v1.2.3-linux-x64.tar.gz      the same, Linux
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

bundle windows-x64 micropython-windows.exe
bundle macos-arm64 micropython-macos
bundle linux-x64 micropython-linux

(cd "$WORK/stage-windows-x64" && zip -qr "$OUT/$NAME-windows-x64.zip" "$NAME")
(cd "$WORK/stage-macos-arm64" && tar -czf "$OUT/$NAME-macos-arm64.tar.gz" "$NAME")
(cd "$WORK/stage-linux-x64" && tar -czf "$OUT/$NAME-linux-x64.tar.gz" "$NAME")
(cd "$WORK/$NAME" && zip -qr "$OUT/$NAME-programs.zip" storage)

cd "$OUT"
if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$NAME"-* > SHA256SUMS
else
    shasum -a 256 "$NAME"-* > SHA256SUMS
fi
ls -l "$OUT"
