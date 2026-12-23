<p align="center">
  <img src="images/kuu-logo.png" alt="Kuu logo" width="140">
</p>

# Kuu

Kuu is a custom Android 17 ROM for the **original Microsoft Surface Duo (Surface Duo 1)**. It is built from AOSP as a GSI and tuned specifically for the Duo's dual screens, hinge, and hardware, with a native Linux 5.4 kernel.

> [!WARNING]
> Kuu supports **Surface Duo 1 only**. Do not flash it on Surface Duo 2 or any other device.

## Highlights

- **Android 17 with Google apps** — signed release images with over-the-air updates, custom Yökuu / Päiväkuu wallpapers, and the Pocket Kuu boot animation.
- **Native Linux 5.4.302 kernel** — bundled inside `system.img` and installed automatically on first boot, with fixes for display, HID-over-SPI touch, camera, audio, VP9 video power draw, first-boot USB attach, charging, and connectivity.

### Smart Screen-Picking & Posture Engine

- **Dual-IMU ML flip & screen picker** — replaces the stock DSP's static-gravity guessing with a 50 Hz dual-IMU classifier so holding the Duo folded (upright, reclined, walking, or shifting grip) never causes random screen flips.
- **Effortless flips with zero bounce-back** — smooth 180° flips (both side-to-side and top-over-bottom, portrait or landscape) switch cleanly with a refractory lock, eliminating awkward wrist flicks and counter-flips.
- **Fold-back stationary-panel memory** — curling one panel behind from dual-screen keeps the panel facing you active instead of guessing from final gravity.
- **Tent & Ramp intelligence** — detects deliberate 180° table spins in Tent mode while rejecting nudges, always selects the angled-up panel in Ramp mode, and promotes/demotes cleanly across the 300°/330° hinge band.
- **Power & stability** — pauses auto-rotation while the hinge is moving, deduplicates closed-lid hall events, and releases posture, hinge, and IMU sensors while the screen is off or closed for deep sleep.

### Home, Dock & Launcher QoL

- **Continuous folded ↔ unfolded home** — folding and unfolding keep your home layout bound with stable widget sizes (no reflow or text-size jumps), jumpcut display transitions, and center-anchored wallpaper zoom. Folded mode pages smoothly through both halves of each unfolded home screen, including cross-slice drag-and-drop rearranging.
- **Single-panel dock & search bar with swipe-to-fling** — the dock and Google search bar keep a consistent single-panel width on one display even when unfolded; swipe right or left on the dock or search bar to spring-fling them across the hinge to the other screen (with damped rubber-band bounce and haptic feedback), persisted across restarts.
- **Hinge-aware layout** — workspace rows, taskbar icons, All Apps, and drop targets part cleanly around the physical hinge.

### Dual-Screen Multitasking

- **Live panel-tiled multitasking with interactive single-panel Home** — dragging a spanned app's App Handle to either screen spring-tiles it live and edge-to-edge onto that panel (with zero Home flash or redraw) while keeping a live, interactive single-panel Launcher on the opposite screen. Tapping an app on the open panel launches it directly into the empty half; scrolling the Launcher steps 1 page at a time, and dragging the single app across the hinge instantaneously glides the dock and search bar to the open panel.
- **Uncluttered App Handle & atomic swaps** — tiled apps use a clean App Handle instead of a desktop header bar; drag any tiled app's App Handle across the hinge to swap two open apps atomically, drag to the center/top to span fullscreen, or use the Handle Menu Split/Fullscreen actions.
- **Rotation-aware, popup-safe & smooth Recents** — tiled panel bounds remap cleanly across landscape ↔ portrait rotation, permission dialogs and share sheets float over spanned apps without splitting them, deep links auto-split cleanly into tiled panels, and swiping up for Recents animates both tiled panels side-by-side with live thumbnails and zero stretching.
- **Folded fullscreen continuity** — folding to single-screen exits split screen and brings only the app on the surviving panel to fullscreen (instead of stacking both apps vertically), and ensures fresh launches always open fullscreen.

### Display & System Polish

- **Hinge-aware SystemUI** — two-panel vertical orientation shifts the volume slider into the top panel instead of straddling the horizontal hinge; the power menu centers cleanly on the right panel in landscape (next to the power button) and the top panel in portrait; live-activity heads-up popups anchor cleanly under their status bar chip; the brightness slider stays visible all the way down to 0%.
- **Per-panel color calibration & Surface Pen** — independent left/right panel color tuning in Settings plus dedicated Surface Pen settings and single-screen pen menu.
- **Subsystem crash resilience** — configures `slpi`, `modem`, `adsp`, `cdsp`, and `venus` SSR to `RELATED` restart level and stops unbound `vendor.fps_hal` at boot to prevent QSEECOM crash loops and spontaneous SoC resets.

## Download and install

Release images are available on the [Releases](https://github.com/draumaz/kuu/releases) page.

1. Download the latest `system` image and verify its SHA-256 checksum.
2. Back up your data and read the matching release notes before flashing.
3. Reboot to fastbootd and confirm the device is in userspace fastboot:

   ```bash
   adb -s <serial> reboot fastboot
   fastboot -s <serial> getvar is-userspace
   ```

4. Decompress the image if needed, then flash `system` and reboot:

   ```bash
   fastboot -s <serial> flash system aosp-arm64-ab-gapps-17.0-<release>.img
   fastboot -s <serial> reboot
   ```

Flashing `system` normally preserves your data. Current images bundle the matching 5.4 boot image and install it automatically on first boot. Do not flash `dtbo`, and do not wipe data unless you explicitly intend to perform a clean flash.

For full flash, recovery, kernel, and troubleshooting instructions, see the [documentation](docs/README.md).

## Documentation

- [Documentation index](docs/README.md)
- [Release notes](docs/releases/)
- [Kuu development handoff](docs/agent/HANDOFF.md)
- [Kuu project history](docs/agent/HISTORY.md)
- [Build workflow](skills/kuu-system-image-build/SKILL.md)

## Contributing and issues

Please report bugs with a clear description, steps to reproduce, and logs or screenshots where possible using [Issues](https://github.com/draumaz/kuu/issues).

## Credits and license

Kuu is built on AOSP and the work of the Treble/TrebleDroid community, including phhusson, ponces, and thai-ng, as well as contributions from the former Duo-DE project and Kuu contributors. The Yökuu and Päiväkuu wallpapers and the Pocket Kuu boot animation were created by [heyajulia](https://github.com/heyajulia/kuu-boot-animation). See the repository history for full attribution.

Kuu is licensed under the [Apache License 2.0](LICENSE.txt). Bundled third-party components remain under their respective licenses.

## Disclaimer

This ROM is provided **as is**, without warranty of any kind. Flashing custom software is done **at your own risk**; the authors are not responsible for device damage, data loss, or other issues resulting from its use. Back up your data before proceeding.
