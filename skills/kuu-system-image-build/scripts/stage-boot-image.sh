#!/bin/bash
# Stage the matched 5.4 boot image into the AOSP vendor/surface tree so it is
# embedded in the system image and auto-installed to boot_a on first boot.
#
# Usage: stage-boot-image.sh [AOSP_ROOT] [KUU_ROOT]

set -euo pipefail

AOSP="${1:-$PWD}"
KUU_ROOT="${2:-$(cd "$(dirname "$0")/../../.." && pwd)}"
EXPECTED_SHA=044b426527b670aa8ed2c766beefa21015cc2b2c6f6b1e32d3ced603d8de8c3a

SRC="$KUU_ROOT/prebuilts/boot/5.4/boot.img"
DST_DIR="$AOSP/vendor/surface/prebuilts/boot/5.4"
DST="$DST_DIR/boot.img"

[ -f "$SRC" ] || { echo "error: missing tracked boot image $SRC" >&2; exit 1; }
[ -d "$AOSP/vendor/surface" ] || { echo "error: $AOSP/vendor/surface missing (apply patches / sync first)" >&2; exit 1; }

sha="$(sha256sum "$SRC" | awk '{print $1}')"
if [ "$sha" != "$EXPECTED_SHA" ]; then
    echo "error: boot image hash mismatch: $sha != $EXPECTED_SHA" >&2
    exit 1
fi

mkdir -p "$DST_DIR"
cp -f "$SRC" "$DST"
( cd "$DST_DIR" && sha256sum -b boot.img > boot.img.sha256 )
echo "staged $DST"
sha256sum "$DST"
