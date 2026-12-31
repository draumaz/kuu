USB gamepads and hubs now work on the original Surface Duo. This release also includes the December 31 fix for apps hanging on the splash screen after you open Chrome or follow a link inside another app.

**Coming from builds 2026123005 or 2026123006?** Update directly and keep your data. This release replaces the original December 30 and 31 downloads. The December 30 filename is the same, but the contents and checksum have changed. Download a fresh copy and verify it against the checksum below.

**On v2026.12.27 or earlier?** Moving to Kuu’s release keys requires a one-time factory reset. Back up your files, app data and account recovery information off the Duo and read the [migration guide](https://github.com/draumaz/kuu/blob/v2026.12.30/docs/MIGRATION.md) first.

## USB accessories

Kuu now detects when an accessory needs power from the Duo. We verified GameSir X5 Lite input and USB hub detection on an original Duo. For portable storage, use FAT32 or exFAT. A USB stick written as an ISO 9660 disc image may be detected without opening in Files. Dismiss any format prompt if you need the contents. Charging through a hub remains untested.

## Also included

- **HingeVeil** follows the hinge as you close the Duo, curls a screen away when you fold it back and folds both screens to black when you press Power. Adjust the effects in Settings → Kuu. No accessibility service or Shizuku setup is required.
- **Active screen** keeps your side when you return to Automatic. Long-press the tile to open Kuu settings.
- **Multitasking** shows where a split will go and keeps that choice when you pick an app from Recents. Gapless spanning shows content normally hidden behind the hinge. Switching back restores the standard divider after restart.
- **Gemini** opens on the left when you’re using the left screen alone. With both screens open, the typing box stays clear of the hinge when the keyboard appears.
- **Sound pickers** show the default first and keep the controls on one screen. New installations start with the Päiväkuu wallpaper, Canis Major ringtone, Lalande notification and Argon alarm. The screen timeout is five minutes and the screen saver starts off.
- **System** restores support for older wake locks and fixes a posture service crash during setup. You can check SELinux status under Settings → About device → Android version.

## Installing

Build **2026123007** includes Google apps and kernel **#188**. It supports the original Microsoft Surface Duo with an unlocked bootloader. Surface Duo 2 is unsupported.

1. Back up the Duo. On builds 2026123005 and 2026123006, use **Settings → System → System updates** to download and verify the archive. You can also download the archive and checksum below.
2. Move the archive to your computer. For a GitHub download, verify its SHA-256 before decompressing it.
3. Follow the [installation instructions](https://github.com/draumaz/kuu/blob/v2026.12.30/README.md#installing-kuu) for your current version. Keep the USB cable connected during the write. The first startup installs the kernel and may restart once automatically. Keep the bootloader unlocked.

## Checksums

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `aosp-arm64-ab-gapps-17.0-20261230.img.xz` | 1,868,188,320 | `8d2ba53f3d3b83ac6f653eba38a04e6bab26aeca04cd5f7283d5822a7a807269` |
| `aosp-arm64-ab-gapps-17.0-20261230.img` | 4,576,190,464 | `81a48c0652dca1ac013309aeb396bdf2205f312970b418581dd931e6d3850a6d` |
| Embedded boot image | 48,144,384 | `044b426527b670aa8ed2c766beefa21015cc2b2c6f6b1e32d3ced603d8de8c3a` |

[Kuu source](https://github.com/draumaz/kuu/tree/v2026.12.30) · [Kernel source](https://github.com/draumaz/kernel_microsoft_surfaceduo/commit/50830de01fd4ddf91fd24bfb48b105737df18c28) · [USB testing](https://github.com/draumaz/kuu/blob/v2026.12.30/docs/agent/USB_HOST.md)

Kuu grew out of [Archfx’s duo-de](https://github.com/Archfx/duo-de). Thanks to the Android, TrebleDroid and Surface Duo communities for making this possible.
