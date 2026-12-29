# Gapless spanning on the original Surface Duo

## Behavior and test procedure

TrebleApp patch 0012 renames **Hide hinge gap** to **Gapless spanning**.
The setting uses the existing `key_disable_hinge_gap` preference and
`persist.sys.phh.duo.disable_hinge` property. The fallback remains off.
No compositor, overlay, input or kernel behavior changed in this patch.
Build 2026122804 predates the rename.

When enabled, no content is hidden behind the physical gap. A line or
photo crossing the hinge can appear offset. Changing the setting requires
a restart. Keep this test separate from ordinary update verification.

1. Coordinate the restarts with the owner. Use the original Duo on USB
   and check both batteries. Record the build, the original switch state,
   property, display size and density, rotation, active screen and
   multitasking choices. Keep a verified recovery image available.
2. With both screens open, compare the default 2784 × 1800 layout
   (84 px reserved for the hinge) with the 2700 × 1800 gapless layout.
   Use the Settings switch and restart to change modes. Record the
   display bounds and overlay state after each boot.
3. Span a test grid across both screens. Check the first and last visible
   columns, tap targets on either side of the seam, continuous strokes
   and drag placement in both rotations. Verify the offset on each
   screen separately when folded back, including a side flip.
4. Exercise two, three and four apps, both divider orientations, rotate
   and remove each type of pane. Check that the divider and drop cues
   track the actual seam. Verify book, curl and Power effects, both
   previews and cleanup after interrupted gestures.
5. Restore the original switch through Settings, restart, and verify the
   original geometry, touch on both screens, rotation and preferences.
   Record the results in the handoff before promotion.

## Original Duo results on 2026122805

| Setting at startup | Display | Vendor bezel | Android display feature | Shell divider |
| --- | --- | --- | --- | --- |
| Original off | 2784 × 1800 | 84 px | hinge 1350–1434 | 34 dp |
| On | 2700 × 1800 | 0 px | fold at 1350 | 10 dp |
| Restored off, twice | 2784 × 1800 | 84 px | hinge 1350–1434 | **10 dp** |

**Hold promotion.** The switch restored the legacy property to explicit
zero (originally unset). Both no-hinge packages still appeared enabled.
Verbose lookup attributed the 10 dp value to the immutable
`SurfaceDuo1NoHingeWMShellOverlay.apk`. The actual split bounds after
restoring off still need measurement. The original divider was 68 px
and the gapless divider was 20 px at the owner's 320 dpi override.

The manifest checks `persist.sys.phh.duo.disable_hinge=1` and
`ro.boot.hardware=surfaceduo`. Compare the property check in
`ParsingPackageUtils` with the re-use of parsed packages in
`PackageCacher`. A stale parse is a hypothesis. Verify with a targeted
test across two boots before changing cache behavior. Do not clear
global package data or force-disable immutable overlays.

The [device record](HISTORY.md#2026-12-29--2805-on-the-original-duo)
covers touch, the two screen offsets, rotation, nesting and HingeVeil.

### Read-only follow-up on 2805

After the final restart, both no-hinge packages still showed
`STATE_ENABLED`, immutable, last update 03:03:16 PST during the
gapless boot. The property was already 0. Verbose resource lookup
resolved the Android feature from `SurfaceDuo1DisplayFeaturesOverlay.apk`
and the System UI divider from `SurfaceDuo1NoHingeWMShellOverlay.apk`.
The running Shell dump showed `DragLayout.mDividerSize=20` at 320 dpi.
This confirms the stale width reaches a live consumer. No split was
opened during this follow-up, so the final task bounds remain unmeasured.

The two paths in this checkout explain how the results can diverge.

1. `frameworks/base/core/java/android/content/res/AssetManager.java:349`
   creates framework idmaps in Zygote. In `com/android/internal/content/om`,
   `OverlayConfig.getZygoteInstance` uses a scanner. `OverlayScanner.java:183–201`
   reads the manifest and checks current system properties.
2. System server instead initializes `OverlayConfig` from the package
   provider in `InitAppsHelper`. `ParallelPackageParser.java:168` allows
   cache hits. In `com/android/internal/pm/parsing/PackageParser2.java:113–134`,
   a cache hit returns before manifest parsing. `PackageCacher` considers
   the file, flags, path, timestamps and feature flags. It does not key
   these entries on the Duo property. The property check in
   `ParsingPackageUtils.java:3322` runs on a fresh parse.
3. A first off boot skips the two overlays without caching a successful
   result. Enabling gapless allows a successful parse and cache write.
   A later off boot can reuse that positive result. This predicts the
   observed asymmetry. Shell cannot inspect the protected cache, so a
   particular cache hit has not been directly observed.

## Build 2026122901

Framework patch 0077 skips both reading and writing parsed-package
cache entries for the two original Duo no-hinge APKs. The check matches
the exact file names under /product/overlay or /system/product/overlay.
Every scan re-evaluates the existing manifest conditions. It leaves the
preference, property default, resources, Duo 2 and all other caches alone.
No cache deletion is required, even with entries from 2805.

A host probe exercised the old and new Java cache methods with temporary
files and stand-ins for Android serialization and freshness checks. Across
12 paths, the old methods reused positive entries. The new methods ignored
even pre-existing entries for the two intended overlays. Normal controls
still hit. This isolates cache behavior. Actual package scanning and
overlay selection need the same-image device cycle below.

Repeat off → on → off on **one unchanged image**. A system upgrade may
invalidate the cache and mask the failure. Require 34 → 10 → 34 dp,
68 → 20 → 68 px in DragLayout, and actual split boundaries
1358/1426 → 1340/1360 → 1358/1426 at 320 dpi. Verify touch and rotation.
Do not clear package state or force-disable immutable overlays.

### Hardware result on the original Duo

The full cycle passed on one installation of 2901 at 320 dpi. The
owner confirmed touch on each side in standard and gapless modes.

| Startup | Screen size | No-hinge overlays | Resource | Shell | Split edges |
| --- | --- | --- | --- | --- | --- |
| Standard | 2784 × 1800 | Neither | 34 dp | 68 px | 1358 / 1426 |
| Gapless | 2700 × 1800 | Both | 10 dp | 20 px | 1340 / 1360 |
| Standard restored | 2784 × 1800 | Neither | 34 dp | 68 px | 1358 / 1426 |

Each row includes a real two-app split and three apps with a nested
divider. Rotating the three-app layout and returning to landscape kept
the measured edges. The previous defect is fixed in this test. No
global caches were cleared. The signed build still needs its own
smoke check. The longer touch, HingeVeil and four-app tests above are
from 2805.
