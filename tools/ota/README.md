# Kuu stable updates

**Settings → System → System updates** downloads a verified archive for
installation from a computer. See the [migration guide](../../docs/MIGRATION.md)
before changing signing identities.

| Feed on `main-17` | Channel | Who receives it |
| --- | --- | --- |
| [config/ota.json](../../config/ota.json) | `stable` | Public test-key clients and private candidates 3001–3003. Frozen at v2026.12.27. |
| [config/ota-signed.json](../../config/ota-signed.json) | `signed-stable` | Official Kuu release-key builds from 2026123004. |

Never replace or redirect the legacy feed. Even a correct signed-release
download would be unsafe to offer as a normal upgrade across the key change.
The updated client requires the official Android platform certificate,
the signed channel and its exact URL. New local test-key builds have no
feed URL. The channel name identifies the image signing family. The
download manifest itself uses HTTPS and hashes, with no install authority.

Keep the signed feed on the last verified release while testing a candidate
locally. Only promote a new offer after validating the public archive and
checksum.

The client checks the archive and the decompressed image against SHA-256
digests and exact lengths. It verifies the download before publishing it
to Downloads. The archive stays compressed. No button prepares a slot,
changes the boot selection or reboots the phone.

[On-device trials](trial/README.md) cover signed preflight and recovery
decisions in isolation. The stable feed cannot activate an installer.

## Revision tags

The revision-aware client shows the numeric build in Settings. It accepts the existing
`vYYYY.MM.DD` tag and eight-digit archive date, plus `vYYYYMMDDNN` with a
matching ten-digit archive suffix and build number. Use a real calendar
date and revision 01 through 99. The build number still controls ordering.

Clients through 2026123007 only understand dated tags. Publish the first
revision-aware update under a **dated** tag. Keep using dated tags on the
shared feed while those clients need direct access. A numeric tag on that
feed will cause their update check to fail. The preview tool rejects
experimental Host Image builds. Starting with 2027010103, it requires
both the USB feature and the production channel marker. Keep
`KUU_USB_IMAGE_TEST` unset for release builds. Setting it to true
marks a test image ineligible for the stable feed.

## Prepare a release

1. Advance `ro.system.kuu.build` in the patched
   `device/phh/treble/aosp.mk` and keep the archived build template
   `build/aosp.mk` in sync. Use a new, increasing number for each
   candidate. Export the patch. Only official privately signed
   `treble_arm64_bgN-user` releases belong on this feed. Android build timestamps and flavor strings are informational.
2. Rebuild and sign TrebleApp with JDK 17. Stage the APK, boot image
   and matching WLAN module, regenerate the build graph and verify the
   system image. Follow the [release checks](../../docs/agent/STARTUP_RELEASE_PLAN.md)
   on the actual Duo. Freeze those bytes before packaging.
3. Compress the tested image, compare the decompressed bytes to the
   original and create a checksum in the release directory with
   `sha256sum "$archive" > "$archive.sha256"`. Use basenames in the
   checksum. Write a short UTF-8 summary for Settings.
4. From the repository root, generate a local preview. Keep the current
   signed manifest in `config/ota-signed.json` while running the command. The
   generator checks the previous number, release tags, the public OTA
   certificate fingerprint, production properties, boot,
   archive checksum and full decompressed content.

```bash
# Set RELEASE_DATE to the tag date as YYYYMMDD. Use the exact tested bytes.
image="builds/aosp-arm64-ab-gapps-17.0-${RELEASE_DATE:?Set the tag date}.img"
tools/ota/publish-ota.sh --image "$image" --archive "$image.xz" \
    --notes builds/update-notes.txt > builds/candidate.json
(cd tools/ota && python3 -B -m unittest test_stable test_preflight)
tools/ota/test-ota.sh builds/candidate.json
```

The shell helpers run locally. They have no GitHub write path or ADB
commands. The app tests need a patched Android checkout at `../aosp`
or `AOSP_ROOT`, JDK 17 and cached Gradle dependencies. They use an
in-memory HTTP interceptor for success and failure cases. The optional
candidate check uses the same parser as the shipping client.

5. Publish the verified archive and sidecar to the matching dated
   `draumaz/kuu` release. Download both through their public URLs to
   an empty directory. Check the filename, byte count, checksum and
   decompressed image against the tested files.
6. Only after those checks, review and promote `builds/candidate.json`
   to `config/ota-signed.json` on `main-17` in a separate commit. Sync
   `dev-17` and verify both cached and uncached feed responses.
   Confirm Settings reports the current build on the Duo. Keep the tag
   at the tested release commit.

## Feed and recovery

Schema 1 accepts one stable Android 17 GApps ARM64 A/B variant. Use
numeric byte counts, epoch seconds, Android major, schema, minimum
client and build. The tag sets the filename and release URL. The
client accepts the exact release URL and a single HTTPS redirect to
a recognized GitHub asset host. Extra variants, malformed fields,
duplicate keys, older builds and mismatched devices cannot offer an update.
An explicit empty manifest has build and date zero, empty version and
notes, and empty delivery and variants arrays. Keep a copy of the last
good manifest. Withdrawing an offer has no effect on installed systems.

The old PHH installer reserved 4 GiB. Kuu images exceed that allocation.
A historical boot failure also required data loss to recover. The old
scripts could publish corrupt fixtures to stable, start installs or erase
state on the wrong phone. They were retired with that workflow. The
[historical test record](https://github.com/draumaz/kuu/blob/d1873c9/tools/ota/README.md)
is useful for understanding the failure. Keep those experiments off
personal devices and production channels.

Digests from one feed verify the files against that feed. Privileged
installation needs independently signed metadata and a tested recovery
path for both Android and the kernel. See the
[installation prerequisites](../../docs/agent/KUU_OTA_PLAN.md).
