#!/bin/bash
# Verify the Kuu AOSP 17 system image before flashing.
#
# Usage: verify-image.sh [AOSP_ROOT] [IMAGE_PATH]
#   AOSP_ROOT   default: $PWD
#   IMAGE_PATH  default: $AOSP_ROOT/out/target/product/tdgsi_arm64_ab/system.img
# Prints IMAGE_OK on success; exits non-zero on a hard failure.

set -euo pipefail

AOSP="${1:-$PWD}"
IMG="${2:-$AOSP/out/target/product/tdgsi_arm64_ab/system.img}"
PART=4509954048
EXPECTED_GMS=36fc946e66d60b6322590146ed04ae8bd992b221aa3687b84bfba1241d271cba
AAPT2="$AOSP/out/host/linux-x86/bin/aapt2"
APKSIGNER="$AOSP/out/host/linux-x86/bin/apksigner"

fail() { echo "FAIL: $*" >&2; exit 1; }
warn() { echo "WARN: $*" >&2; }

command -v debugfs >/dev/null 2>&1 || fail "debugfs (e2fsprogs) is required"
case "$AOSP" in
    *.img) fail "arg 1 must be AOSP_ROOT, not an .img path (use: verify-image.sh AOSP_ROOT [IMAGE_PATH])" ;;
esac
[ -f "$IMG" ] || fail "missing $IMG"
[ -x "$AAPT2" ] || fail "missing $AAPT2; run 'm -j4 aapt2 apksigner' or a full build"
[ -x "$APKSIGNER" ] || fail "missing $APKSIGNER; run 'm -j4 aapt2 apksigner' or a full build"

SIZE="$(stat -Lc %s "$IMG")"
echo "image: $IMG ($SIZE bytes)"
if [ "$SIZE" -gt "$PART" ]; then
    warn "image exceeds previous system_a size ($PART) by $((SIZE - PART)) bytes; fastbootd will resize system_a in super"
else
    echo "slack: $((PART - SIZE)) bytes"
fi

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

# 1. Build props sanity
debugfs -R "cat /system/build.prop" "$IMG" 2>/dev/null > "$tmp/build.prop"
grep -E '^(ro\.build\.id|ro\.build\.date|ro\.build\.type|ro\.adb\.secure)=' "$tmp/build.prop" || true
grep -q '^ro\.adb\.secure=1$' "$tmp/build.prop" || warn "ro.adb.secure is not 1"

# 2. SystemUI APK + signer
debugfs -R "dump /system/system_ext/priv-app/SystemUI/SystemUI.apk $tmp/SystemUI.apk" "$IMG" 2>/dev/null
[ -s "$tmp/SystemUI.apk" ] || fail "SystemUI.apk missing from image"
"$APKSIGNER" verify --print-certs "$tmp/SystemUI.apk" | tee "$tmp/certs.txt" >/dev/null
grep -q 'c8a2e9bccf597c2fb6dc66bee293fc13f2fc47ec77bc6b2b0d52c11f51192ab8' "$tmp/certs.txt" \
    || fail "SystemUI signer does not match the device (c8a2e9bc…)"
echo "SystemUI signer: OK"

# 2b. Launcher3QuickStep APK + platform signer
debugfs -R "dump /system/system_ext/priv-app/Launcher3QuickStep/Launcher3QuickStep.apk $tmp/Launcher3.apk" "$IMG" 2>/dev/null
[ -s "$tmp/Launcher3.apk" ] || fail "Launcher3QuickStep.apk missing from image"
"$APKSIGNER" verify --print-certs "$tmp/Launcher3.apk" | tee "$tmp/launcher_certs.txt" >/dev/null
grep -q 'c8a2e9bccf597c2fb6dc66bee293fc13f2fc47ec77bc6b2b0d52c11f51192ab8' "$tmp/launcher_certs.txt" \
    || fail "Launcher3QuickStep signer does not match platform key (c8a2e9bc…)"
echo "Launcher3QuickStep signer: OK"

# 3. Critical 4.14 kernel / API 30 vendor boot invariants
debugfs -R "stat /system/etc/selinux/mapping/30.0.cil" "$IMG" 2>/dev/null | grep -q 'Type: regular' \
    || fail "missing /system/etc/selinux/mapping/30.0.cil (API 30 vendor will bootloop)"
debugfs -R "stat /system/etc/selinux/mapping/29.0.cil" "$IMG" 2>/dev/null | grep -q 'Type: regular' \
    || warn "missing /system/etc/selinux/mapping/29.0.cil"
