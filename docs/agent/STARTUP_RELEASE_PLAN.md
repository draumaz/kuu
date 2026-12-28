# Kuu startup fixes and release plan

**Target** · December 27, 2026, Pacific time. Aim for a public
`v2026.12.27` by 21:30, with room for one more test cycle before
midnight. Use the actual release date if the work crosses midnight.
The starting point was the December 27 handle image on #159.
The [crash analysis](STARTUP_CRASHES.md) records the actual measurements,
including the first candidate that failed the upgrade test.

**Update path** · Make this the first build that checks Kuu for future
updates. Existing builds still point to duo-de and need a one-time
manual upgrade. Keep the same downloadable archive for manual installs.
See the [Kuu OTA plan](KUU_OTA_PLAN.md) for activation and recovery tests.

## What qualifies for release

The same image must pass the first-boot kernel update and a subsequent
normal restart on the original Surface Duo. On both settled boots, verify
the touch version, both Qualcomm launch decisions and a complete animation
with one continuous SurfaceFlinger process. Check the new boot's log
window for all four failures and new crashes. Historical tombstones can
remain. If a cause is still uncertain or a regression appears, keep the
candidate on `dev-17` and leave the public release unchanged.

## Evening schedule

Estimates assume a start around 17:00 and a warm Android build tree.
The last two incremental images took about 14 and 23 minutes. Changes to
init can rebuild more dependencies. Keep one heavy job running at a time.

| Pacific time | Work | When the Duo is needed |
| --- | --- | --- |
| 17:00–17:45 | Freeze the baseline, reserve the Kuu build number, implement the touch version reader and verify the temporary boot image. | None |
| 17:45–18:05 | Test the temporary kernel on the installed Android build. Capture the unchanged init and graphics sequence. | Open on PC USB, owner nearby for about 10–15 minutes |
| 18:05–19:15 | Fix the two stale launches. If needed, run the diagnostic image. Prepare the Kuu feed and updater tests during build time. | One optional 10–15 minute USB window |
| 19:15–20:15 | Finish the display fix and updater integration, replay patches, rebuild the app and inspect the final image. | None |
| 20:15–20:50 | Verify the upgrade, restart, touch, charging, multitasking and Settings update check. | About 25–35 minutes, including physical checks |
| 20:50–21:30 | Compress the tested bytes, validate downloads, promote the branch, publish and verify the feed. | Brief update check after publication |

The updater adds a product configuration change and an app rebuild.
Allow the remaining evening for build graph regeneration and retries.
The target time does not assume a full two-version OTA installation test.

Ask for the phone only when a verified artifact is ready. No unattended
restarts. Check both packs before and after each session. PC USB may
discharge them. Reserve wall charging time if either approaches 50%.
Return the phone between sessions. No alarms, wipes, root changes,
slot switches, DTBO writes or emulator acceptance tests.

## 1. Freeze the inputs and prepare recovery

- Record the exact source revisions, hashes, dirty files, slots and
  available super space. Keep the installed `handledrop-front.img`
  (`f7dbb7cb…41956154`) and matching #159 boot (`93286f25…14ab49bc`)
  together. Verify both full hashes against HANDOFF before testing.
  Keep the December 25 rollback and existing release archives.
- Use an isolated kernel checkout at `be5ef98d0`, the reproducible #170
  SPI HID recovery build. Confirm its control image against the saved
  #170 hash before changing it. Local kernel HEAD includes the separate
  #181 SPMI experiment. Exclude it, #171 fault injection and experimental
  NPU, ALC, clock and interconnect changes.
- Save a filtered reference from the current boot. For every trial use a
  fresh boot ID, elapsed timestamps, crash buffer, init service state,
  property values and process start times. Keep raw evidence local.
  Compare error signatures and call sites, never a PID across boots.

### Wire the Kuu updater before freezing the release image

Set `ro.system.ota.json_url` to the Kuu stable feed, replace the stale
Android 16 metadata with a safe initial manifest and separate test
publishing from stable. Follow [KUU_OTA_PLAN.md](KUU_OTA_PLAN.md).
Confirm the properties and signed updater inside the staged image.
Test same-version, newer, wrong-device and failed-fetch responses.

