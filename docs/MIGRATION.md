# Moving to Kuu’s release keys

**For the original Surface Duo running Kuu with an unlocked bootloader.**
This guide assumes a working Android installation and a computer. It does
not cover installing from stock firmware, unlocking a device or Surface Duo 2.

Kuu is moving from Android’s public test keys to its own release keys.
Android uses these signatures to decide which apps can share system data.
Keeping data across this change can prevent essential services from starting.

## Choose your path

| Installed build | What to do |
| --- | --- |
| Public Kuu through [v2026.12.27](https://github.com/draumaz/kuu/releases/tag/v2026.12.27) | Staying on this version requires no action. Moving to an official release signed with Kuu’s new keys requires **one factory reset**. |
| Official Kuu signed with the same release keys, including private candidates 2026123001–2026123003 | Follow the [normal update instructions](../README.md#installing-kuu). Keep your data. Skip the reset below. |
| Custom build, another ROM, or uncertain signing history | Stop and confirm the source and signing identity before flashing. A build number or a `release-keys` tag alone cannot identify the signer. |

Find your build in **Settings → Kuu**. Choose a [GitHub release](https://github.com/draumaz/kuu/releases)
whose notes explicitly identify it as signed with Kuu’s release keys.
If there is no such release yet, wait. The old updater will stay on the
December 27 release. It will never offer this migration.

## Before you start

- **A reset erases apps, accounts, settings and internal storage, including Downloads.**
  Copy photos, files and app-specific exports off the Duo. Open a few files
  from the backup. Check that you can sign in to your accounts and recover
  your authenticator without this phone. A system image contains no personal backup.
- Charge both batteries. Use a reliable USB data cable and a computer with
  [Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools).
  Keep the Duo open and stay nearby through the restarts.
- Keep the last working release and its matching boot image on your computer.
  Going back across the signing change requires another clean install.
  Keep the bootloader unlocked. Signing Kuu does not enroll a bootloader key.
- Enable USB debugging and authorize the computer. Run `adb devices` and
  identify the Duo. Replace `SERIAL` below with its serial number.
  Stop if a command fails or the device identity changes unexpectedly.

## Verify the download on your computer

Download the release’s `.img.xz` archive and matching `.img.xz.sha256`
file into an empty folder. In the Linux examples, replace `KUU_IMAGE.img`
with the actual image filename throughout.

```bash
sha256sum -c KUU_IMAGE.img.xz.sha256 &&
  xz -dk KUU_IMAGE.img.xz &&
  sha256sum KUU_IMAGE.img
```

Check that the archive passed and the final hash matches the raw image hash
in the release notes. Stop on any mismatch.

## One-time migration from public test keys

**Only continue if you chose the factory reset path above and have verified your backups.**
Read the entire procedure before starting. Once the new system has been
written, the old user data is incompatible with it.

1. Enter fastbootd and check the device.

   ```bash
   adb -s SERIAL reboot fastboot
   fastboot -s SERIAL getvar product
   fastboot -s SERIAL getvar is-userspace
   fastboot -s SERIAL getvar unlocked
   fastboot -s SERIAL getvar current-slot
   ```

   The tested original Duo reports `duo`, `yes`, `yes` and slot `a`.
   Stop for a different layout. Do not switch slots.

2. Flash the **decompressed** system image. Keep the cable connected.

   ```bash
   fastboot -s SERIAL flash system KUU_IMAGE.img
   ```

   Wait for every write to succeed. If a write fails, stay in fastbootd.
   Do not reset or reboot into a partially written system. Save the error
   and seek recovery help. Do not flash `dtbo`, change slots or erase other partitions.

3. After a successful write, go directly to the bootloader before starting Android.

   ```bash
   fastboot -s SERIAL reboot-bootloader
   fastboot -s SERIAL getvar product
   fastboot -s SERIAL getvar is-userspace
   fastboot -s SERIAL getvar unlocked
   fastboot -s SERIAL getvar current-slot
   ```

   The same Duo should now report `surfaceduo`, `no`, `yes` and slot `a`.

4. **This command permanently erases user data.** Run it only for the
   one-time signing change, on the verified Duo in bootloader mode.

   ```bash
   fastboot -s SERIAL -w
   ```

   Check that userdata and metadata were erased successfully. On the test
   Duo there was no cache partition and metadata was raw, so fastboot did
   not format it. If an erase or userdata write failed, stop and keep the
   error output. After success, restart.

   ```bash
   fastboot -s SERIAL reboot
   ```

## After setup

Kuu may restart once to install the bundled kernel. Let startup finish.
Check both screens, folding, Wi-Fi, camera and charging before restoring
your files. Restore personal data and supported app backups. Avoid
restoring old system databases, system apps or a raw userdata image.

Official builds from 2026123004 use a separate update feed in **Settings →
System → System updates**. The early private candidates need a manual
system update to join it. Downloads are verified on the Duo. Installation
still uses a computer. Later updates with the same signing identity
normally preserve your data.

The clean transition was tested on an original Duo with candidate 3001.
The subsequent 3002 and 3003 system updates preserved data. Check each
release’s notes for the exact upgrade paths tested on that image.
