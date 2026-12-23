# Kuu AOSP 17 (`v2026.12.23`)

**Android 17 (`android-17.0.0_r2` / `CP4A.261205.010`, SDK 37)** release of Kuu for the **Microsoft Surface Duo**, continuing the native 5.4 kernel port and dual-screen experience from `v2026.12.18`.

## What's New Since `v2026.12.18`

- **Native tiled freeform panels and app handles:**
  - Drag a fullscreen app's top handle to the left or right panel to tile it into an exact edge-to-edge Duo panel freeform window (`[0,0][1350,1800]` / `[1434,0][2784,1800]`, or the top/bottom halves in portrait) with the standard App Handle instead of a desktop header bar.
  - App Handle re-drag snaps a tiled app between Left, Right, and center/fullscreen; tapping the handle opens the Handle Menu with working **Fullscreen** and **Split Screen** actions; dragging a tiled app onto another tiled app swaps them atomically.
  - App Handles are visible for single/dual pane apps (including a right-panel handle for spanned fullscreen apps) and hidden only while a 3/4-pane nested multi-split is active.
  - Tiled panels now fill edge-to-edge behind the status bar, keep the bottom gesture navigation bar visible over Home, and enforce fullscreen for standard tasks when folding to a single panel.
  - App launches and deep links work with the live tiled-panel layout: launching a second app from single-panel Home opens it into the open tiled panel; deep-link auto-split is unified with tiled panels; translucent/system permission and resolver popups no longer trigger auto-split.
  - 1-panel Launcher scrolling steps one page at a time when one panel is occupied, dock/search-bar anchoring glides instantaneously when dragging between panels, and the dock/search bar can be swiped between panels.
  - Rotation remaps tiled panels cleanly between landscape and portrait; Overview animations keep both tiled apps side-by-side with crisp snapshots, smooth card-to-panel return, and preserve tiled freeform bounds when launching from Overview.
- **Drag, split-select, and Overview polish:**
  - Drag-to-split is zero-redraw: dragging an app handle to a panel no longer flashes Home or hides/redraws the app; drop-zone glow z-order and live panel drag transitions were fixed, and dragging an app to the hinge spans it across both panels.
  - Split-select fills the target panel with the full app thumbnail and anchors the dock/search bar to the open panel; the split-select instructions toast stays hidden on unfolded Duo.
  - Portrait multi-window fixes: app-handle tiling regions and bubbles use orientation-aware Duo panel coordinates, the bubble button works for Duo freeform/split tasks, the Split button on split-screen tasks enters nested split-select, nested dividers are created after nested split-select launches, and the bottom-pane split-select app grid is shifted into the open top panel for 3/4-pane creation.
  - Launcher long-press/settings popups clamp to the containing Duo panel so they avoid the hinge in both landscape and portrait.
  - **Hinge-aware power menu:** the power menu is centered on the right panel in landscape and the top panel in portrait, matching the top-panel vertical volume dialog.
  - **Fold to surviving panel:** folding to a single panel keeps only the surviving panel's app fullscreen on top and exits split cleanly, with `duo_display_composition` published before the display resize.
  - Cold-launch freeform open-crop flicker fixed (no full-panel bleed from the uncropped task layer during the open transition).
- **Folded home, wallpapers, widgets, and screen-off power:**
  - Folded single-panel home keeps the virtual unfolded layout, exposes both halves of each page as separate swipe stops, and supports dragging/rearranging icons across folded slices.
  - Widget size ranges stay stable across fold/unfold; fold/unfold transitions use a jump-cut display resize and skip Launcher workspace rebinds, removing the black flash and icon/widget reflow.
  - Folded wallpaper anchoring and zoom pivot match the unfolded display, eliminating the remaining ~71 px folded wallpaper shift.
  - Posture/Hinge sensors are released while the screen is off or closed, and the Hall listener remains registered to wake on lid open.
  - Dock and Google search bar stay on one panel, with swipe-to-fling between panels and persisted panel choice.