The existing installer allocates less space than this image requires.
Keep the candidate capable of checking Kuu and fetching a verified
archive even if installation must wait. Never hand a downloaded archive
to the old 4 GiB installer. Describe exactly which actions passed in
the release notes.

## 2. Restore the Duo 1 touch firmware interface

- In `drivers/firmware/surface/xbl_hlos_hob.c`, use the existing mapped
  handoff and the declared `TouchFWVersion` field. Bound the I/O read to
  the 16-byte field, terminate safely and validate the text. Handle an
  absent mapping, all-zero or erased bytes, CR/LF and a full field.
  Do not modify the handoff layout. Follow the original unknown value
  convention of `0` and record whether the value is real or a fallback.
- Declare the helper in `include/linux/soc/surface/surface_utils.h`.
  In `drivers/firmware/surface/mcfg_check.c`, cache the value before
  publishing a read-only `mcfg/version_status`. Retain the other three
  attributes. No userspace file fabrication or firmware writes.
- Build a temporary candidate, provisionally #182. Check the configuration,
  DTB, ramdisk, command line, module version and WLAN imports against the
  #170 control. Boot it temporarily with the existing Android image.
- **Pass** · The service completes without an abort, the node is
  readable and both `vendor.device.soc_touch` and `vendor.device.touchfw`
  agree with the reported version. Confirm a fallback is justified before
  accepting one. If the copy races, key it to arrival of the actual value.
  Verify the hardware revision is unchanged, the touch service is running,
  both panels swipe and a quiet fold, wake and unlock cycle works.
  The build can also supply the unmodified Android control for step 4.

## 3. Stop only the two obsolete Qualcomm test launches

Both failures reach `setexeccon`. The matching vendor scripts and domains
are absent. Preserve the original vendor partition and SELinux checks.

| Vendor action | Exact operation to check | Missing file |
| --- | --- | --- |
| `init.qti.ufs.rc` on init | `exec u:r:vendor-qti-testscripts:s0 -- /vendor/bin/sh /vendor/bin/init.qti.ufs.debug.sh` | `/vendor/bin/init.qti.ufs.debug.sh` |
| `init.qcom.rc` at boot completion | `start qti-testscripts` with the verified service definition | `/product/etc/init.qcom.testscripts.sh` |

- Check the actual parsed paths and labels first. For a system-only
  distribution, implement a small compatibility check in the init action
  path before either child starts. Evaluate at execution time so the
  relevant partition is mounted. Match Duo 1, exact vendor file, trigger,
  command tokens and, for the named service, executable, script and label.
  Skip only a confirmed missing script (`ENOENT`) on an available
  partition. Preserve normal behavior for all other results.
- Test both matches and near misses, including a different device,
  different label or arguments, a present script, unavailable mount,
  permission error and the adjacent `qcom-post-boot`. Keep the policy,
  generic service failure path and unrelated commands intact.
- **Pass** · Observe the two intended decisions, a successful normal
  boot, working storage and radio, and no corresponding init child
  crashes. If either actual launch differs, investigate that path before
  widening the change.

## 4. Prove what restarts SurfaceFlinger

- On the unchanged Android control, collect early init actions and exit
  reasons, compositor and animation start times, density at first launch,
  and graphics composer and allocator lifetimes. Check the timing against
  the observed 19.549 s start, 20.895 s abort and 24.550 s replacement.
- **If the caller is missing**, make one diagnostic system image with
  the step 3 changes and #159 embedded. Add narrowly scoped logging for
  the density rule, first compositor launch, restart requests and exits.
  Retain the existing restart behavior. Check for a vendor graphics
  service restart or independent compositor failure as alternatives.
  Remove diagnostic hooks from the release build.
- **If the density rule is responsible**, correct
  `device/phh/treble/vndk.rc` for Duo 1. Ensure the intended physical
  density is available before the first compositor reads it. Suppress
  the redundant restart only for that case. Preserve behavior elsewhere.
  An observed final value of 400 alone cannot prove the initial value.
  Keep the 320 override distinct from the 480 vendor property.
- **Pass** · Animation finishes, the initial compositor remains alive
  beyond boot completion, no graphics service enters a restart loop
  and density, hinge geometry and input align in both orientations.
  Keep the graphics transaction failure check intact.

