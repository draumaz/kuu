---
name: kuu-system-image-build
description: Build, verify, flash, and package the Kuu AOSP 17 system image (fresh sync or fast incremental siso rebuilds). Use when building system.img, modifying Launcher3/frameworks/SystemUI, fixing GMS/EROFS issues, exporting patches, or flashing a Surface Duo.
---

# Kuu AOSP 17 System Image Build

`kuu` is the build/patch repo; the AOSP tree lives in a separate directory:

```bash
KUU_ROOT=/path/to/kuu             # the clone this skill lives in
AOSP=/path/to/aosp             # AOSP 17 root (android-17.0.0_r2)
```

Run commands from `$AOSP` unless noted otherwise.

## Non-negotiables

- **Dirty flash by default**: write only `system` (`/data` is preserved). **Never** run `fastboot -w`, `fastboot erase userdata`, or wipe logical partitions unless the user explicitly asks for a clean flash and confirms.
- **Multi-device safety**: always pass `-s "$S"` (the exact Surface Duo serial) to every `adb` and `fastboot` command when other devices (e.g., wireless ADB) are attached.
- **Verify before flashing**: never flash an unverified `system.img`. Always run `verify-image.sh` and confirm `IMAGE_OK`.
- **Never unlock**: if `fastboot -s "$S" getvar unlocked` is not `yes`, stop immediately.
- **Never `git add -A` or `git commit -a` in `$AOSP`**: the tree intentionally has trimmed `tests/` files. Stage only the exact files you modified.
- **Never push to `upstream`** (`Archfx/duo-de`); push only to `origin`.
- **No `xz` during the dev loop**: compress only at publish time after the flashed image is verified on hardware.

## Host & Container Setup

AOSP 17 needs >= 30 GB RAM + swap. Keep host responsiveness by capping concurrency (`--local_jobs 4` / `-j4` and `nice -n 10`).

```bash
free -h; swapon --show
# If swap is needed:
sudo fallocate -l 16G /swapfile-duo && sudo chmod 600 /swapfile-duo
sudo mkswap /swapfile-duo && sudo swapon /swapfile-duo
```

**Recommended: build inside the Docker builder container** (has `rsync`, Python, and all AOSP host deps preinstalled, preventing `rsync: exit 127` on minimal hosts):

```bash
nice -n 10 docker run --rm \
  -v "$WORKSPACE:$WORKSPACE" \
  -w "$AOSP" \
  kuu-a17-builder bash -c '<build command>'
```

If building directly on Ubuntu/Debian host instead:

```bash
sudo apt-get install -y git git-lfs bc bison build-essential curl flex \
  g++-multilib gcc-multilib gnupg gperf imagemagick jq libncurses5 \
  libssl-dev libxml2-utils lzop m4 python3 rsync unzip zip zlib1g-dev \
  e2fsprogs adb fastboot
```

## Step 1 — Fresh AOSP Sync (skip if tree already exists)

```bash
mkdir -p "$AOSP" && cd "$AOSP"
repo init -u https://android.googlesource.com/platform/manifest \
  -b android-17.0.0_r2 --git-lfs
mkdir -p .repo/local_manifests
cp "$KUU_ROOT/build/default.xml" .repo/local_manifests/default.xml
cp "$KUU_ROOT/build/remove.xml"  .repo/local_manifests/remove.xml
repo sync -c --force-sync --no-clone-bundle --no-tags -j"$(nproc)"
```

Confirm the GApps APEX is a real binary, not a ~132-byte Git LFS pointer:

```bash
ls -lh "$AOSP/vendor/gapps/common/proprietary/product/apex/"*.apex
# If tiny: (cd "$AOSP/vendor/gapps" && git lfs install && git lfs pull)
```

## Step 2 — Apply Patches

Initialize the pinned [components](../../components/README.md) before the
first series. The Duo step generates Host Image and the posture classifier
from these exact revisions. Use a sibling Kuu checkout outside AOSP.

Run from `$AOSP` in the exact order `trebledroid` -> `personal` -> `duo`:

```bash
git -C "$KUU_ROOT" submodule update --init
cd "$AOSP"
bash "$KUU_ROOT/patch.sh" "$KUU_ROOT" trebledroid
bash "$KUU_ROOT/patch.sh" "$KUU_ROOT" personal
bash "$KUU_ROOT/patch.sh" "$KUU_ROOT" duo
```

If any patch fails, stop and report the exact project and patch; never `git am --skip` silently.

Stage the matched 5.4 qcacld WLAN module and the 5.4 boot image from the tracked
`kuu` prebuilts (a fresh sync/`git clean` removes the untracked AOSP copies).
The boot image is embedded in the system image and installed to the active
`boot` partition on first boot, so flashing the system image alone switches the
Surface Duo 1 to the 5.4 kernel:

