# Kuu v2026.12.27

Android 17 with Google apps for the original Microsoft Surface Duo.

## Move an app without closing it

Hold the bar at the top of an app for a moment and drag it to the other screen to swap places. Let go near the hinge to fill both screens. Turn the Duo sideways and the same gesture works between the top and bottom screens. When two windows overlap, Kuu moves the one in front.

You can also move the dock by tapping an empty spot on the other Home screen. This release fixes blank or mismatched previews in Overview and refreshes touch input when the displays wake.

## Charging, startup and touch

- A suspended PC connection could keep the Duo from charging when you moved it to a wall adapter. Kuu now clears that request on dedicated USB-C chargers advertising 1.5 A or 3 A.
- Kuu keeps the display compositor running through the boot animation when the Duo already has the right density.
- Android skips two Qualcomm factory commands when their scripts are missing from the retail image.
- Kernel #183 restores the touch firmware version that Microsoft's startup service reads. It also includes the touch controller recovery fix from #170. This update leaves the controller firmware unchanged.

## Updates from Kuu

**Settings → System → System updates** checks Kuu for newer stable builds. You can save the compressed image to Downloads after the updater verifies both the archive and the decompressed image. Installation still requires a computer. If you're on an earlier build, download this release from GitHub.

## Updating

**Original Surface Duo only.** Back up your files and charge both batteries. These steps assume an unlocked Duo already running Kuu. Flashing carries a risk of data loss. This release doesn't cover first-time installs or Surface Duo 2.

1. Download `aosp-arm64-ab-gapps-17.0-20261227.img.xz` and its `.sha256` file to the same folder. On Linux, check the download and decompress it only if the checksum matches.

   ```bash
   sha256sum -c aosp-arm64-ab-gapps-17.0-20261227.img.xz.sha256 &&
     xz -dk aosp-arm64-ab-gapps-17.0-20261227.img.xz &&
     sha256sum aosp-arm64-ab-gapps-17.0-20261227.img
   ```

2. Compare the image hash below. Connect your Duo by USB, replace `SERIAL` with its serial number and enter fastbootd.

   ```bash
   adb -s SERIAL reboot fastboot
   fastboot -s SERIAL getvar is-userspace
   fastboot -s SERIAL getvar unlocked
   ```

3. Continue only when both checks return `yes`. Flash the decompressed system image. Restart only after every write succeeds.

   ```bash
   fastboot -s SERIAL flash system aosp-arm64-ab-gapps-17.0-20261227.img &&
     fastboot -s SERIAL reboot
   ```

Kuu installs the matching kernel on first startup and may restart once on its own. Leave it connected. No wipe, separate boot flash, DTBO update or slot change is part of this update.

## Tested on Surface Duo

We updated an original Surface Duo from a private build with kernel #182. The PC wrote only the system image. Kuu installed #183 and kept it through a normal restart. The boot animation finished in 34.1 seconds after the upgrade and 34.0 seconds on restart. The Android crash log was empty on both boots.

Both screens responded to swipes before and after folding. Charging started on the first wall connection after using PC USB. We also checked Wi-Fi, camera preview and audio routing without playback. The updater verified, saved and read back a small test download.

On build `2026122702`, we checked ten app-handle gestures across the two orientations and rotated both three- and four-app layouts. SystemUI is identical in this release. We didn't repeat those gestures on #183.

**Known limits** · This is a community build with AOSP test keys and SELinux in permissive mode. The test Duo had no SIM, so we couldn't verify calls or mobile data. We didn't test a clean install or a direct upgrade from the December 23 release. Perfetto tracing, Qualcomm diagnostics and AT command forwarding can still retry and stop at startup. See the [service notes](https://github.com/draumaz/kuu/blob/v2026.12.27/docs/agent/STARTUP_CRASHES.md#separate-startup-retries).

**Recovery** · Keep a copy of the last working system and its matching boot image. If startup fails, stop and check which kernel is installed before attempting recovery. Restoring Android alone may leave a different kernel active. The [previous release](https://github.com/draumaz/kuu/releases/tag/v2026.12.23) remains available.

## Build 2026122703

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `aosp-arm64-ab-gapps-17.0-20261227.img.xz` | 1,866,377,692 | `f58013168ba2a8ff4a3f5423a572792016a81d9bf09f6a59a9287eca0419e09e` |
| `aosp-arm64-ab-gapps-17.0-20261227.img` | 4,571,668,480 | `ae03899709438a371c108d704833d89eedf49f3ea7e140643294d41871926fac` |
| Embedded boot image | 48,209,920 | `1c5a7ef55073fed5ccbae39c4d4a080006b55ac2610e0ba2f7b34df4f726180b` |

[Kernel source for #183](https://github.com/draumaz/kernel_microsoft_surfaceduo/commit/81869007a3f12ec048f80cf565ff3bb9c302c5ae) · [Kuu source](https://github.com/draumaz/kuu/tree/v2026.12.27) · [Charging tests](https://github.com/draumaz/kuu/blob/v2026.12.27/docs/agent/USB_CHARGING.md) · [Startup investigation](https://github.com/draumaz/kuu/blob/v2026.12.27/docs/agent/STARTUP_CRASHES.md)

Kuu grew out of [Archfx’s duo-de](https://github.com/Archfx/duo-de). Thank you to its contributors and the Android, TrebleDroid and Surface Duo communities.