debugfs -R "cat /system/etc/selinux/plat_file_contexts" "$IMG" 2>/dev/null > "$tmp/plat_file_contexts"
grep -q '/dev/ion.*ion_device' "$tmp/plat_file_contexts" \
    || fail "missing /dev/ion -> ion_device in plat_file_contexts (qseecomd/keymaster will abort)"
debugfs -R "cat /system/etc/ueventd.rc" "$IMG" 2>/dev/null > "$tmp/ueventd.rc"
grep -q '^import /vendor/ueventd\.rc' "$tmp/ueventd.rc" \
    || fail "missing 'import /vendor/ueventd.rc' in /system/etc/ueventd.rc"
debugfs -R "stat /system/etc/vintf/compatibility_matrix.5.xml" "$IMG" 2>/dev/null | grep -q 'Type: regular' \
    || fail "missing /system/etc/vintf/compatibility_matrix.5.xml"
echo "4.14/API-30 boot invariants (SELinux 30.0, /dev/ion, ueventd.rc, VINTF 5): OK"

# 4. Verify com.android.virt.apex payload is ext4 (not EROFS)
if command -v unzip >/dev/null 2>&1 && command -v file >/dev/null 2>&1; then
    debugfs -R "dump /system/apex/com.android.virt.apex $tmp/virt.apex" "$IMG" 2>/dev/null || true
    if [ -s "$tmp/virt.apex" ]; then
        unzip -qo "$tmp/virt.apex" apex_payload.img -d "$tmp" 2>/dev/null || true
        if [ -s "$tmp/apex_payload.img" ]; then
            VIRT_FS="$(file -b "$tmp/apex_payload.img")"
            echo "com.android.virt payload: $VIRT_FS"
            echo "$VIRT_FS" | grep -qi 'ext[24]' \
                || fail "com.android.virt.apex payload is not ext4 (4.14 kernel has no EROFS)"
        fi
    fi
fi

# 5. Standalone GMS APK (no EROFS gmssystem APEX)
debugfs -R "dump /system/product/priv-app/DuoGmsCoreVic/DuoGmsCoreVic.apk $tmp/GMS.apk" "$IMG" 2>/dev/null || true
if [ -s "$tmp/GMS.apk" ]; then
    GMS_SHA="$(sha256sum "$tmp/GMS.apk" | awk '{print $1}')"
    echo "GMS APK: $GMS_SHA"
    [ "$GMS_SHA" = "$EXPECTED_GMS" ] || warn "GMS APK differs from the known Bluejay APEX"
else
    warn "DuoGmsCoreVic APK not present; GApps will be broken on 4.14 (expected for vanilla)"
fi

if debugfs -R "ls -p /system/product/apex" "$IMG" 2>/dev/null | grep -qi 'gmssystem'; then
    fail "gmssystem.prodvic.apex is still installed; it cannot mount on 4.14"
else
    echo "GMS APEX: absent"
fi

if debugfs -R "ls -p /system/product/overlay" "$IMG" 2>/dev/null | grep -qi 'DuoNavHandles'; then
    echo "DuoNavHandles RRO: present"
else
    echo "DuoNavHandles RRO: absent"
fi

# 6. Embedded 5.4 boot image (auto-installed to boot<slot> on first boot)
EXPECTED_BOOT=ec2c2e4ed4f011ad04ec68dd8ad71fce3b7c55d74a0dcba38c4080ec6dc96cc6
debugfs -R "dump /system/etc/duo/boot.img $tmp/duo_boot.img" "$IMG" 2>/dev/null || true
[ -s "$tmp/duo_boot.img" ] || fail "embedded 5.4 boot image missing at /system/etc/duo/boot.img"
BOOT_SHA="$(sha256sum "$tmp/duo_boot.img" | awk '{print $1}')"
echo "Embedded 5.4 boot image: $BOOT_SHA"
[ "$BOOT_SHA" = "$EXPECTED_BOOT" ] || fail "embedded boot image hash mismatch"
debugfs -R "cat /system/etc/duo/boot.sha256" "$IMG" 2>/dev/null | grep -q "$EXPECTED_BOOT" \
    || fail "embedded boot.sha256 missing or mismatched"

# Informational: stock app handle size in the SystemUI resources.
"$AAPT2" dump resources "$tmp/SystemUI.apk" 2>/dev/null \
    | grep -A1 -E 'dimen/app_handle_(width|height)' | head -4 || true

echo "IMAGE_OK"