```bash
bash "$KUU_ROOT/skills/kuu-system-image-build/scripts/stage-wifi-module.sh" "$AOSP" "$KUU_ROOT"
bash "$KUU_ROOT/skills/kuu-system-image-build/scripts/stage-boot-image.sh" "$AOSP" "$KUU_ROOT"
```

Build the patched updater before building Android. Run these commands
with JDK 17 on `PATH` and in `JAVA_HOME`, then return to the Android JDK
in step 4. The platform build consumes the copied APK.

```bash
(
  set -e
  cd "$AOSP/treble_app"
  export ANDROID_HOME="${ANDROID_HOME:-$PWD/sdk}"
  ./gradlew --no-daemon --max-workers=2 testDebugUnitTest --tests me.phh.treble.app.KuuUpdateTest
  bash build.sh release
  install -m 0644 TrebleApp.apk "$AOSP/vendor/hardware_overlay/TrebleApp/app.apk"
)
```

For a new stable image, reserve a higher `ro.system.kuu.build` in the
patched `device/phh/treble/aosp.mk` and the matching `build/aosp.mk`
template. Regenerate the product graph after changing product properties,
the file list or the target. An old cached graph can package the wrong
feed or retain the retired `ota.sh`. See the [stable update workflow](../../tools/ota/README.md).

## Local signing identity

On a host provisioned for [private signing](../../tools/signing/README.md),
export `KUU_SIGNING_DIR` in the local shell before running the helper.
Stage GMS and the other inputs first.
Skip the manual Android build commands in step 4. The helper supplies
the read-only key mount, builder and checks. Verify private images
with both KUU_SIGNED_OK and IMAGE_OK, including staged copies. A bare
container cannot see the host keys. Never use a public-key build as
an update for a private installation.

```bash
bash "$KUU_ROOT/skills/kuu-system-image-build/scripts/build-image.sh" "$AOSP"
```

## Step 3 — Unpack GMS APEX for 4.14 Kernel (GApps builds only)

Surface Duo's 4.14 kernel has **no EROFS support**, so `com.google.android.gmssystem.prodvic.apex` fails to mount in `apexd` (`No such device`), leaving GMS unprivileged and crashing with `INTERACT_ACROSS_USERS`.

> Do **not** use the archived legacy buildbot (`legacy/buildbot/build.sh`);
> use the verified helper instead:

```bash
bash "$KUU_ROOT/skills/kuu-system-image-build/scripts/unpack-gms.sh" "$AOSP" "$KUU_ROOT"
```

This extracts `PrebuiltGmsCoreVic.apk` (requires `fsck.erofs` from `erofs-utils >= 1.6`), installs it as privileged `DuoGmsCoreVic`, removes the EROFS APEX from `PRODUCT_PACKAGES`, and verifies the SHA-256. Skip for vanilla (`treble_arm64_bvN-cp4a-user`).

## Step 4 — Build `system.img`

### Toolchain Environment (required for both full and incremental builds)

```bash
export ALLOW_MISSING_DEPENDENCIES=true
export JAVA_HOME="$AOSP/prebuilts/jdk/jdk25/linux-x86"
export ANDROID_JAVA_HOME="$JAVA_HOME"
export PATH="$JAVA_HOME/bin:$PATH"
export OUT_DIR=out
export ANDROID_BUILD_TOP="$AOSP"
export TARGET_PRODUCT=treble_arm64_bgN        # treble_arm64_bvN for vanilla
export TARGET_BUILD_VARIANT=user
```

- **JDK 25 is mandatory**: AOSP 17 `kotlinc` passes `--sun-misc-unsafe-memory-access=allow`, which JDK 17/21 rejects.
- **`OUT_DIR=out` is mandatory**: `gen_build_prop.py` crashes with `TypeError: NoneType` if unset.

### A. Full Build (first compile, or after editing `Android.bp` / `.mk` / `PRODUCT_PACKAGES` / adding files)

```bash
cd "$AOSP"
source build/envsetup.sh
lunch treble_arm64_bgN-cp4a-user
m -j4 systemimage
```

If you **removed** a module (RRO, APEX, APK), Soong does not prune stale staging files — clean staging first:

```bash
m -j4 installclean
rm -rf "$AOSP/out/target/product/tdgsi_arm64_ab/system" \
       "$AOSP/out/target/product/tdgsi_arm64_ab/system.img" \
       "$AOSP/out/target/product/tdgsi_arm64_ab/obj/PACKAGING/system_intermediates" \
       "$AOSP/out/target/product/tdgsi_arm64_ab/installed-files."*
m -j4 systemimage
```

### B. Fast Incremental Rebuild via `siso ninja` (edits to existing `.java` / `.kt` / XML files)

