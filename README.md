<p align="center">
  <img src="images/kuu-logo.png" alt="" width="88">
</p>
<h1 align="center">Kuu</h1>
<p align="center">Android 17 for the original Microsoft Surface&nbsp;Duo</p>
<p align="center">
  <a href="https://github.com/draumaz/kuu/releases">Download</a> ·
  <a href="#installing-kuu">Install</a> ·
  <a href="#built-on-duo-de">Credits</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/kuu-on-duo-night.jpg">
    <img src="images/kuu-on-duo.jpg" alt="Surface Duo open like a book and in tent mode, showing Kuu’s sunset and moonlit landscapes">
  </picture>
</p>

Kuu is a community project that grew out of [Archfx’s duo-de](https://github.com/Archfx/duo-de). It’s our take on how Android should work on two screens.

## Side by side

Open a link next to the message it came from, or time a pour-over without losing your place in the recipe.

<p align="center">
  <a href="images/kuu-home.png"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/kuu-launcher-night.jpg">
    <img src="images/kuu-launcher.jpg" width="400" alt="Home on the left screen and the stopwatch ready on the right"></picture></a>
  <a href="images/kuu-coffee.png"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/kuu-brew-night.jpg">
    <img src="images/kuu-brew.jpg" width="400" alt="A pour-over guide in Firefox on the left while the stopwatch runs on the right"></picture></a>
</p>

Drag an app from the taskbar to either screen. To swap two open apps, hold the little bar at the top of one for a moment, then drag it across. Let go near the hinge to fill both screens.

## From two screens to one

Turn the Duo to stack your apps. Fold it back and you can still use two apps side by side on one screen.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/kuu-turn-night.jpg">
    <img src="images/kuu-turn.jpg" alt="A Surface Duo with a coastal walk above the itinerary. Two more Duos folded back show the guide alone and beside the itinerary in landscape.">
  </picture>
  <br>
  <sub><a href="images/kuu-stacked.png">Stacked</a> · <a href="images/kuu-landscape.png">Landscape</a> · <a href="images/kuu-landscape-split.png">Split landscape</a></sub>
</p>

## Room for four apps

To add a third app in split screen, tap either app’s handle and choose **Split Screen** again. Split the other side for four. Move either divider independently.

<p align="center">
  <a href="images/kuu-three-apps.png"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/kuu-three-night.jpg">
    <img src="images/kuu-three.jpg" width="400" alt="Three apps on Duo, with the guide filling the left screen and the forecast above the itinerary on the right"></picture></a>
  <a href="images/kuu-four-apps.png"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/kuu-four-night.jpg">
    <img src="images/kuu-four.jpg" width="400" alt="Four apps on Duo, with the left divider moved down to make the guide taller than the packing list. The right divider stays centered."></picture></a>
  <br>
  <sub>Stacked screens · <a href="images/kuu-three-stacked.png">Three apps</a> · <a href="images/kuu-four-stacked.png">Four apps</a></sub>
</p>

<p align="center"><sub>The renders use screenshots from development builds. We made four sample apps for the fictional Beacon Bay trip.</sub></p>

## Home on either side

Swipe the dock across or tap an empty spot on the other Home screen. Kuu remembers your choice.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="images/kuu-dock-night-still.webp">
    <source media="(prefers-reduced-motion: reduce)" srcset="images/kuu-dock-still.webp">
    <source media="(prefers-color-scheme: dark)" srcset="images/kuu-dock-night.webp">
    <img src="images/kuu-dock.webp" alt="The Google search bar and six favorite apps move together from the left screen to the right and back.">
  </picture>
</p>

<details>
<summary>View the dock before and after</summary>

![The dock and search bar on the left screen](images/kuu-dock-left.png)

![The same dock and search bar on the right screen](images/kuu-dock-right.png)

</details>

<details>
<summary>More gestures and display settings</summary>

- Fold one screen behind the other to keep the app facing you. Turn the Duo over to switch sides.
- On one screen, swipe between the two halves of Home. Your widgets stay in place.
- Drag a divider to the edge to close a pane.
- Adjust each screen’s color and brightness in **Settings → Display → Panel calibration**.

</details>

## Wallpapers

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/kuu-folded-night.jpg">
    <img src="images/kuu-folded.jpg" alt="A closed Surface Duo between two folded back to a single screen, one showing Päiväkuu and the other Yökuu">
  </picture>
</p>

[heyajulia](https://github.com/heyajulia/kuu-boot-animation) made [Päiväkuu](images/paivakuu.jpg), [Yökuu](images/yokuu.jpg) and the *Pocket Kuu* boot animation.

## Host Image

Share an ISO or disk image with a computer over USB. Open **Host Image**, choose **USB disk** or **CD-ROM**, then tap **Choose image**. Selecting a file shares the entire image read-only. You can keep another app open on the second screen.

Keep the Duo unlocked while the computer reads the image. When it’s finished, unmount the drive on the computer and tap **Eject** on the Duo. Turning off the screen also ends sharing. See the [supported image sizes and formats](docs/releases/RELEASE_v2027.01.01.md#host-image).

## Installing Kuu

**For the original Surface Duo.** Kuu includes Google apps and a Linux 5.4 kernel. Install your preferred browser from Google Play. Apps that display web content can still use Google WebView. Surface Duo 2 is unsupported.

**Coming from v2026.12.27 or earlier?** Moving to Kuu’s release keys requires a one-time factory reset. [Read the migration guide](docs/MIGRATION.md) before flashing. The previous updater will stay on v2026.12.27.

**Already on Kuu’s release keys?** You can normally keep your data. Check **Settings → System → System updates** or download from GitHub. Installation still requires a computer.

1. Back up your data and confirm your bootloader is unlocked.
2. Download a [release](https://github.com/draumaz/kuu/releases), verify the archive’s SHA-256 checksum and decompress it.
3. Follow the release instructions. Use the steps below only when the installed and target releases share the same signing identity.

<details>
<summary>Updating with fastbootd using the same signing keys</summary>

Replace the example serial and filename with your own. Reboot into userspace fastboot and check the result.

```bash
adb -s SERIAL reboot fastboot
fastboot -s SERIAL getvar is-userspace
fastboot -s SERIAL getvar unlocked
```

Continue only if both results are `yes`.

```bash
fastboot -s SERIAL flash system KUU_IMAGE.img &&
  fastboot -s SERIAL reboot
```

Kuu installs the matching boot image on first startup and may restart once. Do not flash `dtbo` or wipe data for a normal update.

</details>

Flashing can erase your data or leave your Duo unusable. Kuu is provided without warranty. Install at your own risk.

## Building Kuu

Kuu uses Android 17 (`android-17.0.0_r2`) and includes a matched 5.4 kernel and Wi-Fi module for the original Duo. A full build produces a single `system.img`.

Use a 64-bit Linux machine with several hundred GB of free space. Allow at least 48 GiB of RAM and swap combined. You’ll need the [Android build dependencies](skills/kuu-system-image-build/SKILL.md), Repo, Git LFS, erofs-utils 1.6 or newer, and JDK 17 with Android SDK 33 for Kuu Settings. The platform uses JDK 25 from the source tree.

A fresh checkout uses public Android test keys. For a release, [set up private signing](tools/signing/README.md) before building. Switching signing keys requires a clean install.

<details>
<summary>Build the Google apps image from a fresh checkout</summary>

Kuu pins [Host Image](components/kuu-hostimage) and [HingeVeil](components/hingeveil) as [Git submodules](components/README.md). Start in the root of your Kuu clone with JDK 17 on your path and `ANDROID_HOME` pointing to the SDK. Run these steps in one Bash session. Use an empty sibling directory for Android.

```bash
set -e
KUU=$PWD
git submodule update --init
TOOLS="$KUU/skills/kuu-system-image-build/scripts"
mkdir ../aosp
cd ../aosp
AOSP=$PWD
repo init -u https://android.googlesource.com/platform/manifest -b android-17.0.0_r2 --git-lfs
mkdir -p .repo/local_manifests
cp "$KUU"/build/{default,remove}.xml .repo/local_manifests/
repo sync -c --no-clone-bundle --no-tags -j4
```

Apply the patches in order, stage the Duo hardware files and build Settings. Stop if a patch fails.

```bash
for series in trebledroid personal duo; do
  bash "$KUU/patch.sh" "$KUU" "$series"
done
for step in stage-wifi-module stage-boot-image unpack-gms; do
  bash "$TOOLS/$step.sh" "$AOSP" "$KUU"
done
(cd treble_app && bash build.sh release)
install -m 0644 treble_app/TrebleApp.apk vendor/hardware_overlay/TrebleApp/app.apk
```

Build and verify the image. The default target is `treble_arm64_bgN-cp4a-user` with four local jobs.

```bash
bash "$TOOLS/build-image.sh" "$AOSP"
bash "$TOOLS/verify-image.sh" "$AOSP"
```

Look for `IMAGE_OK` before using `out/target/product/tdgsi_arm64_ab/system.img`. The [build guide](skills/kuu-system-image-build/SKILL.md) covers incremental builds and troubleshooting.

</details>

## Built on duo-de

[Archfx](https://github.com/Archfx) and the [duo-de contributors](https://github.com/Archfx/duo-de/graphs/contributors) laid the groundwork for how Kuu reads the hinge, switches displays and manages apps across both screens.

Our system image is based on the [Android Open Source Project](https://source.android.com/) and the work of [TrebleDroid](https://github.com/TrebleDroid), [phhusson](https://github.com/phhusson), [Alberto Ponces](https://github.com/ponces/treble_aosp) and [thai-ng](https://github.com/thai-ng).

<details>
<summary>More contributors recognized by duo-de</summary>

[AndyYan](https://github.com/AndyCGYan) · [eremitein](https://github.com/eremitein) · [kdrag0n](https://github.com/kdrag0n) · [Peter Cai](https://github.com/PeterCxy) · [haridhayal11](https://github.com/haridhayal11) · [sooti](https://github.com/sooti) · [Iceows](https://github.com/Iceows) · [ChonDoit](https://github.com/ChonDoit) · [farmerbb](https://github.com/farmerbb) · [Ethanol10](https://github.com/Ethanol10) · [mkostersitz](https://github.com/mkostersitz) · [muness](https://github.com/muness) · [Keloran](https://github.com/Keloran) · [RmSnwBrdr](https://github.com/RmSnwBrdr)

</details>

Thanks to everyone who [contributes](https://github.com/draumaz/kuu/graphs/contributors), tries early builds and [reports issues](https://github.com/draumaz/kuu/issues).

If you’re enjoying Kuu, you can [buy me a coffee on Ko-fi](https://ko-fi.com/draumaz).

[Documentation](docs/README.md) · [Build guide](skills/kuu-system-image-build/SKILL.md) · [Project history](docs/agent/HISTORY.md) · [Apache 2.0 license](LICENSE.txt)

Bundled third-party components retain their respective licenses.
