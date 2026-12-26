<p align="center">
  <img src="images/kuu-logo.png" alt="" width="96">
</p>
<h1 align="center">Introducing Kuu</h1>
<p align="center"><strong>The experience Surface Duo always deserved.</strong></p>
<p align="center">
  <a href="https://github.com/draumaz/kuu/releases">Download Kuu</a> ·
  <a href="#installing-kuu">Installation</a> ·
  <a href="#built-on-duo-de">Meet the contributors</a>
</p>

Kuu brings Android 17 to the original Microsoft Surface Duo. Open it like a book and give each app a screen of its own. Fold one side back and the app facing you fills the display.

![A pour-over coffee guide open in Firefox on the left screen and a running stopwatch on the right](images/kuu-coffee.png)

Kuu grew out of [duo-de](https://github.com/Archfx/duo-de), the Surface Duo Dual Experience project led by [Archfx](https://github.com/Archfx). We’re carrying that work forward to make the second screen as natural to use as the first.

## Keep your place

Follow a recipe and time each step without switching apps. Open a link beside the conversation it came from. When you want more room, drag an app to the hinge to spread it across both screens.

Drag the handle at the top of an app to one side and Home appears on the other. Pick a second app there, or leave your widgets in view.

![Kuu Home with weather, shortcuts and the dock on the left while Clock stays open on the right](images/kuu-home.png)

## Home on either side

Swipe the dock toward your other hand. Your favorite apps and the Google search bar move together, and Kuu remembers which side you chose. Fold the Duo back and swipe between the two halves of Home. Your widgets keep their size and their place.

## Designed around the hinge

Fold one screen behind the other and Kuu keeps the stationary screen active. Turn the Duo over to switch sides. Stand it like a tent and turn it around to share the screen with someone across the table.

The little details follow the hardware, too. The power menu opens beside the power button when the screens are side by side. Stack them vertically and the volume slider stays on the upper screen. You can fine-tune the color of each display independently.

## From day to night

<p align="center">
  <img src="images/paivakuu.jpg" width="49%" alt="Päiväkuu, a pixel art sunset reflected in a lake">
  <img src="images/yokuu.jpg" width="49%" alt="Yökuu, the same mountain and lake in moonlight">
</p>

[heyajulia](https://github.com/heyajulia/kuu-boot-animation) created two original wallpapers for Kuu, **Päiväkuu** and **Yökuu**, and the **Pocket Kuu** animation that greets you at startup.

## Installing Kuu

Kuu is an independent, community-built Android distribution for **Surface Duo 1 only**. It includes Google apps, over-the-air updates and a native Linux 5.4 kernel. It does not support Surface Duo 2.

Features shown here reflect the development build. Check the release notes for what’s included in each download.

1. Back up your data. Choose a [release](https://github.com/draumaz/kuu/releases) and confirm that your bootloader is unlocked.
2. Download the matching system image, verify its SHA-256 checksum and decompress it.
3. Follow the instructions for your release. For a supported update from an earlier Kuu build, expand the fastbootd instructions below.

<details>
<summary>Updating with fastbootd</summary>

Replace the example serial and filename with your own. Reboot into userspace fastboot and check the result.

```bash
adb -s SERIAL reboot fastboot
fastboot -s SERIAL getvar is-userspace
```

Continue only if the result is `yes`.

```bash
fastboot -s SERIAL flash system KUU_IMAGE.img
fastboot -s SERIAL reboot
```

Kuu installs the matching boot image on first startup and may restart once. Do not flash `dtbo` or wipe data for a normal update.

</details>

Flashing custom software can cause data loss or leave your device unusable. Kuu is provided as is, without warranty. You install it at your own risk.

## Built on duo-de

[Archfx](https://github.com/Archfx) and the [duo-de contributors](https://github.com/Archfx/duo-de/graphs/contributors) gave Surface Duo a future beyond its original software. Their work on posture detection, display switching and dual-screen window management is the foundation of Kuu.

Kuu is based on the [Android Open Source Project](https://source.android.com/). Its system image builds on the work of [TrebleDroid](https://github.com/TrebleDroid), [phhusson](https://github.com/phhusson), [Alberto Ponces](https://github.com/ponces/treble_aosp) and [thai-ng](https://github.com/thai-ng).

<details>
<summary>More contributors recognized by duo-de</summary>

[AndyYan](https://github.com/AndyCGYan) · [eremitein](https://github.com/eremitein) · [kdrag0n](https://github.com/kdrag0n) · [Peter Cai](https://github.com/PeterCxy) · [haridhayal11](https://github.com/haridhayal11) · [sooti](https://github.com/sooti) · [Iceows](https://github.com/Iceows) · [ChonDoit](https://github.com/ChonDoit) · [farmerbb](https://github.com/farmerbb) · [Ethanol10](https://github.com/Ethanol10) · [mkostersitz](https://github.com/mkostersitz) · [muness](https://github.com/muness) · [Keloran](https://github.com/Keloran) · [RmSnwBrdr](https://github.com/RmSnwBrdr)

</details>

Thank you to everyone who [contributes to Kuu](https://github.com/draumaz/kuu/graphs/contributors), tests builds on their own Duo and [reports issues](https://github.com/draumaz/kuu/issues).

[Documentation](docs/README.md) · [Build guide](skills/kuu-system-image-build/SKILL.md) · [Project history](docs/agent/HISTORY.md) · [Apache 2.0 license](LICENSE.txt)

Bundled third-party components retain their respective licenses.