Skips Soong/Kati regeneration completely. Typical times on `--local_jobs 4`:
- **Launcher3-only change**: ~5–8 min (~22 ninja steps)
- **`frameworks/base` (`framework-minus-apex` + `services`)**: ~15–20 min

```bash
cd "$AOSP"
# (with the 8 toolchain env vars above exported)
prebuilts/siso/linux-x86/siso ninja \
  -f out/combined-treble_arm64_bgN.ninja \
  --config_repo_dir=out/siso_config \
  --local_jobs 4 systemimage
```

- Always use `out/combined-treble_arm64_bgN.ninja` (the kati-only ninja graph fails with `unknown pool name "highmem_pool"`).
- Always pass `--config_repo_dir=out/siso_config` so Siso loads its local execution config cleanly.

Output: `$AOSP/out/target/product/tdgsi_arm64_ab/system.img`.

## Step 5 — Verify the Built Image

Run `verify-image.sh` against the `$AOSP` root (not the `.img` path):

```bash
bash "$KUU_ROOT/skills/kuu-system-image-build/scripts/verify-image.sh" "$AOSP"
```

Confirm `IMAGE_OK`. It checks:
1. Image size against the previous `4,509,954,048` byte baseline. Verify available space in `super` on the actual device before relying on a resize.
2. `build.prop` (`ro.build.id`, `ro.build.type=user`, `ro.adb.secure=1`).
3. `SystemUI.apk` signer (`c8a2e9bc…`).
4. 4.14 kernel / API 30 vendor boot invariants (`30.0.cil`, `/dev/ion` -> `ion_device`, `import /vendor/ueventd.rc`, VINTF `compatibility_matrix.5.xml`, `com.android.virt.apex` ext2/ext4 payload).
5. `DuoGmsCoreVic.apk` SHA-256 and absence of `gmssystem.prodvic.apex`.
6. The expected boot image and its checksum, the Kuu stable URL, variant,
   channel, numeric build, platform-signed TrebleApp and absence of legacy
   updater controls.

## Step 6 — Stage & Dirty-Flash

Stage with the release naming convention:

```bash
DATE=$(date +%Y%m%d)
OUTIMG="$KUU_ROOT/builds/aosp-arm64-ab-gapps-17.0-$DATE.img"
test ! -e "$OUTIMG" || exit 1
cp "$AOSP/out/target/product/tdgsi_arm64_ab/system.img" "$OUTIMG"
bash "$KUU_ROOT/skills/kuu-system-image-build/scripts/verify-image.sh" "$AOSP" "$OUTIMG"
e2fsck -fn "$OUTIMG"
cmp "$AOSP/out/target/product/tdgsi_arm64_ab/system.img" "$OUTIMG"
```

Keep the known-good system and its matching boot image together.
Check both battery packs, the USB serial and the current slot with
the owner nearby. Enter userspace fastboot.

```bash
S=DUO_USB_SERIAL
adb -s "$S" reboot fastboot
fastboot -s "$S" devices -l
fastboot -s "$S" getvar is-userspace
fastboot -s "$S" getvar unlocked
fastboot -s "$S" getvar current-slot
```

Continue only on the intended Duo if both flags returned `yes`, the
slot matches and there is room for the image. Stop on any write error.

```bash
fastboot -s "$S" flash system "$OUTIMG"   # ~2 min (17 sparse chunks); auto-resizes system_a
fastboot -s "$S" reboot
```

On Surface Duo 1 (`ro.hardware=surfaceduo`) the system image contains the matched 5.4
boot image at `/system/etc/duo/boot.img`. On first boot after flashing, `rw-system.sh`
writes it to the active `boot<slot>` partition when needed, records the installed
SHA-256 in `/metadata/duo_boot_sha256`, and triggers one automatic reboot into the
5.4 kernel. No separate `fastboot flash boot_a` step is required. Once installed,
the marker is preserved so a manually flashed stock 4.14 boot image is not
overwritten.

- `Invalid sparse file format at header magic` is normal for raw ext4 `system.img`.
- On A/B devices, `getvar partition-size:system_a` requires the slot suffix (`_a`/`_b`) and only works in `fastbootd`.
- Clean flash (only with explicit double confirmation): `fastboot -s "$S" -w` in bootloader, then `reboot fastboot`, `flash system`, `reboot`.

## Step 7 — Post-Flash Hardware Verification

Allow for one automatic restart if Kuu installs a new kernel. On the
completed boot, compare the active slot to the one recorded before the
flash. Check the actual kernel, both batteries and current crash log.

