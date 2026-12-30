#!/bin/bash
# Build the Kuu AOSP 17 system image.
#
# Usage: build-image.sh [AOSP_ROOT] [fast|clean|installclean]
#   AOSP_ROOT     default: $PWD
#   fast / siso   incremental rebuild via siso ninja on the cached combined graph
#                 (5-8 min for Launcher3; requires an existing out/combined-*.ninja)
#   clean         run 'm installclean' and wipe product staging/image before building
#
# Environment overrides:
#   LUNCH   default: treble_arm64_bgN-cp4a-user (use treble_arm64_bvN-cp4a-user for vanilla)
#   JOBS    default: 4

set -euo pipefail

AOSP="${1:-$PWD}"
MODE="${2:-}"
LUNCH="${LUNCH:-treble_arm64_bgN-cp4a-user}"
JOBS="${JOBS:-4}"

[ -f "$AOSP/build/envsetup.sh" ] || { echo "error: $AOSP is not an AOSP root" >&2; exit 1; }

KUU_ROOT=$(realpath "$(dirname "$0")/../../..")
if [[ -v KUU_SIGNING_DIR || -e "$AOSP/out/.kuu-private" ]]; then
    KEYS=${KUU_SIGNING_DIR:?Set KUU_SIGNING_DIR for private signing}
    if [[ "$KEYS" != "$AOSP/vendor/kuu-signing" ]]; then
        exec bash "$KUU_ROOT/tools/signing/build-private.sh" "$AOSP" "$MODE"
    fi
    [[ -s "$KEYS/keys.mk" && -s "$KEYS/avb-system.pem" ]]
    if [[ "$MODE" == fast || "$MODE" == siso ]]; then
        grep -qF '"DefaultAppCertificate": "vendor/kuu-signing/releasekey"' \
            "$AOSP/out/soong/soong.treble_arm64_bgN.variables"
    fi
else
    echo "Development build with public Android test keys" >&2
fi

if ! command -v rsync >/dev/null 2>&1; then
    echo "warning: rsync not found; AOSP install/dexpreopt rules may fail with exit=127." >&2
    echo "         Install rsync or run this build inside kuu-a17-builder." >&2
fi

JDK="$AOSP/prebuilts/jdk/jdk25/linux-x86"
[ -x "$JDK/bin/javac" ] || { echo "error: JDK 25 missing at $JDK" >&2; exit 1; }

export ALLOW_MISSING_DEPENDENCIES=true
export JAVA_HOME="$JDK"
export ANDROID_JAVA_HOME="$JDK"
export PATH="$JDK/bin:$PATH"
export OUT_DIR=out
export ANDROID_BUILD_TOP="$AOSP"
export TARGET_PRODUCT="${LUNCH%%-*}"
export TARGET_BUILD_VARIANT="${LUNCH##*-}"

cd "$AOSP"

if [ "$MODE" = "fast" ] || [ "$MODE" = "siso" ]; then
    NINJA="out/combined-${TARGET_PRODUCT}.ninja"
    [ -f "$NINJA" ] || { echo "error: missing $NINJA; run a full build first" >&2; exit 1; }
    prebuilts/siso/linux-x86/siso ninja \
        -f "$NINJA" \
        --config_repo_dir=out/siso_config \
        --local_jobs "$JOBS" \
        systemimage
else
    source build/envsetup.sh
    lunch "$LUNCH"

    if [ "$MODE" = "clean" ] || [ "$MODE" = "installclean" ]; then
        m -j"$JOBS" installclean
        rm -rf "$AOSP/out/target/product/tdgsi_arm64_ab/system" \
               "$AOSP/out/target/product/tdgsi_arm64_ab/system.img" \
               "$AOSP/out/target/product/tdgsi_arm64_ab/obj/PACKAGING/system_intermediates" \
               "$AOSP/out/target/product/tdgsi_arm64_ab/installed-files."*
    fi

    m -j"$JOBS" systemimage
fi

IMG="$AOSP/out/target/product/tdgsi_arm64_ab/system.img"
stat -c '%y %s %n' "$IMG"