## 5. Build once for distribution and test those exact bytes

1. Record the kernel source commit and make the exact source available
   with the release. Export the Android changes as numbered patches
   under `patches/duo`. Replay on the intended parents and compare with
   the built source. Verify that the prior handle patches remain present.
2. Package the tested boot image in `prebuilts/boot/5.4`. Update its
   README and the expected SHA in both staging and verification scripts.
   Stage boot and WLAN using the project helpers. Verify the matched
   module and kernel ABI. Check available RAM and swap before building.
   Use the existing incremental build if its dependencies remain valid.
3. Verify the output and separately staged copy with `verify-image.sh`,
   `IMAGE_OK`, SHA-256, a read-only ext4 check and a filesystem comparison
   against the installed handle build. Review changed files, metadata,
   SELinux mapping and embedded boot hash. Check the actual free space
   in super. Stage only the release candidate and recovery material.
4. With the owner present, confirm the wired device, unlocked userspace
   fastboot and active slot. Flash only `system`. **The new embedded boot
   hash causes Kuu to update the active boot partition on first boot.**
   Expect one automatic reboot if needed. Verify the running kernel and
   persistent marker where readable. Restart normally again to rule out
   an install loop. Record the upgrade path actually exercised. Keep
   the short installer boot on the old kernel separate from the two
   completed boots on the new kernel when attributing crashes.
5. Confirm all four crashes are absent on both completed boots. Repeat
   two-panel swipes, fold/wake and rotation. Replay panel swaps, overlap,
   cancellation, hinge spans and three- and four-app layouts. Check
   launcher, touch, USB data, Wi-Fi, cellular registration, camera preview,
   silent audio routing and first wall connection. If first attach misses,
   preserve evidence before replugging. Remove temporary apps and helpers,
   restore settings and confirm both batteries and SystemUI stability.

**Recovery** · A failed temporary boot returns to the installed image
on restart. If a persistent candidate fails, stop retries. Use the
verified paired rollback in fastbootd, accounting for the active boot
image and marker. Restoring system alone cannot guarantee recovery if
the candidate kernel cannot start Android. Recheck the active slot and
obtain explicit agreement before any direct boot partition repair.

## 6. Promote and publish

- At planning time `origin/main-17` and `v2026.12.23` were at
  `08814ba`. `origin/dev-17` was at `d1873c9`. There were five commits
  unique to main and 43 unique to dev. The owner confirmed the direction
  of promotion. Finish and verify `dev-17`, then merge that branch into
  `main-17`. Preserve the December 23 release notes and update the
  documentation index. Confirm that the merged runtime tree matches the
  tested development tree. Push the merge as a fast-forward of the
  existing remote main branch and bring dev forward to the same commit.
- After hardware acceptance freeze the raw hash. The two target assets
  are `aosp-arm64-ab-gapps-17.0-20261227.img.xz` and its `.sha256` file.
  Compress the tested image at XZ level 9, keeping the original. Use
  four threads, eight with 16 GiB available, or twelve with 22,000 MiB
  available on the dedicated build host. Check `xz -t` and compare the
  decompressed stream byte for byte with the raw image.
  Generate a SHA-256 sidecar using the archive basename. Test it from
  a clean download directory.
- Prepare the dated release notes, both hashes, source reference, install
  and rollback guidance, verified upgrade path and known limitations.
  Update the docs index, handoff, history and README. Avoid claims about
  battery gains, other upgrade paths or a clean installation.
- Push the reviewed dev commits to Kuu origin. Verify branch ancestry,
  tag availability, public metadata and the exact release commit before
  promoting main and tagging it. Never force-push. The legacy tag workflow
  targets an old builder with no registered runner at planning time.
  Check for a competing run or draft when tagging and cancel any queued
  legacy rebuild for this tag before publishing. Use the tested local
  archive and sidecar, matching the prior two-asset release.
- Stage a GitHub draft, verify downloaded hashes and decompression,
  then publish and recheck the public download, checksum, tag and branch
  heads. Promote the matching OTA manifest last. Confirm the shipped
  build sees itself as current. Keep the prior release available. If
  image testing runs long, retain a private candidate and defer publication.