```bash
S=DUO_USB_SERIAL
adb -s "$S" shell getprop sys.boot_completed            # 1
adb -s "$S" shell getprop ro.boot.slot_suffix
adb -s "$S" shell uname -v
adb -s "$S" shell 'cat /sys/class/power_supply/bq27742-{0,1}/capacity'
adb -s "$S" shell getprop ro.system.kuu.build
adb -s "$S" shell getprop ro.system.ota.json_url
adb -s "$S" shell 'pm list packages -s | grep "^package:com.google.android.gms$"'
adb -s "$S" shell 'dumpsys package com.google.android.gms | grep -E "codePath=|pkgFlags=|privatePkgFlags="'
adb -s "$S" logcat -d -b crash | grep -E 'Fatal signal|Cmdline:|Abort message:|Process:|FATAL' | tail -n 20
```

Repeat on a normal restart. See the [startup checks](../../docs/agent/STARTUP_CRASHES.md)
for the touch version, vendor actions, display services and host tests.
Open **Settings → System → System updates** and compare the displayed
build with the image. Check the shipping updater against the release
manifest before promoting the feed.

For UI/layout changes (Launcher3, Taskbar, Hotseat, SystemUI), capture a live screenshot (`adb -s "$S" exec-out screencap -p > /tmp/check.png`) and inspect view bounds with `dumpsys activity top`.

If a Play-updated GMS is ever non-privileged after a dirty flash:

```bash
adb -s "$S" shell pm uninstall-system-updates com.google.android.gms
adb -s "$S" reboot
```

## Step 8 — Export Patches & Publish

### Export patch from an AOSP project

```bash
cd "$AOSP/<project>"
git add <only-your-modified-files>                      # NEVER git add -A
git commit -m "Kuu: <concise description>"
git format-patch -1 --start-number <next-N> \
  -o "$KUU_ROOT/patches/duo/<platform_project_dir>/"
```

Commit and push in `$KUU_ROOT` to `origin` (`dev-17`; fast-forward `main-17` only when releasing).

### Publish-time compression (only after hardware sign-off)

```bash
nice -n 10 xz -T4 -9 -k "$OUTIMG"                       # ~5-10 min, keeps raw .img
xz -t "$OUTIMG.xz"
xz -dc "$OUTIMG.xz" | cmp - "$OUTIMG"
(cd "$(dirname "$OUTIMG")" && archive="$(basename "$OUTIMG").xz" && sha256sum "$archive" > "$archive.sha256")
```

Use [the local publisher](../../tools/ota/README.md) to generate and test
the manifest. Tag the tested commit, verify the draft downloads, then
publish the archive and checksum. Verify both public downloads before
promoting `config/ota-signed.json` in a separate commit. Keep the legacy
`config/ota.json` frozen at v2026.12.27. Check the normal and
uncached feed and the System updates screen. In-place installation remains
disabled until the [recovery tests](../../docs/agent/KUU_OTA_PLAN.md) pass.

## Hard-Won AOSP 17 & Duo Notes

- **AOSP 17 `metalava` API lint**: Any new `public`/`protected` symbol in `frameworks/base` must be annotated with `@android.annotation.Hide` — javadoc `/** @hide */` alone fails `checkapi`! Prefer package-private visibility when possible.
- **No EROFS on 4.14**: Never re-enable `gmssystem.prodvic.apex`; keep `DuoGmsCoreVic`.
- **5.4 kernel is packed in `system.img`**: tracked at `kuu/prebuilts/boot/5.4/boot.img`; `vendor_surface` patch 0003 packs `/system/etc/duo/boot.img` + `.sha256`; `device_phh_treble` patch 0038 makes `rw-system.sh` write it to `boot<slot>` on first boot (Duo 1 only), mark `/metadata/duo_boot_sha256`, and reboot once. No separate `fastboot flash boot_a` step is needed. When updating the kernel, update the prebuilt, `stage-boot-image.sh` `EXPECTED_SHA`, `verify-image.sh` `EXPECTED_BOOT`, and docs.
- **Duo 1 kernel** · #189 uses `50830de01` with the
  [ConfigFS patch](../../prebuilts/boot/5.4/0189-configfs.patch). It retains the Kuu release
  string and module vermagic `5.4.302-kuu-5.4+`. Use the
  [tracked boot image](../../prebuilts/boot/5.4/README.md) and the
  matching WLAN module (`2c2c4624…`) from `prebuilts/modules`.
  Keep experimental and diagnostic kernels out of release builds.
  Leave `KUU_USB_IMAGE_TEST` unset. The original Duo user product includes
  Host Image by default. Setting the flag to true marks a build experimental.
- **System app and branding** · `vendor_surface` patches 0004 and 0005
  select the Kuu WLAN module path and Pocket Kuu animation.
  `platform_packages_apps_Settings/0004` changes About device.
  `treble_app` patches 0003–0006 update the branding, wallpapers,
  preferences and Kuu updater. Use the newly signed APK from step 2.
  Android repackages it, so compare the signer and executable content.
  The system build does not rebuild the app from Kotlin sources.
