**Coming from Kuu v2026.12.27 or earlier? Moving to this release requires a one-time factory reset.** Back up your files and app data off the Duo and check that you can recover your accounts and authenticator. Read the [migration guide](https://github.com/draumaz/kuu/blob/v2026.12.30/docs/MIGRATION.md) before flashing. Going back across the signing change also requires a reset.

Kuu v2026.12.30 is the first public build signed with Kuu’s own release keys. It brings Android 17 with Google apps to the **original Surface Duo**. Build 2026123005 includes kernel #183 and runs with SELinux enforcing.

## What’s new

- **HingeVeil** follows the hinge as you close the Duo, curls a screen away when you fold it back and folds both screens to black when you press Power. Adjust the effects in Settings → Kuu. No accessibility service or Shizuku setup is required.
- **Active screen** keeps your side when you return to Automatic. Long-press the tile to open Kuu settings.
- **Multitasking** shows where a split will go and keeps that choice when you pick an app from Recents. Gapless spanning shows content normally hidden behind the hinge. Switching back restores the standard divider after restart.
- **Gemini** opens on the left when you’re using the left screen alone. With both screens open, the typing box stays clear of the hinge when the keyboard appears.
- **Sound pickers** show the default first and keep the controls on one screen. New installations start with the Päiväkuu wallpaper, Canis Major ringtone, Lalande notification and Argon alarm. The screen timeout is five minutes and the screen saver starts off.
- **System** restores support for older wake locks and fixes a posture service crash during setup. You can check SELinux status under Settings → About device → Android version.

## Installing

These instructions cover an unlocked original Duo already running Kuu. Keep the bootloader unlocked. Surface Duo 2 is unsupported.

- **Earlier public builds** stay on the December 27 update feed. Use the [migration guide](https://github.com/draumaz/kuu/blob/v2026.12.30/docs/MIGRATION.md) to switch.
- **Already using the same Kuu release keys** including private builds 3001–3004? Use the [system-only update instructions](https://github.com/draumaz/kuu/blob/v2026.12.30/README.md#installing-kuu) to keep your data. Builds 3001–3003 need a manual download.
- Download the `.img.xz` and its `.sha256` file. Verify the archive, then decompress it before flashing. System updates on the signed channel can download and verify future images. Installation still requires a computer.

## Tested on the original Duo

We updated from signed build 3004 with data intact and checked both touchscreens before and after folding, Wi-Fi, modem firmware detection, encryption, SELinux and all three sound pickers. We did not repeat first-time setup on 3005 or test calls and mobile data. Earlier builds occasionally stalled at the Microsoft logo while restarting into fastbootd. Never interrupt a partition write.

## Checksums

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `aosp-arm64-ab-gapps-17.0-20261230.img.xz` | 1,868,192,732 | `eb7706941046216aae92977deaf983d5e00ada3549307acad3953ce152ef73fb` |
| `aosp-arm64-ab-gapps-17.0-20261230.img` | 4,576,215,040 | `011399ca8febfe80db280f8bb144493af5b4b62724bec8414b753860332b2d9c` |
| Embedded boot image | 48,209,920 | `1c5a7ef55073fed5ccbae39c4d4a080006b55ac2610e0ba2f7b34df4f726180b` |

[Kuu source](https://github.com/draumaz/kuu/tree/v2026.12.30) · [Kernel source for #183](https://github.com/draumaz/kernel_microsoft_surfaceduo/commit/81869007a3f12ec048f80cf565ff3bb9c302c5ae) · [HingeVeil](https://github.com/draumaz/hingeveil)

Kuu grew out of [Archfx’s duo-de](https://github.com/Archfx/duo-de). Thank you to its contributors and the Android, TrebleDroid and Surface Duo communities.
