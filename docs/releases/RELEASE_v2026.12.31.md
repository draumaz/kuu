**Archived release, build 2026123006.** [Download Kuu 2026123007](https://github.com/draumaz/kuu/releases/tag/v2026.12.30) for the app launch fix and USB host support. The checksums below describe the retired build.

Kuu v2026.12.31 fixes a delay that could leave apps on their splash screens for over a minute after you opened Chrome or followed a link inside another app.

**Updating from v2026.12.30? You can keep your data.** This hotfix uses the same Kuu release keys and kernel #183. If you’re on v2026.12.27 or earlier, moving to Kuu’s release keys requires a **one-time factory reset**. Back up your files, app data and account recovery information off the Duo and read the [migration guide](https://github.com/draumaz/kuu/blob/v2026.12.31/docs/MIGRATION.md) before flashing.

## What changed

Chrome could open its window even when the process that renders web pages failed to start. While Android retried, other apps waited in line. Apps already in memory still opened normally.

Build **2026123006** fixes the way Android 17 checks which Linux capabilities the Duo’s kernel supports when starting a sandboxed process. SELinux remains enforcing. On the original Duo, Chrome rendered pages, links opened inside the Google app, and Calculator and Clock each started in under a second. [Read the investigation and test results](https://github.com/draumaz/kuu/blob/v2026.12.31/docs/agent/NATIVE_ZYGOTE.md).

**Known issue with USB accessories** · On the original Duo we tested, a directly connected GameSir X5 Lite did not power on or appear in Android. Other USB OTG accessories may also be affected. This hotfix leaves the USB drivers unchanged.

## Installing

For the **original Microsoft Surface Duo** running Kuu with an unlocked bootloader. Includes Google apps. Surface Duo 2 is unsupported.

1. Back up the Duo. On v2026.12.30, open **Settings → System → System updates** to download and verify the image, or download the archive and checksum below. The December 27 updater stays on the older signing channel.
2. If downloading from GitHub, verify the archive’s SHA-256. Transfer the archive to your computer and decompress it.
3. From v2026.12.30, follow the [system-only update instructions](https://github.com/draumaz/kuu/blob/v2026.12.31/README.md#installing-kuu). From v2026.12.27 or earlier, follow the [migration guide](https://github.com/draumaz/kuu/blob/v2026.12.31/docs/MIGRATION.md). Keep the bootloader unlocked and never interrupt a partition write.

Already on build 2026123006 with Kuu’s release keys? You have this fix.

## Checksums

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `aosp-arm64-ab-gapps-17.0-20261231.img.xz` | 1,868,183,412 | `2c07a7a54b25af13a2c303b8cf2c2705ac0e0a9175bdfbd8b225afb37879c159` |
| `aosp-arm64-ab-gapps-17.0-20261231.img` | 4,576,215,040 | `2520f1fd557e8655f82a195dfc121305fed51b1210c0908fcd9b956f41e700e5` |
| Embedded boot image | 48,209,920 | `1c5a7ef55073fed5ccbae39c4d4a080006b55ac2610e0ba2f7b34df4f726180b` |

[Kuu source](https://github.com/draumaz/kuu/tree/v2026.12.31) · [Kernel source for #183](https://github.com/draumaz/kernel_microsoft_surfaceduo/commit/81869007a3f12ec048f80cf565ff3bb9c302c5ae) · [December 30 release notes](https://github.com/draumaz/kuu/releases/tag/v2026.12.30)

Kuu grew out of [Archfx’s duo-de](https://github.com/Archfx/duo-de). Thanks to everyone in the Android, TrebleDroid and Surface Duo communities who made this work possible.