- **Dogfood fixes (2026-12-16)**: kernel commit `a05ac72f1` fixes HID-over-SPI output report framing and returns 0 from HID_REQ_SET_REPORT so the touch HAL feature-report writes/mode switches succeed (boot image `c618051f...`). `packages_thain_rro_overlays/0001` enables the framework hinge-angle rotation pause on Duo (maxHingeAngle 330, 400 ms hinge timeout, 1000 ms display-switch timeout) so auto-rotation is suppressed while folding/unfolding; `device_phh_treble/0042` marks device state 3 (FOLDED) as `PROPERTY_FOLDABLE_DISPLAY_CONFIGURATION_OUTER_PRIMARY` so WindowManager creates its FoldController under device_state_property_migration. `platform_packages_apps_Settings/0005` sends Settings -> System -> System updates directly to `me.phh.treble.app/.UpdaterActivity`.
- **Boot animation**: source of truth is `vendor/surface/prebuilts/bootanimation/bootanimation.zip`; `bootanimation.mk` installs it as both `/product/media/bootanimation.zip` and `bootanimation-dark.zip`. Regenerate V07 with `uv run studies.py 7` in the `kuu-boot-animation` repo and repack with `./pack.sh`; every zip entry must be Stored. Do not edit `device/phh/treble/bootanimation.zip` (generic fallback, unused on Duo).
- **Duo multi-split (2026-12-16)**: `platform_frameworks_base/0023` extends the split-pair path with nested Duo panes (3 panes = one full panel + the other split perpendicular; 4 panes = 2x2; landscape and portrait follow `DuoPanelGeometry`/`SplitLayout`). Gated by `persist.sys.phh.duo.multisplit` (default `false`; set `1` to enable; `persist.debug.phh.duo.disable_multisplit=1` force-disables). Triggers: drag an app onto an existing split pane (`SplitDragPolicy` -> nested launch/replace), or tap the split button in an app handle menu (split-select opens and routes the newly chosen app into the nested half). Debug shell: `wm shell splitscreen moveToDuoPane <taskId> <basePosition 0|1> [extraFirst 0|1]`; works with existing 2-pane split pairs. Extra stage roots reuse `StageTaskListener` ids 2/3; extra-pane empty close collapses the nested split; exiting split evicts extra tasks back to fullscreen. `platform_frameworks_base/0024` fixes nested split handling (nested counterpart resolution, task-bounds hit-testing, Duo app-handle/status-bar/menu global coordinates, null `RemoteTransition` fullscreen exit) and pins the panel divider to the hinge while spanned (outer divider non-interactive/hidden grabber); each nested panel has a draggable divider handle in the pane gap with independent ratio (vertical drag in landscape, horizontal in portrait). `platform_frameworks_base/0025` adds 25/50/75% snap positions and shrinks the nested divider handle to 40dp so it differs from the 80dp app handles. `platform_frameworks_base/0026` lets the nested divider rest at any ratio with 25/50/75% magnetic snap points and stock 250ms kinetic fling animation, adds drag-to-edge 100% pane dismissal (remove disappearing task / promote survivor), half-panel drop highlights at the actual split ratio, per-half pane replacement when dropping onto an already-nested panel, and publishes nested visible task ids in the recents split pair. `platform_packages_apps_Launcher3/0011` isolates each split target in the recents animation and places nested panes at their fractional screen bounds, fixing taskbar/overview transparency flashing and stale pane sizing. Image `builds/aosp-arm64-ab-gapps-17.0-20261216-kuu-multisplit7.img` sha256 `9f6eefe17e9c5c4bd993cac158fbbae9a8d02829d30f9de2decaf78e50b17364` (`IMAGE_OK`, embeds boot `c618051f...`; previous `multisplit5.img` `0718d2ad...`), dirty-flashed via fastbootd `/data` preserved. Hardware-verified on 2026-12-16: 3/4-pane creation, portrait/landscape 2x2 bounds and rotation, app handle split-select nesting, nested-pane collapse when extra task closes, exit split from 4 panes, all four app handles open the correct handle menu and drag without crashing, fullscreen button from base/extra nested panes exits split with the chosen task fullscreen (no crash), outer hinge divider pinned/no horizontal movement, nested divider handles drag vertically in landscape and horizontally in portrait with independent ratios and reflow on rotation, free divider ratio (35% rest) and magnetic snaps (25%/50%/75% -> 416/484, 866/934, 1316/1384 on 1800px panels), 40dp nested handle vs 80dp app handle, half-panel nested drop highlight and base/extra pane replacement, 100% divider dismissal for extra and base panes, taskbar/recents swipe stable in 3/4-pane splits with no transparency flashing, exiting split removes divider overlays. `platform_frameworks_base/0030` adds a 20% center-band whole-panel replacement target for nested panels with full-panel highlight and delayed old-task eviction, makes nested dividers non-touchable during drags, and handles drops of apps already open in split stages via same-panel half swaps, cross-panel swaps/moves, and extra-task moves with source-panel collapse; image `builds/aosp-arm64-ab-gapps-17.0-20261217-kuu-halfpanel5.img` sha256 `fa4b70fe...` (`IMAGE_OK`, dirty-flashed and boot-verified; manual edge-case UI retest pending). `platform_frameworks_base/0031` moves the nested divider window to `TYPE_APPLICATION_OVERLAY` (layer 11, below status bar/QS/IME) and hides the nested dividers/backdrop while overview/recents is visible; image `builds/aosp-arm64-ab-gapps-17.0-20261217-kuu-halfpanel6.img` sha256 `a4020f2b...` (`IMAGE_OK`, dirty-flashed and boot-verified: no divider over QS or recents; divider drag and restore verified). `platform_frameworks_base/0032` + Launcher3 `0013` default-enable the Duo two-panel DisplayArea policy (`persist.debug.phh.duo.disable_panels=1` kill-switch), route Home/Taskbar/deep-shortcut launches by source bounds into `Panel0Tasks`/`Panel1Tasks`, and remove the legacy Launcher freeform override; image `builds/aosp-arm64-ab-gapps-17.0-20261217-kuu-panels.img` sha256 `43e57c2b...` (`IMAGE_OK`, dirty-flashed and boot-verified: left/right panel launches, Taskbar launch, per-panel Home minimize, portrait rotation, Recents above panels, kill-switch). `platform_frameworks_base/0033` makes `focusTopTask()` prefer the `DefaultTaskDisplayArea` Launcher/Recents task while Duo panels are active so swipe-up dismiss doesn't bounce focus back to a visible panel app; image `builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-panels2.img` sha256 `88e0797f...` (`IMAGE_OK`, dirty-flashed and verified: swipe-up from right and left panels minimizes only the focused panel, Recents still works, no glitch). Not yet physically tested: fold/unfold after the 0024/0025/0026 divider changes.
- **Duo hinge 300°/Peek removal/Hall dedup (2026-12-18)**: `packages_thain_services_PostureProcessor/0002` adds the Duo 1 Automatic-mode angle override (promote Brochure/Flip at <=300°, persist.sys.phh.duo.dual_on_angle, demote at >=330°, persist.sys.phh.duo.dual_off_angle; Tent/Ramp stay single-screen; hardware-verified, image `builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-hinge300.img` sha256 `518836e5...`). `0003` removes Peek overlay/listener/resources/hooks; `0004` deduplicates closed-lid Hall events (nullable previous state, ignore repeated identical values, dedup MSG_TURN_OFF_SENSORS, SENSOR_DELAY_NORMAL, exact non-wakeup sensor, hinge/handler cleanup); treble_app `0005` removes Peek settings; device_phh_treble `0043` + vendor_gapps `0006` drop `com.thain.duo` from default notification listeners. Image `builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-nopeek-hallfix.img` sha256 `12d21d40...` (`IMAGE_OK`, dirty-flashed/booted and hardware-verified: closed 36 s had one `hall value: 1 -> 0` / one `0 -> 1`, zero close spam, no Peek overlay cracked <50°, no Peek service in package). Existing old `/data/system/notification_policy.xml` can retain a stale approved listener entry for the removed Peek service (one-time "service not found" warning); fresh `/data` is clean.
- **Duo deep-link auto-split + app handles removed (2026-12-18)**: `platform_frameworks_base/0036` (AOSP `frameworks/base` `4aeb64c05`) adds generic external-launch auto-split in `StageCoordinator.handleRequest()`: a fullscreen standard app/deep link launching from another package while the previous top task is a fullscreen standard app spanning both unfolded Duo panels enters hinge-pinned split (trigger side at `SPLIT_POSITION_BOTTOM_OR_RIGHT`/`SNAP_TO_2_50_50`, previous top main; previous top selected by focus/lastActiveTime across all tasks excluding the trigger so Home/Recents launches stay fullscreen; works when the browser task is reused even though its `baseIntent` stays `MAIN`). `platform_frameworks_base/0037` (AOSP `frameworks/base` `530a03156`) hides the top-center app handle on all Duo tasks (fullscreen and split), suppresses drag force-show, and closes stale handle menus; nested divider handles remain. Image `builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-noapphandle.img` sha256 `57e2f2b6...` (`IMAGE_OK`; dirty-flashed/booted; folded single-panel fullscreen verified no app handle; unfolded dual-panel split-handle and reused-Firefox deep-link tests pending because device was folded at flash time).
- **Duo auto-split on second app (2026-12-18)**: `platform_packages_apps_Launcher3/0015` (AOSP Launcher3 `07a8bdd`) makes an in-app Taskbar tap on a second app, when the top task is a fullscreen standard app spanning both Duo panels, auto-enter hinge-pinned system split via `SystemUiProxy.startIntentAndTask`/`startShortcutAndTask`/`startTasks` (current app main, new app side at `SPLIT_POSITION_BOTTOM_OR_RIGHT`/`SNAP_TO_2_50_50`; existing `SplitLayout.isDuoHingePinned` locks divider to hinge). Guards skip home/recents, overview/split-select, same package/task, other users, promise icons, and non-spanned/fullscreen top tasks. Image `builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-autosplit.img` sha256 `44abbb23...` (`IMAGE_OK`; dirty-flashed/booted and hardware-verified: Wikipedia `[0,0][2784,1800]` + Taskbar KittyTune -> main `[0,0][1358,1800]`, side `[1426,0][2784,1800]`, divider `[1358,0-1426,1800]`; repeated Firefox+KittyTune). Deep-shortcut and running-task paths pending hardware check.
- **Duo default spanning launches (2026-12-18)**: `platform_frameworks_base/0035` (AOSP `frameworks/base` `351e380bf`) and `platform_packages_apps_Launcher3/0014` (AOSP Launcher3 `f2d8827`) remove the per-panel launch feature: `DuoDisplayAreaPolicyProvider` is opt-in off by default, `panelForLaunch`/its `LaunchParamsUtil` call are deleted, and Launcher3 `ActivityOptionsWrapper`/`TaskbarActivityContext` leave unfolded Duo single-app launches at default fullscreen spanning instead of per-panel/freeform. Image `builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-spanlaunch.img` sha256 `ea68ab46...` (`IMAGE_OK`; dirty-flashed/booted and hardware-verified: only `DefaultTaskDisplayArea`, workspace/hotseat/taskbar launches span `[0,0][2784,1800]`, hinge drop from split still exits split fullscreen). This supersedes the default panel routing from `0032`/Launcher3 `0013`; the hinge-span drop feature `0034` remains.
- **Duo drag-to-hinge spanning (2026-12-18)**: `platform_frameworks_base/0034` (AOSP `frameworks/base` `e46f4d044`) adds a highest-priority 20% center/hinge `TYPE_DUO_SPAN` drop target on unfolded two-panel Duo displays with both-panel highlight/accessibility announcement, and `SplitScreenController`/`StageCoordinator` spanned launch paths (`startDuoSpannedTask/Intent/Shortcut`). On drop it exits/clears split and nested sub-panels, reparents split/extra tasks to `DefaultTaskDisplayArea`, and launches the dragged app/task/shortcut fullscreen with the default TDA token, fullscreen windowing, and `reparentLeafTaskToTda`. Existing half-panel split targets and 20% nested panel center-replacement targets remain outside the hinge band. Image `builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-hingespan.img` sha256 `29fc1a6b...` (`IMAGE_OK`; dirty-flashed/booted and hardware-verified: taskbar drag to hinge from fullscreen spanned `[0,0][2784,1800]`, from 2-pane Shell split exited split with existing task fullscreen, from 3-pane nested split evicted `duo_side_extra`, removed nested divider overlay, and launched new app full-display). Shortcut drop path unit-tested; 4-pane nested shares path. Requires both panels unfolded (folded single-panel mode keeps normal targets).
- **Kuu default wallpapers**: TrebleApp also acts as the WallpaperPicker2 partner customization (`PartnerReceiver` for `com.android.launcher3.action.PARTNER_CUSTOMIZATION`). `res/xml/wallpapers.xml` lists `kuu_yokuu` ("Yökuu") and `kuu_paivakuu` ("Päiväkuu") from `res/drawable-nodpi/`; `default_wallpapper_hidden=true` hides the single generic default entry, and the `WallpaperPicker2` patch makes `SystemStaticWallpaperInfo.getTitle` return the picker title. From 3002, `device_phh_treble/0066` sets `ro.config.wallpaper` to the system copy of Päiväkuu. This takes precedence over the generic Yökuu overlay and tablet resources. Verify a fresh setup without restoring a wallpaper and check that an update preserves a custom choice. Patches: `treble_app/0004`, `platform_packages_apps_WallpaperPicker2/0001`, `vendor_ponces/0003`; rebuild TrebleApp.apk before `build-image.sh`.
- **TrebleApp rebuild**: `cd aosp/treble_app && JAVA_HOME=$HOME/.gradle/jdks/eclipse_adoptium-17-amd64-linux.2 bash build.sh release` (JDK 17 is required for Gradle 7.5); copy `TrebleApp.apk` to `aosp/vendor/hardware_overlay/TrebleApp/app.apk`.
- **R8 strips inlined methods in `user` builds**: To inspect compiled code, check the pre-R8 jar under `out/soong/.intermediates/.../withres/*.jar`, not `strings` on the final APK.
- **Duo geometry & posture**:
  - `isLargeScreen` (`sw600dp`) cannot distinguish folded from unfolded (half panel is `900×675 dp`). Use `DuoPanelGeometry.mode(spec, w, h)` in framework/SystemUI and `DuoPanels.halves(w, h)` in Launcher3.
  - Duo 1 unfolded (`2784×1800`): left panel `[0..1350]`, hinge `[1350..1434]` (`84 px`), right panel `[1434..2784]`.
  - `Settings.Global["duo_display_composition"]` (`0`=Left, `1`=Right, `2`=Both) is published by `PostureProcessorService` for single-panel sensor handling (ALS pause & accelerometer Z-inversion).
  - **Folded PaneManager detection:** `surface-sdk` `PaneManager` must use the short side (`min(width,height) <= panel`) to detect folded mode and choose folded left/right pane ids `10001`/`10002` from `duo_display_composition`; using `max(width,height)` treats folded `1350x1800` as unfolded and makes Surface Camera mirror the folded-left rear-camera preview.