- **Posture, panel calibration, and system UI:**
  - Per-panel color calibration service in SurfaceFlinger with a Settings → Display panel calibration screen (left/right gamma and brightness, reset, persistence across reboot).
  - Dual-IMU ML screen-picker and flip decision engine in PostureProcessor: suppresses flaky DSP flips, rejects jostles, handles deliberate rotations, Tent world-yaw spin, and fold-back stationary-panel voting (`persist.sys.phh.duo.smart_panel`, default `1`).
  - Brightness slider remains visible and adjustable at 0% brightness in both Quick Settings and the Settings brightness dialog.
  - Live-activity heads-up popups open in the same panel as their status-bar chip on the Duo split shade.
  - System UI and Settings polish: top-panel vertical volume dialog in two-panel portrait, and clickable **Artwork & boot animation** credit for `heyajulia` in Settings → About phone.
  - Subsystem SSR policy set to `RELATED` for `slpi`/`modem`/`adsp`/`cdsp`/`venus` and unbound `vendor.fps_hal` stopped at boot, eliminating hard SoC resets and the fingerprint HAL crash loop.
  - Hinge-aware Activity Embedding splits snap ratio splits to the physical hinge band; physical hinge bounds are reported by the Duo RRO overlays.
  - Nested multi-split fixes (3/4-pane creation, per-pane resizing, 25/50/75% snap points, free ratios, drag-to-edge pane dismissal, pane replacement, and nested divider visibility below system UI) are included; nested multi-split remains gated by `persist.sys.phh.duo.multisplit=1`.
- **Build and tooling:**
  - Docker builder git identity updated to Emma Anderson's GitHub noreply address.
  - Added official sanitized `tools/duo-record.sh` recorder, dual-IMU screen-picker capture/training tools, Duo 1 hinge geometry in `tools/hinge_lint.py`, and a pipefail-safe `verify-image.sh`.

## 5.4 Kernel Boot Image Notes
This release embeds the matched 5.4 kernel boot image directly in the system image at `/system/etc/duo/boot.img` and installs it automatically on first boot:
- **SHA-256:** `8e7a1e4f92707a3467f111ac35ed2a5e96ba37ca0e1248e481381eb57bf0161b`
- **Kernel:** `5.4.302-kuu-5.4+`, kernel `#147` (commit `993019d37`), including:
  - Faster screen-on: parallel dual-DSI bridge pre-enable and deferred panel-off post-unprepare, cutting wake time from ~606 ms to ~270 ms.
  - USB first-attach fix: transactional DWC3 gadget run/stop state and core soft reset on `vbus_session` start, so the first cable plug after boot enumerates reliably.
  - Charging robustness: Type-C Rp ICL recovery/refresh, APSD retry workaround, and `POWER_SUPPLY_PROP_USB_TYPE`.
  - Retains the 5.4.302-kuu-5.4+ rebrand, VP9 capture-plane `data_offset` fix, charging/battery protection, display/camera/audio/quiet-boot fixes.
- **WLAN module SHA-256:** `2c2c4624b81ac80b4b07974093d49def564ef0e536e1b5a5d8e3bf1e4531e225` (`/system/etc/modules/5.4.302-kuu-5.4+/qca_cld3_wlan.ko`)
- **Persistent install:** dirty-flash only `system_a` via fastbootd (`adb reboot fastboot`); when the embedded boot SHA differs, the first boot writes it to the active `boot<slot>`, records `/metadata/duo_boot_sha256`, and triggers one automatic reboot. No separate `fastboot flash boot_a` step is needed. Never flash `dtbo_a`, never run `fastboot -w` for a dirty update.

## Flashing Notes
1. Decompress `aosp-arm64-ab-gapps-17.0-20261223.img.xz`.
2. **Dirty flash (from `v2026.12.18`, preserves `/data`):**
   ```bash
   adb -s <serial> reboot fastboot
   fastboot -s <serial> flash system aosp-arm64-ab-gapps-17.0-20261223.img
   fastboot -s <serial> reboot
   ```
   On Surface Duo 1 the matching 5.4 kernel is installed automatically from the system image on first boot (the device may reboot once by itself). No separate boot image flash is required.
3. **Clean flash (optional, wipes `/data`):** only when a clean flash is explicitly intended, wipe in **bootloader** mode per the project documentation.

## Build Artifact Checksums
- `aosp-arm64-ab-gapps-17.0-20261223.img`: `cdf6bff2a450296324ce5eec35f52c8a8ebeafab387156237c1caae5639f376a`
- `aosp-arm64-ab-gapps-17.0-20261223.img.xz`: `7affb3a8373f2f0ab520031413ad913ce798594a3884327a1093c99c8f1b8954`
