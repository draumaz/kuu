# Kuu 2027010103

Turn your original Surface Duo into a read-only USB drive with **Host Image**. Share a local ISO or disk image with a computer while keeping another app open on the other screen.

## Host Image

1. Connect the Duo to your computer with a USB data cable. Open **Host Image** and choose **USB disk** or **CD-ROM**.
2. Tap **Choose image**. Selecting a file in Downloads or internal storage immediately shares the entire image read-only. The computer can read everything inside that image.
3. Keep the Duo unlocked. Once the computer finishes reading, unmount the drive there and tap **Eject** on the Duo. Turning off the screen or unplugging the cable also ends the session.

Allow enough free storage for a temporary copy plus 1 GiB. USB disk accepts images up to 8 GiB in 512-byte sectors. CD-ROM accepts images from 300 sectors to 2,250 MiB in 2,048-byte sectors. Use a compatible ISO for optical mode. USB debugging is optional. Requests initiated from a computer require confirmation on the Duo.

Both modes passed full read-only checksum tests on a Linux PC. Booting a computer from the Duo remains unverified.

## Other changes

- **Browser choice.** Install your preferred browser from Google Play. Kuu no longer bundles Chrome. Google WebView and Trichrome remain available for apps. If you rely on Chrome, sync or back up your browser data before updating.
- **USB storage.** Android now checks for FAT32 and exFAT on USB partitions marked as Linux data (MBR type 0x83). We tested this with simulated partitions. Real drives with that layout still need verification. If Android offers to format a drive containing files you need, dismiss the prompt.
- **Settings.** More dialogs stay on one screen. Kuu shows the numeric build number and offers a copyable link when no browser is installed.

## Installing

For the **original Surface Duo** with an unlocked bootloader. Includes Google apps and Kuu kernel **#189** with narrower USB access for Host Image. Surface Duo 2 is unsupported.

Back up your data. If you’re on Kuu’s release keys, use **Settings → System → System updates** to download and verify the archive, or download the archive and checksum below. Installation still requires a computer. Follow the [installation instructions](https://github.com/draumaz/kuu/blob/v2027.01.01/README.md#installing-kuu) to update in place. Allow an extra restart if Kuu needs to install the kernel.

If you’re coming from v2026.12.27 or earlier, the signing key changed. Follow the [migration guide](https://github.com/draumaz/kuu/blob/v2027.01.01/docs/MIGRATION.md) for the one-time factory reset.

## Checksums

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `aosp-arm64-ab-gapps-17.0-20270101.img.xz` | 1,843,191,796 | `7ea3ffdd7134c4e9fe046ad4c3adcd3366693e0a4ac6ff7f11c8b2e1bc642a8b` |
| `aosp-arm64-ab-gapps-17.0-20270101.img` | 4,556,423,168 | `6bd597fdfc6c26ab221fcdd7ee2b8a2c6dd1968ef8c3ab3faac4a61b58c0b407` |
| Embedded boot image | 48,144,384 | `f1eea4f836bbb34b26840a8a33b7fdca02495303cb84ebf1c958a603ea0f2a0e` |

[Kuu source](https://github.com/draumaz/kuu/tree/v2027.01.01) · [Kernel source and #189 patch](https://github.com/draumaz/kuu/blob/v2027.01.01/prebuilts/boot/5.4/README.md) · [Host Image](https://github.com/draumaz/kuu-hostimage/tree/3b76f9d8c738cd3918b6e8374898620a2aa63f87)

Kuu grew out of [Archfx’s duo-de](https://github.com/Archfx/duo-de). Thanks to the Android, TrebleDroid and Surface Duo communities.