- **Avoid stale Xposed/Magisk modules**: If a feature has been ported natively into the ROM (e.g., `duo-de-taskbarallicons`, `cts-enabler`), disable the old module on-device or its hooks will double-apply.
- **`wm size` override**: Reset any `display_size_forced` (`wm size reset`) before testing fold/span layouts.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `soong_build` exit 137 | OOM during Android.bp analysis | Ensure 16 GB swap, use `-j4` / `--local_jobs 4` |
| `kotlinc` rejects `--sun-misc-unsafe-memory-access` | Wrong JDK | Export `JAVA_HOME=$AOSP/prebuilts/jdk/jdk25/linux-x86` |
| `gen_build_prop.py` `TypeError: NoneType` | `OUT_DIR` unset | Export `OUT_DIR=out` |
| `unknown pool name "highmem_pool"` | Wrong ninja file | Use `out/combined-treble_arm64_bgN.ninja` |
| `metalava` / `checkapi` fails on new framework symbol | Missing annotation | Add `@android.annotation.Hide` (not just `/** @hide */`) |
| `rsync: command not found` / `exit=127` | Missing host `rsync` | Run inside `kuu-a17-builder` Docker container or install `rsync` |
| `fsck.erofs: option '--extract' doesn't allow an argument` | Ubuntu 22.04 `erofs-utils 1.4` | Use `erofs-utils >= 1.6` (build 1.7.1 from source) |
| Removed package still appears in `system.img` | Stale staging | `m installclean` or delete `out/.../system/<path>` |
| `getvar partition-size:system` fails | Asked in bootloader or missing slot | Run `getvar partition-size:system_a` in `fastbootd` |
| `Invalid sparse file format at header magic` | Raw ext4 image | Harmless |
| `fastboot` says bootloader locked | Real lock | Stop; do not flash |
| Surface Duo 1 boots stock 4.14 once after dirty-flashing system | Expected on a stock boot_a: `rw-system.sh` auto-installs `/system/etc/duo/boot.img` to `boot_a`, writes `/metadata/duo_boot_sha256`, and reboots once into 5.4 | Let it reboot once; verify `uname -r` is `5.4.302-kuu-5.4+` |
| Manual stock 4.14/custom boot not overwritten after first 5.4 boot | `/metadata/duo_boot_sha256` matches embedded target SHA, so `rw-system.sh` intentionally skips rewriting boot | Delete the marker only if you want the ROM to reinstall its embedded boot image |

## Helper Scripts

- `scripts/unpack-gms.sh AOSP [KUU_ROOT]` — extract GMS APK from EROFS APEX into `DuoGmsCoreVic` (idempotent).
- `scripts/stage-wifi-module.sh AOSP [KUU_ROOT]` — stage the tracked matched 5.4 `qca_cld3_wlan.ko` into `vendor/surface/prebuilts/modules/` (SHA-256 verified).
- `scripts/stage-boot-image.sh AOSP [KUU_ROOT]` — stage the tracked 5.4 boot image into `vendor/surface/prebuilts/boot/5.4/` (SHA-256 verified); it is packed into `/system/etc/duo/boot.img` and installed to `boot<slot>` by `rw-system.sh` on first boot.
- `scripts/build-image.sh AOSP [fast|clean]` — export JDK 25 + toolchain env, then run either a fast `siso ninja` incremental build (`fast`), a cleaned product rebuild (`clean`), or a full `lunch` + `m -j4 systemimage`.
- `scripts/verify-image.sh AOSP [IMAGE_PATH]` — verify image size, `build.prop`, SystemUI & Launcher3QuickStep platform signer, 4.14/API-30 boot invariants, GMS APK hash, and APEX/RRO state. Prints `IMAGE_OK`.
