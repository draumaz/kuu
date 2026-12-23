#!/bin/bash
# Install the standalone GMS APK when the GApps APEX payload is EROFS and the
# device kernel cannot mount it (Surface Duo is 4.14).
#
# Usage: unpack-gms.sh [AOSP_ROOT] [KUU_ROOT]
#   AOSP_ROOT  default: $PWD
#   KUU_ROOT default: the kuu clone containing this skill
#
# Idempotent: exits 0 if DuoGmsCoreVic is already configured with the expected APK.

set -euo pipefail

AOSP="${1:-$PWD}"
KUU_ROOT="${2:-$(cd "$(dirname "$0")/../../.." && pwd)}"

PRODUCT="$AOSP/vendor/gapps/common/proprietary/product"
APEX="$PRODUCT/apex/com.google.android.gmssystem.prodvic.apex"
MK="$AOSP/vendor/gapps/common/common-vendor.mk"
BP="$PRODUCT/priv-app/Android.bp"
DEST_DIR="$PRODUCT/priv-app/DuoGmsCoreVic"
DEST_APK="$DEST_DIR/PrebuiltGmsCoreVic.apk"
EXPECTED_SHA=36fc946e66d60b6322590146ed04ae8bd992b221aa3687b84bfba1241d271cba

fail() { echo "error: $*" >&2; exit 1; }

[ -f "$AOSP/build/envsetup.sh" ] || fail "$AOSP does not look like an AOSP root"
[ -f "$MK" ] || fail "missing $MK"
[ -f "$BP" ] || fail "missing $BP"

if [ -f "$DEST_APK" ] && grep -q 'DuoGmsCoreVic' "$MK" 2>/dev/null; then
    echo "GMS prebuilt already configured: $DEST_APK"
    sha256sum "$DEST_APK"
    exit 0
fi

[ -f "$APEX" ] || fail "missing $APEX (is this a GApps variant? did repo sync fetch LFS?)"
if [ "$(stat -c %s "$APEX")" -lt 1048576 ]; then
    fail "$APEX looks like a Git LFS pointer; run 'git lfs install && git lfs pull' in $AOSP/vendor/gapps"
fi

command -v unzip >/dev/null 2>&1 || fail "unzip is required"
command -v fsck.erofs >/dev/null 2>&1 || {
    cat >&2 <<'EOF'
error: fsck.erofs is required (erofs-utils >= 1.6, which supports --extract=DIR).

Ubuntu 22.04 ships 1.4, which cannot extract. Build 1.7.1:

  sudo apt-get install -y build-essential autoconf automake libtool pkg-config \
      liblz4-dev liblzma-dev uuid-dev zlib1g-dev
  curl -sL https://github.com/erofs/erofs-utils/archive/refs/tags/v1.7.1.tar.gz \
      | tar -xz -C /tmp
  (cd /tmp/erofs-utils-1.7.1 && ./autogen.sh && \
      ./configure --without-selinux && make -j"$(nproc)" && sudo make install)

Without sudo, add --prefix="$HOME/.local" to configure, then:
  export PATH="$HOME/.local/bin:$PATH"
EOF
    exit 1
}

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

unzip -qo "$APEX" apex_payload.img -d "$tmp"
mkdir -p "$tmp/extracted"
if ! fsck.erofs --extract="$tmp/extracted" "$tmp/apex_payload.img" 2>"$tmp/erofs.err"; then
    cat "$tmp/erofs.err" >&2
    fail "fsck.erofs failed; need erofs-utils >= 1.6 with --extract=DIR"
fi

apk="$(find "$tmp/extracted/priv-app" -maxdepth 2 -name PrebuiltGmsCoreVic.apk -print -quit)"
[ -n "$apk" ] || fail "PrebuiltGmsCoreVic.apk not found in $APEX"
[ -f "$tmp/extracted/etc/permissions/privapp_allowlist_com.google.android.gmssystem.xml" ] \
    || fail "GMS permission XML not found in $APEX"
[ -f "$tmp/extracted/etc/sysconfig/preinstalled_packages_com.google.android.gmssystem.xml" ] \
    || fail "GMS preinstalled-packages XML not found in $APEX"

# Sanity check the package name if aapt2 is already built.
AAPT2="$AOSP/out/host/linux-x86/bin/aapt2"
if [ -x "$AAPT2" ]; then
    "$AAPT2" dump badging "$apk" 2>/dev/null | grep -q "package: name='com.google.android.gms'" \
        || fail "$apk is not com.google.android.gms"
fi

mkdir -p "$DEST_DIR"
cp -f "$apk" "$DEST_APK"
echo "installed GMS APK: $DEST_APK"
sha256sum "$DEST_APK"
actual_sha="$(sha256sum "$DEST_APK" | awk '{print $1}')"
if [ "$actual_sha" != "$EXPECTED_SHA" ]; then
    echo "warning: APK hash differs from the known Bluejay APEX ($EXPECTED_SHA)." >&2
    echo "         Confirm the APEX was updated intentionally; package/flags still matter." >&2
fi

# Add the privileged prebuilt module if it is not already declared.
if ! grep -q 'name: "DuoGmsCoreVic"' "$BP"; then
    {
        printf '\n%s\n' '// Standalone GMS for the 4.14 Duo kernel (EROFS APEX unusable).'
        cat <<'EOF'
android_app_import {
    name: "DuoGmsCoreVic",
    owner: "google",
    apk: "DuoGmsCoreVic/PrebuiltGmsCoreVic.apk",
    presigned: true,
    preprocessed: true,
    dex_preopt: {
        enabled: false,
    },
    privileged: true,
    product_specific: true,
}
EOF
    } >> "$BP"
fi

# Select the module instead of the APEX; keep the APEX update allowlist.
if ! grep -q 'DuoGmsCoreVic' "$MK"; then
    if grep -q 'com\.google\.android\.gmssystem\.prodvic' "$MK"; then
        sed -i 's/com\.google\.android\.gmssystem\.prodvic/DuoGmsCoreVic/' "$MK"
    else
        printf '\nPRODUCT_PACKAGES += DuoGmsCoreVic\n' >> "$MK"
    fi
fi

# The APEX file stays in the source tree for future EROFS-capable kernels but is
# no longer selected by PRODUCT_PACKAGES.
echo
echo "GMS configured. Next:"
echo "  cd $AOSP && m -j4 systemimage"
