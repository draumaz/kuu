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
