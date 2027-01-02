# Kuu Development Handoff

_Last updated 2027-01-01 17:59 PST_

This file is the quick-reference distillation of the whole Kuu project.
Deeper history is in `HISTORY.md` (chronological project log, including the
original Linux 5.4.302 kernel-port bring-up); this file is the canonical
current reference for verified state, build/flash recipes, kernel packaging,
root causes, and remaining work. **Read this first**, but only load
the current snapshot, §0, §1/§1.1, the newest image bullet, §5 newest entries,
and §11 as needed — do not read this file or `HISTORY.md` end-to-end.

## Current snapshot (2027-01-01 17:59 PST)

- **Build inputs** · Initialize [component submodules](../../components/README.md)
  before patching. Host Image 3b76f9d includes the #189 policy and
  0102 picker changes. Advance the build number before rebuilding.
- **Installed** · Privately signed 2027010103 over 0102 on system_a.
  Both signed image checks and 0102 recovery checks passed. Kernel #189,
  enforcing, encrypted, Wi-Fi connected, touch registered, no crashes.
  The production marker is present. Host Image, services.jar, boot payload
  and system extension policy match 0102. [Candidate checks](HOST_IMAGE.md#production-candidate-2027010103)
  include split layouts, Google WebView, USB disk and CD-ROM.
- **Published** · [2027010103 release notes](../releases/RELEASE_v2027.01.01.md)
  include checksums. The archive in `builds/0103` passed XZ integrity,
  decompressed byte comparison and checksum verification. SHA-256
  `7ea3ffdd7134c4e9fe046ad4c3adcd3366693e0a4ac6ff7f11c8b2e1bc642a8b`. Both the 3007 and revision-aware
  clients passed the offline dated feed preview for v2027.01.01.
  Both draft and public downloads matched the archive, sidecar and raw
  system image. [v2027.01.01](https://github.com/draumaz/kuu/releases/tag/v2027.01.01)
  points to 2770708. Feed commit a3b6852 offers 2027010103. Normal and
  uncached checks passed for both feeds. The Duo fetched the same manifest.
  GameSir and charger detection
  passed. The hub and physical drive were unavailable.
- **Next** · [TrebleApp patch 0019](../../patches/duo/treble_app/0019-Ignore-stale-input-device-callbacks-after-unplug.patch)
  is queued for the next build. Replay against a440313 matched
  ae5692f. No compilation or device validation yet. See the
  [input listener regression](#input-listener-regression-on-2027010103).
  Physical PC boot remains unverified. No reset.
  The 0102 debugging-off retest lost its UI automation connection. Earlier
  0101 optical and 3104 disk and optical tests passed with debugging off.
- **Sound picker** · All three labeled factory rows appeared first
  without scrolling, with None still checked. Right-panel placement,
  Android version order and saved preference checks passed.
- **Previous release** · [Kuu 2026123007](../releases/RELEASE_v2026.12.30.md)
  is the cumulative replacement for 3005 and 3006. The owner approved
  reusing v2026.12.30 and retiring both earlier release pages after backup.
  The tag now points at 066b12c. Fetch the new tag explicitly in older
  clones. The December 30 archive filename was reused. Verify the new
  checksum. Keep legacy frozen at 2026122703.
  First-time setup on 3007 remains untested.
- **USB host** · [Original Duo results](USB_HOST.md) cover the X5 Lite,
  hub detection and wall charging on #188. The controller and wall charger
  worked on 0103. The hub was unavailable. The 0x83 fallback still needs
  physical FAT32 and exFAT tests.
- **Gemini** · Patch 0081 passed left-only, right-only and standard
  dual-screen keyboard checks. The chat and handle cleared the hinge.
  [Hold 2907](HISTORY.md#2026-12-29--hold-2907-after-gemini-instability).
  Future regression checks should include rotation and Gapless on hardware.
- **Power** · [2905 and #184 trace](HISTORY.md#2026-12-29--2905-fold-and-184-current-limit-trace).
  Both wall connections reached 2 A within two seconds. No change to
  charging logic. 500 mA plateau not reproduced. Verify suspend separately.
  The older touch daemon invalid-release message still occurs on fold.
- **Builds** · [Private signing](../../tools/signing/README.md) requires
  an explicit `KUU_SIGNING_DIR`. Freeze legacy at v2026.12.27.
  The output tree contains signed 3102 with Host Image enabled for
  testing. Keep it off the stable feed.

## Previous snapshot (2026-12-29 04:07 PST)

- **Installed** · [2901](HISTORY.md#2026-12-29--2901-divider-and-boot-checkpoints)
  on system_a, kernel #183 unchanged. Three starts passed. The Gapless
  divider returned to 34 dp and the actual split returned to 68 px on
  the first restart after switching off. Owner has the Duo back.
- **Security transition** · Still public keys and permissive on this
  installation. Verify enforcing and private signing separately. Save
  and push work before any coordinated clean install. A system image
  backup cannot restore user data after a reset. Stable unchanged.
- **Build host** · Keep Thalassa’s 56 GiB swap including zram enabled.

## Previous snapshot (2026-12-29 03:18 PST)

- **Installed** · Development image `2026122805` from `9d174b4` on
  slot A with kernel #183. The [original Duo checks](HISTORY.md#2026-12-29--2805-on-the-original-duo)
  passed the three- and four-app Recents flow in both display modes.
- **Before promotion** · [Gapless spanning](GAPLESS_SPANNING.md) is off.
  The 2784 × 1800 layout returned but the 10 dp divider resource persisted.
  One extra restart stalled at the logo. The installed OS recovered via
  bootloader reboot, with both packs at 82% and an empty crash log.
  Stable is unchanged.
- **Build host** · Thalassa now has 56 GiB swap including zram. Leave
  the two NVMe swap files enabled.

## Previous snapshot (2026-12-28 12:30 PST)

- **Installed on the original Duo (unchanged)** · Development build
  `2026122803` from `7c8230a` on slot A with kernel #183. No image was
  built, flashed or rebooted during the refinement pass, and the live
  device was not accessed.
- **Queued for the next consolidated image** · Framework patch `0072`
  (`ef8711fb4`, dim cleanup) PLUS seven new refinement patches exported
  on `dev-17`:
  - `treble_app` `0008`–`0010` (`f3db85a`, `e23c74f`, `6233e22`): Kuu
    Settings redesign (`Settings → Kuu`), unified Active screen naming
    and summary, HingeVeil curl preview / live slider feedback / smart
    reset, and updater polish (readable build date, last-checked
    timestamp, offline/ahead-of-stable/no-release states, release date,
    filename, keep-screen-on during transfer).
  - `packages_thain_services_PostureProcessor` `0012`–`0013` (`ce9cf39`,
    `f03bb23`): Active screen tile sentence case, accessibility
    descriptions, `QS_TILE_PREFERENCES` trampoline to `DuoSettingsFragment`,
    synthetic curl preview, two-phase image-then-blur capture with LUT
    box blur, transition continuity fixes, and stale `SCREEN_OFF` guard.
  - `platform_frameworks_base` `0073`–`0074` (`1cd266694`, `2c6704154`):
    drag target haptics (`DuoDragHapticHelper`), unified hinge-span &
    swap drop cues, app handle contrast halos, and nested split-screen
    reliability fixes (abort rejected remote transitions, stale
    split-select guard, base-pane extra promotion, rotation surface
    crops/divider refresh, 4→3 handle relayout, visible-only hit-test).
- **Build readiness note** · Two new globbed files were added
  (`PostureTileSettingsActivity.kt`, `DuoDragHapticHelper.java`), so the
  next `systemimage` build must regenerate the Soong graph (with ample
  swap) and rebuild/stage `TrebleApp.apk` before running `systemimage`.
- **Release** · The [December 27 release](../releases/RELEASE_v2026.12.27.md)
  and stable feed (`kuu/config/ota.json`) remain unchanged.

## Previous snapshot (2026-12-28 10:17 PST)

- **Installed on the original Duo** · Development build `2026122803`
  from `7c8230a` on slot A with #183. Only `system` changed. The upgrade
  and normal restart passed with empty crash logs. Eight installed files
  matched the image on each boot. The owner verified touch on both panels.
- **HingeVeil** · Open **Settings → Kuu Treble Settings → Kuu features**
  and look under **Posture**. The [controls and preview](../../tools/hinge_veil/README.md)
  live in Kuu. No companion app, Shizuku or accessibility grant is needed.
  The owner confirmed the book effect, touch on both screens and curl on
  `2026122802`. The settings app, overlay, posture service and kernel are
  byte-identical in `2026122803`.
- **Power button** · The Duo used its ordinary fade when entering Doze
  on `2026122802`. On `2026122803` both the Android key event and the
  owner's physical press selected ColorFade mode 3. The owner saw the
  fold to black and a normal wake. No animation window or layer remained.
  The [test record](HISTORY.md#power-button-and-doze) covers the dim layer
  warning.
- **Queued for the next image** · Framework patch 0072 (`ef8711fb4`)
  removes the dim layer immediately when its window has been removed,
  its surface is gone and no window needs the dim. The host regression
  reproduced the old behavior and passed all six cases with the fix.
  Build `2026122803` predates this patch. Run the
  [Duo checks](../../tools/hinge_veil/README.md#regression-checks)
  after the next install.
- **Returned to the owner** · Both screens active, Automatic, original
  rotation and settings. Wireless debugging stayed on. The packs were
  at 72% and 71%. The temporary USB connection on the PC was closed.
- **Release** · The [December 27 release](../releases/RELEASE_v2026.12.27.md)
  remains public. The stable feed and release branch are unchanged.

## Previous snapshot (2026-12-28 05:47 PST)

- **Installed on the original Duo** · Development build `2026122801`
  from `642a2dd` on slot A with #183. Only `system` changed. The upgrade and normal
  restart both completed with empty crash buffers. The owner verified
  touch on each panel before and after closing the Duo.
- **Active Screen** · Returning from Right screen to Automatic now
  keeps the right panel when the Duo is folded back, even with a
  conflicting left-side reading. In book posture it restored both
  screens. The owner verified touch and an intentional flip. See the
  [host check](../../tools/screen_picker/check_tile.py).
- **App menu** · Verified the **Split this screen** description, tooltip,
  accessibility action and icon with two and three windows. The menu
  closed on rotation and showed the new divider direction when reopened.
  Both pickers opened. With three windows, only the whole panel kept a
  handle. With four, both dividers were present and all handles were
  hidden in both orientations. Window placement used Shell commands.
- **Returned to the owner** · Home, Automatic, original rotation settings
  and Quick Settings order. Removed the helper and all test windows.
  System updates opened Kuu and reported it was up to date.
- **Release** · [v2026.12.27](../releases/RELEASE_v2026.12.27.md) is
  still public. Keep the release branch, tag and feed unchanged.

## Previous snapshot (2026-12-27 21:08 PST)

- **Installed on the original Duo** · Build `2026122703` with
  [kernel #183](https://github.com/draumaz/kernel_microsoft_surfaceduo/commit/81869007a3f12ec048f80cf565ff3bb9c302c5ae)
  on slot A. Tested the upgrade from the private #182 build, a normal
  restart, folding and touch on both panels. No wipe or slot change.
  The on-device gesture and layout tests ran on build `2026122702`.
  The SystemUI hashes matched on both builds. The final image passed
  the Settings, download sample and camera preview checks. Test apps
  and loggers were removed and settings restored. The owner wants
  wireless debugging left enabled.
- **Startup** · All four aborts were absent on both complete boots. The
  touch firmware value was `4.306.139.0`. The boot animations completed
  at 34.140 and 34.016 seconds. See the [measurements](STARTUP_CRASHES.md)
  for the separate service retries. There was no SIM in the test phone.
- **Charging** · The [PC-to-wall test](USB_CHARGING.md) reproduced the
  stale 2 mA input limit. #183 cleared it on the dedicated charger.
  All 31 settled readings showed net charging on the installed kernel.
  Keep the USB suspend limit on data ports. No battery-life claim.
- **Release** · [Notes and checksums](../releases/RELEASE_v2026.12.27.md).
  The release tag marks the merge of `dev-17` into `main-17` and
  contains an empty manifest. Check the [live feed](https://raw.githubusercontent.com/draumaz/kuu/main-17/config/ota.json)
  on `main-17`. It advances separately after public download verification.
  Installation requires a PC. Use the [update procedure](../../tools/ota/README.md).

## Previous snapshot (2026-12-27 16:54 PST)

- **App handles** · Patches 0067 and 0068 are installed and verified
  on the original Duo. Hold the top bar briefly, then drag to the
  other panel to swap or release near the hinge to span. All 15
  gesture replays passed, including three with a covered tile.
  The Android tests had 43 passes and one flag-dependent skip.
- **Phone** · Returned to the owner at 16:13 PST on slot A with #159.
  Both packs were at 94% and touch reported ready. The test apps
  and helper were removed. Wireless debugging remains enabled by
  request. The last read-only startup check found both packs at 89%.
  Coordinate the next USB session with the owner before any reboot.
- **Startup investigation** · The [crash analysis](STARTUP_CRASHES.md)
  traces the deviceinit abort to the missing touch version attribute.
  The [release plan](STARTUP_RELEASE_PLAN.md) covers the kernel and
  init changes, compositor restart, physical tests and promotion to
  `main-17`. Planning only. The installed build is unchanged.
- **Updates** · [Kuu OTA plan](KUU_OTA_PLAN.md). The installed image
  still checks duo-de's Android 16 feed. The existing test publisher
  defaults to Kuu's `main-17`. Keep it away from stable. The current
  installer cannot fit a Kuu 17 image or recover a failed trial boot
  automatically. Test discovery, download and installation separately.

## Previous snapshot (2026-12-27 11:41 PST)

- **Phone returned to the owner for daily use.** All tests stopped.
  At 11:41 PST the packs were at 52% and 54%. Touch reported ready
  with no errors or resets. The normal PC server had the paired Duo
  and wireless debugging remained enabled by request. Leave it alone.
  A normal restart returns to installed #159.
- **Temporary #181 passed the folded check. Installed #159 remains
  on slot A.** The owner confirmed swipes on both panels before the
  run. All 19 files were verified and removed. Wireless debugging
  was restored and the owner wants it left enabled. No reboot needed.
- Kernel `a9b9964f2` is committed locally. The SPMI debug bus stays
  disabled by fuse. AOP now synchronizes. QDSS enable and prepare
  counts were zero at both ends and the enable count stayed zero
  at all seven reads. Its cached rate is 1. GCC and two of ten
  interconnects remain unsynced. Keep the NPU and ALC unchanged.
- Over 45 minutes without USB or wireless debugging, #181 recorded
  492 successful suspends and 50 failures. Android suspended 92.06%
  and APSS reported 93.97% asleep. The gauges lost 88 nominal mAh
  (117.3 mA). No SPI reset or error. All three firmware sleep records
  stayed at zero. No evidence yet of a whole-chip sleep or battery gain.
- The earlier #159 overnight control measured 94.39% Android suspend,
  95.50% APSS sleep and 529 nominal mAh over 6 h 7 min. The last five
  hours had 2,530 WLAN_CE_2 records. Five screen-off hours after
  reconnect had 17,503. These counts use elapsed history times.
  See NEXT_AGENT_POWERFIX.md.
- In four short screen-off windows on #181, raising the PC's TCP
  keepalive interval for the paired Duo from 1 to 30 seconds raised
  Android suspend from 71.25% to 95.14%. The regular server and
  the other transport stayed up. The longer charge comparison ended
  before the first complete interval. No measured battery savings.
  The PC has its usual keepalive settings. See NEXT_AGENT_POWERFIX.md.
- **Retire #180.** At 20:59:41 a single NPU bandwidth withdrawal
  returned success. A fresh driver read and six software requests
  showed zero peak. Contact then stopped. No B logger, ALC release
  or post-change sleep measurement on that boot. The main PMIC's
  PS_HOLD power-off flag cannot identify the cause. Do not repeat
  the change. The remaining helper was verified and removed on #159.
- The new README shows the three- and four-app layouts in both
  orientations and two landscape layouts on one display. All four
  sample apps are gone. The original settings are restored. Avoid
  the bare `wm shell splitscreen` command. It restarted System UI.
  The shorter README retains the previous links and credits.
- `scratch/ownership` confirmed a driver registration conflict and
  identified the outstanding supplier links. Its simulations do
  not justify binding every unused consumer. See `scratch/icc181`.
- The host replay in `scratch/after180` matched all 180 saved BCM
  address/data pairs in #180 A, including commit bits. Storage and
  serial traffic changed in the last awake read. It cannot establish
  sleep residency or the cause of the lost connection.
  `scratch/rails180` also reproduced the 144 individual sleep and
  wake commands. The regulator wait-flag change is host-only.
- Touch kernel `be5ef98d0` is pushed. #170 passed a physical fold test.
  #171 recovered injected faults. #172 recovered from a spontaneous reset
  at unplug in 259 ms. Neither the ROM nor #159 contains that fix.
- During 1345 s unplugged on #172, Android suspended 93.70% and APSS
  slept 95.02%. Nominal charge fell 59 mAh. GCC, QDSS and all interconnect
  providers synchronized. The MC0 and SH0 sleep requests persisted at
  the peaks predicted for NPU DDR. All three firmware counts stayed zero.
- Three tests stalled before ADB. The DTB variant of #172 and
  software variant #177 changed the NPU DDR tag. #173 left that tag
  alone and combined changes to TSPP, SPMI and qcrypto. The causes
  remain unresolved. Do not retry these images, #174 or #175.
- Stock 4.14 used a separate NPU table with a zero bandwidth entry.
  Host replay reaches zero after the last power user with bw_hwmon.
  Kuu's 5.4 NPU table starts at 762 MiB/s. Its governor sets the
  floor to 7980. See the #180 result before considering any change.
- #178 and #179 confirmed Apps DRV 2 ALC at 0x2000000f. The
  stock 4.14 handoff reproduced manually on #179 cleared it. Both
  immediate and later reads returned zero. Stable before and after
  windows had 153 and 252 successful suspends with no AOSD, CXSD
  or DDR count or duration changes and the same MC0 and SH0 peaks.
  Nominal rates were 160.5 and 166.9 mA. No battery gain established.
  Both verified #179 logger directories and helpers were removed.
- #180 A recorded 223 new platform callbacks and 223 successful
  suspends. All the new callbacks requested XO zero. The driver reported
  no flush errors and 13 of 48 sleep and wake slots in use after
  provider sync. MC0 had equal wake and sleep peaks. SH0 retained a
  sleep peak of 8560. Firmware counters stayed zero. See
  `scratch/idle180/current.md` and HISTORY.md. Exclude temporary
  interfaces and the one-shot release from production builds.
- The sampler in scratch/ddr177 records resumed clients before gauge
  reads. Each isolated pack query briefly raised its own bus request.
  The SPMI model in `scratch/qdss-fuse` preceded the #181 hardware check.
- Android and the five reporting masters show substantial simultaneous
  sleep even with all three SoC counters flat. The late #172 window
  averaged 179.2 mA. See HISTORY.md for the bounds and separate
  host-only interconnect findings.
- Kuu sums nominal charge (0x0c). Microsoft's 4.14 driver selected
  remaining charge (0x10). Treat historical mA rates from charge deltas
  as estimates. Protection telemetry reached 102% while Android showed
  100%. The separate gauge tests are host-only. No charger changes.
- #176 isolates a 64-byte name limit that blocks MMCX cooling registration.
  GCC holds a separate vote. Hardware testing is pending.
- Temporary #165 completed GCC clock handoff. XO sleep votes were zero
  for 130 of 150 RPMh suspend flushes, but SoC counts remained zero.
  No idle drain improvement established. Installed boot remains #159.
  See HISTORY.md and NEXT_AGENT_POWERFIX.md. Neither experiment was flashed.
- Earlier #159 Wi-Fi comparison on December 25–26. The final two Wi-Fi-off hours
  averaged 175.2 mA at 98.91% Android suspend. The separate Wi-Fi-on
  control averaged 126.5 mA at 95.87%. See HISTORY.md for confounders.
  APSS sleep works. Whole-chip residency remains unclear. Temporary #161
  failed to boot into ADB. A manual restart restored #159.
- Kernel `5ac314f4c` (#159) commits anonymous userfaultfd charges before
  LRU insertion and PTE publication. Temporary #158 confirmed premature
  insertion. ART UFFD GC and the underflow check remain enabled.
- The vendor touch daemon attempted release without acquiring a lock in
  the traced screen cycles. Both fds opened successfully. See HISTORY.md
  for the evidence. The wake-log investigation left the vendor binary
  and wake-lock policy unchanged. The separate driver fix is in
  `be5ef98d0`.
- `kuu/builds/aosp-arm64-ab-gapps-17.0-20261225-kuu-uffd.img`
  SHA-256 `a00e6091ababd4269f3789c68a547be94e7ed6f87acdabcdf4484e7431049f3d`.
  Embedded boot SHA-256 `93286f251221df565cd7c8d2bd67f58ac266a2842c789713bbd0bfa414ab49bc`.
- Verified IMAGE_OK and all 17 fastbootd system writes on slot A. The
  installed boot and WLAN hashes matched. Previous boot saved as
  `kernel_backups/boot_54_live_android.pre_uffd.img`. Five #159 boot logs
  (four RAM boots and the installed boot) showed no LRU underflow or
  kernel warning. The later cable start after #180 was cold.
- On #159, 10 temporary and 30 installed rapid cycles ended ready with
  zero bus, logic, regulator or reset counts. Deep Doze suspended SPI and
  HID, filtered multicast, then restored multicast on exit. Forced idle
  was cleared. The vendor release message remains observable.
- 240 verified ART allocation/collection rounds across 15 processes
  (160 before install, 80 after) completed without a warning or crash.
  Three Settings launches passed. See the newer overnight results above.

## Previous snapshot (2026-12-25 18:12 PST)

- Kernel `d02d825a3` (#157) uses D2 for SPI HID sleep, flushes dual-display
  work at wake and suspend, logs wake IRQs and defaults to reboot after panic.
  See HISTORY.md for D0/D2/D3 measurements and test limitations.
- Wi-Fi `faef60c` (platform_packages_modules_Wifi/0001) filters multicast in
  deep Doze on Surface Duo, retaining locks for exit. Treble `9cf3c77`
  (device_phh_treble/0045) prevents duplicate thermal and charger processes.
- Image `kuu/builds/aosp-arm64-ab-gapps-17.0-20261225-kuu-powerfix.img`
  SHA-256 `0a8713b4a8be0a8b61fa2952d59109206bc2b30e8e9c9d797dc775e2056aba93`.
  Embedded boot SHA-256 `ec2c2e4ed4f011ad04ec68dd8ad71fce3b7c55d74a0dcba38c4080ec6dc96cc6`.
- Verified `IMAGE_OK`, flashed 17/17 system chunks via fastbootd and booted
  slot A via automatic kernel installation, preserving user data. Live boot
  and WLAN hashes matched. Download mode 0, panic timeout 5, wlan0 up,
  privileged GMS, charging, one hvdcp_opti and one thermal-engine with all
  four vendor_thermal sockets. No app crash in the crash buffer.
- All 15 rapid cycles ended ready. The 34 recorded D2 wakes averaged 6.5 ms
  with a 10 ms maximum. Bus, logic, regulator and reset counters stayed zero.
  Forced deep idle suspended SPI and HID. With two active lock owners,
  multicast was disabled in idle and restored on exit. Forced idle was cleared.
- Outstanding checks are physical input on each panel and unplugged sleep
  (see NEXT_AGENT_POWERFIX.md). The USB baseline was 88% with zero
  aosd/cxsd entries. The vendor touch daemon still logged 15 wake-lock
  release failures and the boot log contained a mem_cgroup_update_lru_size
  warning. Neither establishes the cause of the overnight failure.

## Previous snapshot (2026-12-25 ~14:28 PST)

- **Fix intermittent dead touch on unfold (`kuu-spihid.img`, kernel `0367b111e`, verified `IMAGE_OK`, flashed on `system_a` + auto-installed `boot_a`):**
  - Root cause (captured live on `900225303067` with `bus_error_count=9 (-22)`, `device_initiated_reset_count=6`): missing SPI input/output bus serialization in 5.4 `spi-hid-core.c` let `touchpen@1.0-service` feature writes interleave between two-stage async header/body reads during unfold wake, triggering corrupted frames (`0xb4b4`/`0x7676`), an unquiesced hardware reset, 6 dropped `-ENODEV` feature reports, and a silent reset where `spi_hid_refresh_device_work()` kept `/dev/hidraw0` open so the touch HAL never re-configured the digitizer.
  - Kernel `kernel_sm8150_54` `0367b111e` (`5.4.302-kuu-5.4+ #151`, `drivers/hid/spi-hid/spi-hid-core.{c,h}`):
    - Serializes `spi_hid_output()` against in-flight async input (`disable_irq` + `input_done_wait` + `enable_irq`) and locks `shid->lock` in `spi_hid_reset_work()`.
    - Quiesces IRQ and drains in-flight input/work in `spi_hid_error_handler()` (finishing reset deassertion + `irq_suspended` if suspend races `msleep(100)`), adds `spi_hid_finish_input_locked()` to close all `irq_disabled_handler` leak paths, adds `reinit_completion(&shid->output_done)` + `output_aborted`, and replaces blind `msleep(200)` in `spi_hid_ll_open()` with `ready_wait` for the real firmware handshake.
    - Recreates the `hid_device` unconditionally on runtime reset/error (disconnecting under locks, calling `hid_destroy_device()` outside `power_lock`/`shid->lock` to avoid ABBA deadlock with `hidraw` `minors_lock`), matching stock 4.14's contract with `vendor.surface.touchpen@1.0-service`.
    - Adds `SIMPLE_DEV_PM_OPS` (`.suspend`/`.resume`) to quiesce IRQ and in-flight work across SoC suspend/resume.
  - `packages/thain/services/PostureProcessor` `199fce0` / patch `packages_thain_services_PostureProcessor/0009-duo-deduplicate-hinge-angles-and-re-sync-touch-HAL-o.patch`:
    - Deduplicates `setHingeAngle()` calls (resetting cache on screen off/on and HAL death), re-syncs `touchHalCompSet(currentDisplayComposition)` and last hinge angle after `touchHalSetInteractive(true)` on `ACTION_SCREEN_ON`, and restores interactivity + composition cleanly in `serviceDied()`.
  - **Embedded 5.4 boot image:** `kuu/prebuilts/boot/5.4/boot.img` sha256 `8d9c382d1c96895ac04d990466ba060d0b3c3efecd14c74870b2741abda2f6a4` (previous saved as `kernel_backups/boot_54_live_android.pre_spihidfix.img`).
  - **Flashed & verified image (`system_a`):**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261225-kuu-spihid.img`
    sha256 `7c569c8b6e4030b5f11f9d6b6bd42f6cbfe97fabea6607c17b91774357ff96dd`
    (`IMAGE_OK`, 17/17 sparse chunks flashed via fastbootd; `rw-system.sh` auto-installed `boot_a` and booted cleanly onto `5.4.302-kuu-5.4+ #151`).
  - **Live hardware verification:**
    - Pre-stage `fastboot boot` test kernel passed 6 sleep/wake + forced-Doze cycles with `ready=ready`, `bus_error_count=0 (0)`, `logic_error_count=0 (0)`, `device_initiated_reset_count=0`.
    - End-to-end forced-reset test (temporary throwaway `test_reset` hook, removed before final commit/build) proved 238 ms stock-style HID recreate recovery: `HidrawDevice::stopInput` -> `disconnect hidraw0` -> `001C:045E:0C01.0003` -> `startInput devfd: 12, took 0 attempts` -> `OnDeviceReset` -> `HeatService::hidDeviceready` -> `LooselyCoupledDevice::hidDeviceReady ready` with zero errors/deadlocks.
    - Post-flash verification confirmed `#151` (`test_reset` absent), `wlan0` (`192.168.0.159`), privileged GMS, zero app/SystemUI/Launcher3/PostureProcessor/touchpen crashes, `Re-syncing touch display state 2 on screen on` + deduplicated hinge angles in `logcat`, and 4 more sleep/wake + forced-Doze cycles with all `spi1.0` error counters at `0`.

## Previous snapshot (2026-12-23 ~15:20 PST)

- **Fix blank/miswired Overview live-tile cards for Duo panel-tiled apps (`kuu-qaloop2.img`, verified `IMAGE_OK`, flashed on `system_a`):**
  - `Launcher3` `698fd7f` / patch `platform_packages_apps_Launcher3/0072-duo-fix-blank-miswired-Overview-live-tile-cards-for-.patch`:
    - `TaskViewSimulator.java`: detects Duo panel-sized freeform tasks (`DuoPanels.singlePanelWidth()/singlePanelHeight()`) and, at Overview (`fullScreenProgress == 0`), maps the live task surface onto the running grid task card bounds from `calculateGridTaskSize()` with snapshot-style cover scaling and top/left alignment. It crops the task layer to the card-visible region via the inverse matrix so the surface cannot bleed into card gaps/margins, and interpolates alignment/scale/crop back to the task's real panel bounds as `fullScreenProgress` returns to 1 for the app transition.
    - Root cause: `mIsFreeformTask` placed the live surface in the left/right half of the 2x2 page canvas according to the source panel (`mTaskRect.left` 417 for left vs 1421 for right) while the running task card is always in the right column `[1447,169][2366,763]`; left-panel tasks therefore rendered blank/misplaced cards.
  - **Flashed & verified image (`system_a`):**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261223-kuu-qaloop2.img`
    sha256 `8f9fe76bda1e77de3936b5b97399a403f2a31ee615720214f538a48c00d750f2`
    (`IMAGE_OK`, 17/17 sparse chunks flashed via fastbootd, booted in 51 s on `5.4.302-kuu-5.4+`; one earlier boot attempt dropped off USB at the boot logo, recovered via `qaloop1` then re-flashed the same `qaloop2` image which booted normally).
  - **Live hardware verification (`2784x1800` landscape and `1800x2784` portrait):**
    - Landscape single left-panel Kestrel focused: Overview top-right running card shows Kestrel content clipped cleanly to card (previously blank/wallpaper); right-panel task card remains correct.
    - Dual-tiled Kestrel left + KittyTune right: Overview shows both cards with live/snapshot content and zero bleed into inter-card gaps; tapping the running card returned Kestrel to its left panel `[0,0][1350,1800]`.
    - Portrait bottom-panel Kestrel focused: Overview card shows content within the card bounds with no overflow/spill, and the same crop/scale path handles the rotated card geometry.
    - No post-boot app/SystemUI/Launcher/Shell crashes during verification.

- **Tiled App Handle drag visibility + fullscreen Split placement fixes (`kuu-qaloop1.img`, verified `IMAGE_OK`, flashed on `system_a`):**
  - `frameworks/base` `fe0444e19` / patch `platform_frameworks_base/0066-duo-fix-tiled-App-Handle-drag-transparency-and-fulls.patch`:
    - `MultiDisplayTaskMover.kt`: on same-display drags (`taskInfo.displayId == displayId`, including all Surface Duo drags) use direct `DragPositioningCallbackUtility.setPositionOnDrag()` instead of moving the real task surface off-screen for a multi-display mirror that is never created on single-display Duo; releases stale drag indicators if returning from a cross-display drag. Fixes the dragged tiled app becoming transparent/invisible (only its rounded window border visible over Home) while following the finger.
    - `DesktopModeWindowDecorViewModel.moveToSplit()`: when splitting a fullscreen task on an unfolded Duo, if another freeform tiled app is present (including an app occluded/invisible behind the fullscreen task), target the opposite panel so both apps stay visible instead of stacking both freeform windows on the same panel and leaving Home on the other panel.
  - **Flashed & verified image (`system_a`):**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261223-kuu-qaloop1.img`
    sha256 `02cfe81c20099e884a16310c805fb2a7300bb2d3d18a4fdf62b3eaba7471c8b0`
    (`IMAGE_OK`, 17/17 sparse chunks flashed via fastbootd, booted in 51s on `5.4.302-kuu-5.4+`).
  - **Live hardware verification (`2784x1800`, unfolded):**
    - Contacts/Kestrel tiled drag left→right via `input draganddrop` mid-drag live screenshot shows the app's real content following the pointer and moving window (previously transparent with only rounded border); final bounds `[1434,0][2784,1800]` freeform. Dual-tiled Kestrel left + KittyTune right drag swap kept both apps side by side.
    - Dual-tiled Kestrel left + KittyTune right → KittyTune Handle Menu Fullscreen (`[0,0][2784,1800]`) → Handle Menu Split restored KittyTune right `[1434,0][2784,1800]` with Kestrel left `[0,0][1350,1800]` both visible (previously both stacked left with Home right).
    - No new app/SystemUI/Launcher/Shell crashes after boot during verification.
  - **Still observed on this image (not fixed in this cycle; next pass):** with a single left-panel tiled app focused, swiping up into Overview renders that app's live-tile card blank/transparent (right-panel focused live tile renders; dual-tiled unfocused left-panel card can be blank/reversed). Likely Launcher freeform live-tile/snapshot handling for left-panel (`left==0`) or handle-to-card target ordering.

- **Tap opposite empty panel to fling dock/QSB (`kuu-docktap.img`, verified `IMAGE_OK`, flashed on `system_a`):**
  - `Launcher3` `fdaad1d` / patch `platform_packages_apps_Launcher3/0071-duo-fling-dock-to-opposite-panel-on-empty-workspace-.patch`:
    - `Hotseat.java`: shared `animateDockToPanel(targetPanel, velocity)` commit spring/haptic path and `flingDockToPanel(targetPanel)` entry point using the same 380 stiffness / 0.85 damping spring and `GESTURE_END` haptic as a committed dock swipe.
    - `WorkspaceTouchListener.java`: a clean tap on empty workspace area of the panel opposite `mLauncher.getDuoDockPanel()` (landscape unfolded, `canSwipeDuoDockPanel()`, `NORMAL`, no floating view) triggers `Hotseat.flingDockToPanel(target)`; movement beyond touch slop, page scrolling, long-press menu, multi-touch, and non-NORMAL states cancel/ignore. Current dock panel taps, icon/widget taps, long-press options, and page swipes are unchanged.
  - **Flashed & verified image (`system_a`):**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261223-kuu-docktap.img`
    sha256 `0fcffa480ff61ed292e97b91eecdb6e6ed621863afe6ff1c5a156ac97fbde86b`
    (`IMAGE_OK`, 17/17 sparse chunks flashed via fastbootd, booted on `5.4.302-kuu-5.4+`; system Launcher APK `a35d3a43...` matches build).
  - **Live hardware verification (landscape `2784x1800`):**
    - Dock left `Hotseat 0,1484-1350,1800`; tap empty right panel `(2300,1650)` -> `Hotseat 1434,1484-2784,1800` with dock/QSB moved right.
    - Tap empty left panel `(600,1650)` -> `Hotseat 0,1484-1350,1800` moved back left; tapping current dock panel empty area does not fling.
    - Long-press on empty right panel still shows `Wallpaper & style`, `Widgets`, `Home settings` options and does not move dock; page swipe starting on right panel does not move dock; crash buffer empty.

- **Portrait multi-window checklist + 3/4-pane nested fixes (`kuu-tiledpanel18.img`, verified `IMAGE_OK`, flashed on `system_a`):**
  - `frameworks/base` `06bd0d34c` / patch `platform_frameworks_base/0065-duo-fix-portrait-app-handle-tiling-split-bubbles-and.patch`:
    - `DesktopModeVisualIndicator.java`, `VisualIndicatorViewContainer.kt`, `DesktopTasksController.kt`, `DesktopModeWindowDecorViewModel.java`: orientation-aware portrait top/bottom split and bubble regions, Duo panel coordinate mapping for app-handle drag/tiling actions, split-screen Split button falls through to nested split-select, and split-screen tasks can enter bubbles.
    - `WindowingPillView.kt`: shows the bubble button for Duo freeform/split tasks when bubbles are supported.
    - `StageCoordinator.java`: restores `setSplitsVisible(true)` and updates nested dividers when a nested-pane split-select transition finishes, so nested dividers are created after split-select hides split screen.
  - `Launcher3` `8ab8d10` / patch `platform_packages_apps_Launcher3/0070-duo-clamp-popups-to-Duo-panels-and-show-vertical-spl.patch`:
    - `ArrowPopup.java`: clamps long-press/settings popups to the containing Duo panel (`DuoPanels.halves()`/`verticalHalves()`) so they stay off the hinge in landscape and portrait.
    - `DuoPanels.java`, `SplitSelectStateController.java`, `Launcher.java`, `WorkspaceStateTransitionAnimation.java`: add vertical top/bottom slot constants and shift the two-panel portrait home content up into the open top panel when split-select starts from the bottom pane; `WorkspaceStateTransitionAnimation` subtracts the split-select offset from workspace/hotseat/page-indicator `VIEW_TRANSLATE_Y` so state animations do not wipe it.
  - **Flashed & verified image (`system_a`):**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261222-kuu-tiledpanel18.img`
    sha256 `cdf6bff2a450296324ce5eec35f52c8a8ebeafab387156237c1caae5639f376a`
    (`IMAGE_OK`, 17/17 sparse chunks flashed via fastbootd; booted on `5.4.302-kuu-5.4+`).
  - **Live hardware verification on `tiledpanel18` (`1800x2784`, `user_rotation=1`, `accelerometer_rotation=0`, `duo.multisplit=1`; system Launcher APK `dd4a97f2...` matches build):**
    - Bottom-pane split-select: 2-pane vertical split Firefox `[0,0][1800,1358]` / Spotify `[0,1426][1800,2784]`; Spotify Handle Menu → Split Screen shows the app grid/search/dock shifted into the top panel (`TwoPane [120,97][361,480]`, `OpenCode [384,529][625,912]`) instead of the widgets; selecting ConnectBot created bottom row Spotify `[0,1426][866,2784]` + ConnectBot `[934,1426][1800,2784]` with `Duo nested divider` at `x866..934,y1426..2784` and `setSplitsVisible: visible=true`.
    - Nested divider drag: bottom divider dragged to `x620..688` (Spotify `[0,1426][620,2784]`, ConnectBot `[688,1426][1800,2784]`); `wm shell splitscreen moveToDuoPane 233 0 0` produced 4 panes (Firefox `[0,0][866,1358]`, Kestrel `[934,0][1800,1358]`, Spotify `[0,1426][620,2784]`, ConnectBot `[688,1426][1800,2784]`) with both nested dividers (`x866..934` top, `x620..688` bottom); dragging top divider moved it to `x1154..1222` (Kestrel `[1222,0][1800,1358]`). Drag-to-edge collapse verified earlier in the same series.
    - Earlier on the same feature build: portrait fullscreen App Handle drag to bottom edge (`SkRegion((0,0,1800,280))` / `SkRegion((0,2504,1800,2784))`, freeform `[0,1434][1800,2784]`); ArrowPopup clamp kept landscape popups left/right of the hinge (`x547..730` / `1536+`) and portrait popups top/bottom (`y529..869` / `y1576..1916`); bubble from freeform Kestrel and split-screen ConnectBot converted to bubbles (`ConvertToBubble`, task in `Bubbles` root).
    - Crash buffer empty after final tests; device restored to Home, `user_rotation=0`, `accelerometer_rotation=1`, screen stay-awake off.

- **Preserve tiled freeform bounds when launching a Duo tiled app from Overview (`kuu-tiledpanel17.img`, verified `IMAGE_OK`, superseded by `tiledpanel18.img`):**
  - `Launcher3` `8c60e3d` / patch `platform_packages_apps_Launcher3/0069-duo-preserve-tiled-freeform-bounds-when-launching-fr.patch`:
    - `TaskView.kt`: `applyTaskLaunchWindowingMode()` keeps Duo dual-panel freeform tasks in their existing panel bounds (`WINDOWING_MODE_FREEFORM` + `launchBounds`) for both `launchAsStaticTile()` and `launchWithoutAnimation()`; non-Duo/non-freeform tasks keep `WINDOWING_MODE_FULLSCREEN`. Fixes tapping the unfocused tiled app from a settled/static Overview (e.g. Kestrel left) promoting it to fullscreen and losing the two-panel layout.
  - **Flashed & verified image (`system_a`):**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261222-kuu-tiledpanel17.img`
    sha256 `5918b0fb70f3fab29893168b522c1d1d51397f15f3560b9d33528ad4ce39f8ee`
    (`IMAGE_OK`, 17/17 sparse chunks flashed via fastbootd, booted in ~44s).
  - **Live hardware verification on `tiledpanel17`:**
    - Static Overview return (Kestrel card from settled Overview after 5s, log `launchAsStaticTile`): task stayed freeform `[0,0][1350,1800]` with zero `FullscreenTaskListener` migration and smooth card-to-panel animation (previously forced fullscreen `[0,0][2784,1800]`); Home dock visible opposite.
    - Live-tile Overview return (KittyTune card) still keeps both tiled apps visible (`[0,0][1350,1800]` + `[1434,0][2784,1800]`); tapping a fullscreen Spotify card from Overview still returns fullscreen `[0,0][2784,1800]`.
    - Regression: cold KittyTune launch from right dock while Kestrel tiled Left still produces `OPEN` freeform `[1434,0][2784,1800]`; all 149 frames kept left panel max near-`#E6ECE3` 0.8%, mean brightness 27.5–28.6 (zero bleed).

- **Hinge-aware power menu, freeform open-crop flicker fix, smooth Recents return, fold-to-surviving-panel, and official `duo-record.sh` tool (`kuu-tiledpanel16.img`, verified `IMAGE_OK`, superseded by `tiledpanel17.img`):**
  - `frameworks/base` `407ae9043` / patch `platform_frameworks_base/0064-duo-hinge-aware-power-menu-freeform-open-crop-flicke.patch`:
    - `GlobalActionsDialogLite.java`: centers `global_actions_view` on the **right panel** in landscape two-panel (next to the power button) and on the **top panel** in portrait two-panel (matching the volume slider), resetting to full center when folded.
    - `DefaultTransitionHandler.java` + `Transitions.java`: disables full-display `overview_background` when a transition involves a freeform task, and sets `setWindowCrop()` to `endAbsBounds` at `setupStartState()` for `TRANSIT_OPEN` freeform tasks so an uncropped task `SOLID_COLOR` layer never bleeds across the opposite panel during cold app launches.
    - `StageCoordinator.java` + `DisplayContent.java`: on fold to `MODE_SINGLE`, reads `duo_display_composition` (`0` = left, `1` = right) and keeps **only** the surviving panel's app fullscreen on top (exiting split screen cleanly instead of stacking vertically, and moving the surviving tiled freeform task to front).
  - `Launcher3` `6e1ece7` / patch `platform_packages_apps_Launcher3/0068-duo-smooth-Overview-to-app-return-animation-for-tile.patch`:
    - `TaskViewSimulator.addOverviewToAppAnim()`: clears `mPivotOverride`, locks `carouselScale = 1f`, and animates `recentsViewScroll` and `taskGridTranslationX/Y` smoothly back to `0f` for tiled freeform tasks to eliminate left-shift overshoot/snap when returning from Overview.
  - `packages/thain/services/PostureProcessor` `41d2864` / patch `packages_thain_services_PostureProcessor/0008-duo-publish-duo_display_composition-before-display-r.patch`:
    - `PostureProcessorService.kt`: publishes `Settings.Global.duo_display_composition` (`0`/`1`/`2`) *before* `setForcedDisplaySize` / `clearForcedDisplaySize` so WM & Shell always read the exact surviving panel during fold resize.
  - **Official bug-repro recorder (`kuu/tools/duo-record.sh`):** sanitized script (auto-detects wired USB or wireless Surface Duo via `adb devices -l`, `DUO_ID`/`LIM` overrides, `trap` cleanup for `show_touches`, aspect-preserving half-scale `ffmpeg` transcode); documented in `docs/agent/PROMPT.md` §6.
  - **Flashed & verified image (`system_a`):**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261222-kuu-tiledpanel16.img`
    sha256 `846e4490d29dcfc6901b5775a5e6120906f9e8710a8fbe4e1cbfd862637fbe57`
    (`IMAGE_OK`, booted in 52s).
  - **Verification status & next-agent handoff:**
    - **Verified live on hardware:** hinge-aware power menu (dead-center on right panel in landscape), fold-to-surviving-panel (`duo_display_composition=0` keeps Left app fullscreen on top even when Right app was focused), and `kuu/tools/duo-record.sh`.
    - **Completed live re-check on `tiledpanel16` (2026-12-22 ~17:02 PST, `duo-record.sh`, no code/image changes needed):**
      - (a) Cold-launching KittyTune from the open right-panel dock while Kestrel was tiled Left produced transition `#37 type=OPEN` freeform `[1434,0][2784,1800]`; all 178 recorded frames kept the Left panel stable (~0.8% near `#E6ECE3`, mean brightness 27.6, zero full-panel bleed/flicker).
      - (b) Swiping up into settled Overview from dual-tiled Kestrel Left + KittyTune Right and tapping each app card animated smoothly card-to-app with zero left-shift overshoot/snap; KittyTune live-tile return kept `[1434,0][2784,1800]` (Kestrel static-tile return opens fullscreen as stock Launcher does). Recorded clips: `tiledpanel16-overview-entry-dual-tiled.mp4`, `tiledpanel16-overview-return-kestrel.mp4`, `tiledpanel16-overview-return-kittytune.mp4`.
      - (c) Portrait two-panel `1800x2784` power menu (`GlobalActionsDialogLite`) bounds `[636,357][1164,993]`, dead-center at `(900,675)` entirely inside the top panel `[0,0][1800,1350]` and clear of the horizontal hinge `[0,1350][1800,1434]`; landscape rotation/power-button settings restored afterward.

- **Zero-redraw drag-to-split + dual-panel Recents animation & snapshots (`kuu-tiledpanel14.img`, verified `IMAGE_OK`, superseded by `tiledpanel16.img`):**
  - `frameworks/base` `2b3da0cc3` / patch `platform_frameworks_base/0063-duo-eliminate-drag-to-split-Home-flash-and-snapshot-.patch`:
    - `DragToDesktopTransitionHandler.kt`: merges Duo panel-snap `WindowContainerTransaction`s directly into the active drag transition via `TRANSIT_DESKTOP_MODE_END_DRAG_TO_DESKTOP` (instead of finishing the start transition first and starting a second `TRANSIT_TO_FRONT`), and keeps `homeLeash` visible on finish in `SpringDragToDesktopTransitionHandler.setupEndDragToDesktop()` on Surface Duo. Eliminates the ~0.5s Home flash / app hide / redraw on drag-to-split drop.
    - `RecentsTransitionHandler.java`: captures snapshots (`takeTaskSnapshot`) for all simultaneously visible freeform pausing tasks before `onAnimationStart()` so non-focused tiled panel apps never render as blank grey cards in Overview.
  - `Launcher3` `4f1d4cb` / patch `platform_packages_apps_Launcher3/0067-duo-animate-both-tiled-freeform-panels-cleanly-in-Re.patch`:
    - `RemoteTargetGluer.java`: isolates each closing `WINDOWING_MODE_FREEFORM` task into its own `RemoteTargetHandle` (excluding sibling tasks) so two side-by-side tiled apps animate cleanly without overwriting each other's leashes.
    - `TaskViewSimulator.java` + `AbsSwipeUpHandler.java`: applies proportional sub-screen freeform bounds math (`mIsFreeformTask`) and re-initializes transition endpoints (`initTransitionEndpoints(mDp)` with `carouselScale = 1f`) after `assignTargetsForSplitScreen()` so both tiled apps shrink side-by-side in sync without 2x zoom/stretching.
  - **Flashed & verified image (`system_a`):**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261222-kuu-tiledpanel14.img`
    sha256 `4db70384c42e76031aa522066e852b7cb94ea48726809c3b8fdab7a552941980`
    (`IMAGE_OK`).
  - **Live hardware verified (zero Java/SystemUI/Launcher3 crashes; 29+ min uptime with zero spontaneous reboots on SSR `RELATED` + `fps_hal` fix):**
    - Dragging spanned Kestrel App Handle to Left edge spring-animates straight into `[0,0][1350,1800]` with zero Home flash and Home remaining live on the Right panel.
    - Swiping up for Recents with KittyTune Left + Kestrel Right smoothly animates both apps side-by-side in sync with zero 2x zoom/stretching and crisp thumbnails for both apps.

- **Subsystem SSR `RELATED` + unbound `vendor.fps_hal` crash-loop fix (`kuu-tiledpanel12.img`, verified `IMAGE_OK`, superseded by `tiledpanel14.img`):**
  - `device/phh/treble` `b48e50f` / patch `device_phh_treble/0044-duo-set-modem-adsp-cdsp-venus-SSR-to-RELATED-and-sto.patch`:
    - `phh-on-data.sh`: sets `restart_level=RELATED` for `slpi`, `modem`, `adsp`, `cdsp`, and `venus` so transient subsystem faults restart the subsystem instead of triggering a hard `PS_HOLD` SoC reset.
    - Stops `vendor.fps_hal` at boot when `/sys/devices/platform/soc/soc:fpc1020/driver` is not bound, eliminating the 5-second `fpc_hal_open` crash loop that hammered QSEECOM (`fpctzrel` load/unload) and `flags_health_check UPDATABLE_CRASHING`.
  - **Flashed & verified image (`system_a`):**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261222-kuu-tiledpanel12.img`
    sha256 `c3446dc384a7d3a2b356737fb6996ae8ee7633940a8ba182ba43f772f68cc839`
    (`IMAGE_OK`).

- **Fluidity & QoL polish: 1-panel sub-page Launcher scroll, instant dock glide on drag, popup auto-split fix, unified deep-link tiling (`kuu-tiledpanel11.img`, verified `IMAGE_OK`, superseded by `tiledpanel12.img`):**
  - `Launcher3` `f1a7926` / `7e78291` / `dc4aa33` (patches `0064`–`0066`):
    - `Workspace.getPagesPerChild()` + `getPageScrollOffset()` + `PagedView.getPageScrollStep()`: exposes each 2784 px two-panel `CellLayout` as two 1-panel swipe stops (`0 px` / `1434 px`) whenever one panel is occupied by a live tiled app so scrolling the visible Launcher panel steps 1 page at a time (`0 -> 1 -> 2`), and cleanly restores 2-panel scrolling on empty Home.
    - `QuickstepLauncher`: registers an `IRecentTasksListener` via `SystemUiProxy` so dragging a single tiled app Left <-> Right glides the dock, search bar, and 1-panel scroll stops to the open panel instantaneously with zero tap needed.
  - `frameworks/base` `620d444f9` / `48b02920b` (patches `0061`–`0062`):
    - `StageCoordinator.isDuoAutoSplitEligibleTask()`: excludes translucent/transparent/non-resizeable activities and system dialog packages (`permissioncontroller`, `intentresolver`, `packageinstaller`, `com.android.systemui`, `android`) so popups like "Allow notifications" or Share/Resolver sheets float cleanly over spanned apps instead of auto-splitting them.
    - `StageCoordinator.tryEnterDuoSplitOnExternalLaunch()`: unifies deep-link auto-split with Duo's live panel-tiled freeform architecture (`[0,0][1350,1800]` + `[1434,0][2784,1800]`).
  - **Flashed & verified image (`system_a`):**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261222-kuu-tiledpanel11.img`
    sha256 `e7beca4e3f16ff5834e42c43f6b9f9370b7e12649f6677499efc2c9e7fd65b47`
    (`IMAGE_OK`).
  - **Live hardware verified (zero Java/SystemUI/Launcher3 crashes, zero `FreeformFallbackTransitionObserver` errors):**
    instant zero-lag dock glide on Left->Right drag (`1434..2784` -> `0..1350`), pixel-perfect 1-page Launcher scrolling with dock visible, translucent system `ResolverActivity` popup floating cleanly over spanned Kestrel without splitting.

- **Ship-ready tiled-panel multi-window + portrait rotation remapping + atomic dual-app swap (`kuu-tiledpanel9.img`, verified `IMAGE_OK`, superseded by `tiledpanel11.img`):**
  - `frameworks/base` `51ce986f5` / patch `platform_frameworks_base/0060-duo-remap-tiled-panels-on-rotation-atomic-dual-app-s.patch`:
    - `DisplayContent.onResize()`: remaps Duo tiled freeform panel bounds cleanly across landscape (`[0,0][1350,1800]` / `[1434,0][2784,1800]`) <-> portrait (`[0,0][1800,1350]` / `[0,1434][1800,2784]`) rotation so rotated tiled apps never cross the horizontal hinge or grow a desktop header bar.
    - `DesktopModeWindowDecorViewModel.moveToSplit()` + `DesktopTasksController.onDragPositioningEnd()`: atomically swaps both apps Left <-> Right when moving/dragging a tiled app onto a panel occupied by another live tiled app.
    - `FreeformFallbackTransitionObserver.kt`: skips Duo panel-tiled freeform tasks so Shell never attempts `DesksController.createDeskSuspending()` on focus/launch transitions.
  - `Launcher3` `817a8ea` / patch `platform_packages_apps_Launcher3/0063-duo-support-portrait-two-panel-open-slot-detection-l.patch`:
    - `QuickstepLauncher`: extends live open-panel detection and tiled-panel launch to portrait (`1800x2784`) vertical halves (`DuoPanels.verticalHalves`).
  - **Flashed & verified image (`system_a`):**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261222-kuu-tiledpanel9.img`
    sha256 `067e0698a42da0e911f2e3941c1d75c263ccf41a63efd06fae74703d08287a31`
    (`IMAGE_OK`).
  - **Live hardware matrix verified (M1–M8, zero Java/SystemUI/Launcher3 crashes, zero `FreeformFallbackTransitionObserver` errors):**
    spanned->tile Left, tap already-open app on Right dock (dock stays visible), dual tiled apps, atomic swap via Handle Menu Split button, atomic swap via App Handle drag, landscape->portrait->landscape rotation of dual tiled apps, Handle Menu Fullscreen span, and folded `1350x1800` auto-fullscreen + fresh folded launch.

- **Ship-ready tiled-panel multi-window + dock persistence + HandleMenu tiling (`kuu-tiledpanel8.img`, verified `IMAGE_OK`, superseded by `tiledpanel9.img`):**
  - `Launcher3` `9e70778` / patch `platform_packages_apps_Launcher3/0062-duo-keep-dock-anchored-when-tapping-already-open-til.patch`:
    - `QuickstepLauncher.updateDuoLivePanelDockAnchor()` stops scanning at `ACTIVITY_TYPE_HOME` so previously-tiled apps behind Home never hide the dock.
    - Tiled-panel launches skip `QuickstepLaunch`'s fullscreen fade-out remote transition and tapping an already-open tiled app keeps it on its current panel so the open-panel dock stays visible.
  - `frameworks/base` `25140408a` / patch `platform_frameworks_base/0059-duo-wire-HandleMenu-Fullscreen-Split-buttons-directl.patch`:
    - `DesktopModeWindowDecorViewModel.moveToFullscreen()` directly spans Duo tiled freeform apps to `WINDOWING_MODE_FULLSCREEN`.
    - `DesktopModeWindowDecorViewModel.moveToSplit()` tiles spanned apps directly into a live Duo panel (or swaps already-tiled apps to the opposite panel) instead of entering legacy AOSP `SplitSelect`.
  - **Flashed & verified image (`system_a`):**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261222-kuu-tiledpanel8.img`
    sha256 `fb018267b72d0faddef24eb14d81161449e99e0ec0cada892ab216b372a89fd5`
    (`IMAGE_OK`).

- **Ship-ready tiled-panel multi-window + App Handle re-drag + single-screen fullscreen lock (`kuu-tiledpanel7.img`, verified `IMAGE_OK`, superseded by `tiledpanel8.img`):**
  - `frameworks/base` `5ddc0568a` / patch `platform_frameworks_base/0058-duo-fix-HandleMenuAnimator-NPE-and-suppress-onClick-.patch`:
    - `HandleMenuAnimator.kt`: falls back to `setupHandleAnimator()` when `R.id.open_menu_button` is absent so tapping the App Handle on a Duo tiled freeform panel opens HandleMenu cleanly with zero NPE.
    - `DesktopModeTouchEventListener.java`: consumes `ACTION_UP` after dragging `R.id.caption_handle` so releasing a drag never triggers `onClick`.
  - Includes all fixes from `tiledpanel6` (`frameworks/base` `0055`–`0057`, `Launcher3` `0059`–`0061`): App Handle re-dragging across Left/Right/Fullscreen, `ActivityOptionsWrapper` + `DisplayContent.onResize` + `TaskLaunchParamsModifier` folded single-screen fullscreen lock, and persistent bottom gesture nav bar over Home.
  - **Flashed & verified image (`system_a`):**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261222-kuu-tiledpanel7.img`
    sha256 `16797df24d19c22eb7210ebd9e3fc5d19ddd2a2ed2b26233a864d38a5eb6ac88`
    (`IMAGE_OK`).
  - **Live hardware verification passed (zero Java/SystemUI/Launcher3 crashes):**
    1. Spanned launch -> drag App Handle to Left Panel (`[0,0][1350,1800]`, App Handle only, bottom nav bar visible, single-panel Trebuchet anchored on Right).
    2. Tap tiled App Handle -> Handle Menu opens cleanly with zero crash.
    3. Re-drag tiled App Handle Left -> Right (`[1434,0][2784,1800]`) -> Center (`mode=fullscreen [0,0][2784,1800]`).
    4. Dual tiled apps simultaneously (Kestrel Left `[0,0][1350,1800]` + Firefox Right `[1434,0][2784,1800]`), both with App Handles and edge-to-edge status bar.
    5. Folded single-screen (`1350x1800`): active tiled apps auto-reset to fullscreen and fresh launches from Trebuchet open `mode=fullscreen [0,0][1350,1800]`.

- **Tiled-panel App Handle re-drag + single-screen fullscreen lock + nav bar polish (`kuu-tiledpanel6.img`, verified `IMAGE_OK`, superseded by `tiledpanel7.img`):**
  - `frameworks/base` `6b8f030c4` / patch `platform_frameworks_base/0055-duo-allow-re-dragging-tiled-panel-apps-via-App-Handl.patch`:
    - `DesktopModeTouchEventListener`: routes Duo panel-tiled freeform `R.id.caption_handle` drags through AOSP's native freeform drag handler (while keeping taps opening the Handle Menu).
    - `DefaultWindowDecoration`: disables desktop edge-resize interception on Duo panel-tiled windows.
    - `DesktopModeVisualIndicator` + `DesktopTasksController`: wires `FROM_FREEFORM` drop zones on unfolded Duo so dragging a tiled app's App Handle snaps cleanly to Left panel, Right panel, or center/top (`WINDOWING_MODE_FULLSCREEN` spanned).
  - `frameworks/base` `ce57566be` / patch `platform_frameworks_base/0056-duo-enforce-fullscreen-for-standard-tasks-when-folde.patch`:
    - `DisplayContent.onResize()`: resets any open standard `WINDOWING_MODE_FREEFORM` tasks to `WINDOWING_MODE_FULLSCREEN` when folding to single-panel mode (`MODE_SINGLE`).
    - `TaskLaunchParamsModifier`: forces `WINDOWING_MODE_FULLSCREEN` + empty bounds for all non-PiP standard launches when folded (`MODE_SINGLE`), covering Launcher3, Recents, notifications, and in-app launches.
  - `frameworks/base` `8a8fa9a4b` / patch `platform_frameworks_base/0057-duo-snap-leash-cleanly-when-dropping-tiled-app-back-.patch`:
    - Resets task surface leash position directly when a tiled app is dragged and dropped back onto its own panel.
  - `Launcher3` `000ce75` / `871ef8e` / `7529361` (patches `0059`–`0061`):
    - `0059`: Keeps stashed gesture nav pill visible when a Duo tiled panel app is live over Home (`TaskbarLauncherStateController`) and passes `WINDOWING_MODE_FULLSCREEN` when folded (`QuickstepLauncher`).
    - `0060`: Fixes `ActivityOptionsWrapper.toBundle()` clobbering explicit launch windowing modes with legacy `WINDOWING_MODE_FREEFORM` `Rect(50, 120, 1294, 1710)` on folded `1350x1800 @ 320dpi` (`sw675dp` / `isLargeScreen=true`) screens.
    - `0061`: Clears `mDuoLivePanelAppVisible` when folding to single-panel mode.
  - **Staged image (ready to flash):**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261222-kuu-tiledpanel6.img`
    sha256 `9ee2fa4031d39c949da324cf560fb5bdce417fbbeda7f1c0603c2d2b386c92fd`
    (`IMAGE_OK`).
  - **Currently flashed on Duo (`system_a`):** `kuu-tiledpanel5.img` (`IMAGE_OK`, flashed `17/17 OKAY`); after `fastboot reboot`, the Duo hit the first-plug-after-reboot USB enumeration bug and needs a physical USB replug to flash `tiledpanel6.img` and run live hardware verification.

- **Open-panel refresh before launch + persistent nav bar state (`Launcher3` `fedd0c2`, patch `0058`, installed live via ADB):**
  - `Launcher3` `fedd0c2` / patch `platform_packages_apps_Launcher3/0058-Duo-refresh-open-panel-before-launch-and-persist-nav.patch`:
    - `QuickstepLauncher`: refreshes `updateDuoLivePanelDockAnchor()`
      synchronously inside `getActivityLaunchOptions()` (checking `isVisible ||
      isVisibleRequested`) and schedules a 150 ms post-transition sync so tapping
      a second app on single-panel Trebuchet reliably launches it into the open
      tiled panel instead of taking over both screens.
    - `TaskbarLauncherStateController` + `LauncherTaskbarUIController`: persists
      `mDuoLivePanelAppVisible` inside `TaskbarLauncherStateController` so
      Launcher state updates don't overwrite `FLAG_IN_APP_WITH_HOME_BEHIND_DESKTOP`.
  - Installed live over wireless ADB (`Launcher3QuickStep.apk`); remember to
    `pm uninstall-system-updates com.android.launcher3` on next `system.img` flash.

- **Edge-to-edge status bar fill + persistent nav bar on tiled panels (`kuu-tiledpanel4.img`, verified `IMAGE_OK`, dirty-flashing to `system_a`):**
  - `frameworks/base` `9de526c0f` / patch `platform_frameworks_base/0054-Duo-let-tiled-freeform-panels-fill-the-status-bar-ed.patch`:
    - `Task.computeFreeformBounds()`: skips `stableBounds` intersection and
      48 px `offsetTop` for exact unfolded Duo panel rects, and
      `DragToDesktopTransitionHandler.duoPanelBoundsForSplit()` restores full
      `[0,0,1350,1800]` / `[1434,0,2784,1800]` bounds so tiled panel apps fill
      cleanly behind the status bar edge-to-edge with zero bottom clip.
  - `Launcher3` `852c150` / patch `platform_packages_apps_Launcher3/0057-Duo-keep-navigation-bar-visible-while-a-tiled-panel-.patch`:
    `QuickstepLauncher` -> `TaskbarInteractor` -> `LauncherTaskbarUIController`
    sets `FLAG_IN_APP_WITH_HOME_BEHIND_DESKTOP` on `TaskbarStashController`
    while any live tiled panel app is open over Home so the bottom gesture nav
    bar stays visible.
  - **Staged & flashed image:**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-tiledpanel4.img`
    sha256 `7fe887d0e94f5eb5712dcfb5b96f37904a89c2cb09d3e4f2f77690f3d1b28847`
    (`IMAGE_OK`).

- **Sync-draw App Handle fix + zero bottom clip on tiled freeform panels (`kuu-tiledpanel3.img`, verified `IMAGE_OK`, dirty-flashing to `system_a`):**
  - `frameworks/base` `574a8142a` / patch `platform_frameworks_base/0053-Duo-fix-sync-draw-App-Handle-crash-and-bottom-clip-o.patch`:
    - `DefaultWindowDecoration.kt`: sets `asyncViewHost = !applyStartTransactionOnDraw && (isAppHandle || isFullscreenHeader)`
      so freeform panel tasks using `APP_HANDLE` with sync draw tx never throw
      `IllegalArgumentException: Cannot use sync draw tx with async relayout`.
    - `DragToDesktopTransitionHandler.kt`: clamps tiled panel `top` to
      `maxOf(chosen[1], stable.top)` while keeping `bottom = chosen[3]` (`1800`)
      so the bottom navigation pill is never clipped by 48 px.
  - **Staged & flashed image:**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-tiledpanel3.img`
    sha256 `a6856e54bfe139b05d910e75784514eb7355adae221e272c3fd5a6495dec268c`
    (`IMAGE_OK`).

- **Edge-to-edge tiled panel bounds + App Handle matching + empty-Home fullscreen reset (`kuu-tiledpanel2.img`, verified `IMAGE_OK`, dirty-flashing to `system_a`):**
  - `frameworks/base` `f603122a9` / patch `platform_frameworks_base/0052-Duo-preserve-edge-to-edge-tiled-panel-bounds-and-mat.patch`:
    - `LaunchParamsUtil.adjustBoundsToFitInDisplayArea()`: skips the 48 px
      status-bar top shift for exact unfolded Duo panel rects so tiled panels
      sit edge-to-edge `[0,0,1350,1800]` / `[1434,0,2784,1800]` without clipping
      48 px off the bottom.
    - `DefaultWindowDecoration` + `DesktopModeWindowDecoration`: relaxes
      `isDuoPanelTiledFreeform()` to match by panel width/edges + height
      tolerance so the desktop header bar is reliably replaced by `APP_HANDLE`.
  - `Launcher3` `a0aad02` / patch `platform_packages_apps_Launcher3/0056-Duo-launch-apps-fullscreen-spanned-when-both-panels-.patch`:
    passes `WINDOWING_MODE_FULLSCREEN` when launching from an empty Home on an
    unfolded Duo so previously tiled apps cleanly reopen spanned fullscreen.
  - **Staged & flashed image:**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-tiledpanel2.img`
    sha256 `719d34b31dcdccdf06a1b61a2e5763c47ab857d11a89c6737dc9939f86ec8b11`
    (`IMAGE_OK`).

- **Native tiled freeform panels with App Handle instead of header bar (`kuu-tiledpanel.img`, verified `IMAGE_OK` & staged pending USB flash):**
  - `frameworks/base` `d94ea4523` / patch `platform_frameworks_base/0051-Duo-snap-handle-dragged-apps-to-tiled-freeform-panel.patch`:
    - Reverts `DuoDisplayAreaPolicyProvider.panelsEnabled()` back to opt-in
      (restoring 100% native AOSP 17 `DefaultTaskDisplayArea` transitions for
      Recents, re-drags, split-screen, and hinge-drop, with zero widget-over-app
      overlap) and enables `mSupportsFreeformWindowManagement` on Surface Duo
      (`ActivityTaskManagerService` + `WindowManagerService`) while keeping
      normal launches spanned fullscreen.
    - `DragToDesktopTransitionHandler`: on `CANCEL_SPLIT_LEFT`/`CANCEL_SPLIT_RIGHT`
      on an unfolded Duo, snaps the dragged app directly into `WINDOWING_MODE_FREEFORM`
      at exact `DuoPanelGeometry` panel bounds (`[0,0,1350,1800]` /
      `[1434,0,2784,1800]` or vertical halves).
    - `DefaultWindowDecoration` + `DesktopModeWindowDecoration` +
      `DesktopModeWindowDecorViewModel`: intelligently replaces `APP_HEADER`
      with `APP_HANDLE` for freeform tasks matching an unfolded Duo panel rect
      (zero header bar, zero top inset stolen, App Handle input layer kept alive).
  - `Launcher3` `9bf01ce` / patch `platform_packages_apps_Launcher3/0055-Duo-launch-second-app-into-open-tiled-panel-from-sin.patch`:
    when one panel holds a live tiled app, `QuickstepLauncher` launches any app
    tapped on single-panel Trebuchet directly into `WINDOWING_MODE_FREEFORM`
    with the open panel's exact bounds.
  - **Staged image:**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-tiledpanel.img`
    sha256 `5a79ee4cfee5f737a830b035f3d05129706c0dba26f32a73960a2f4e6ca74e66`
    (`IMAGE_OK`, ready for USB dirty-flash).

- **No fullscreen drag flash + transient-drag panel minimize fix (`kuu-livepanel3.img`, verified `IMAGE_OK`, dirty-flashing to `system_a`):**
  - `frameworks/base` `eacf26a48` / patch `platform_frameworks_base/0050-Duo-avoid-fullscreen-drop-zone-flash-and-skip-panel-.patch`:
    - `DesktopModeVisualIndicator`: changes `initSmallTabletRegionsFromFullscreen`
      default fallback from `TO_FULLSCREEN_INDICATOR` to `NO_INDICATOR` so
      grabbing an app handle doesn't flash a full-screen overlay before entering
      the left/right split drop zone.
    - `DuoDisplayAreaPolicyProvider.minimizeFocusedPanel()`: skips minimizing
      the focused panel during transient/custom shell transitions
      (`hasTransientLaunch` / `isTransientHide` / `TRANSIT_FIRST_CUSTOM`) so
      re-dragging a live panel app's handle no longer force-hides it mid-drag.
  - **Staged & flashed image:**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-livepanel3.img`
    sha256 `baff4ab58807b05e2ee374e2b69eb7b48c84f6accf41596be97a4b15f6e74022`
    (`IMAGE_OK`).

- **Drop-zone glow z-order + live panel drag transition fixes (`kuu-livepanel2.img`, verified `IMAGE_OK`, dirty-flashing to `system_a`):**
  - `frameworks/base` `75a85dacc` / patch `platform_frameworks_base/0049-Duo-fix-drop-zone-glow-z-order-and-live-panel-drag-t.patch`:
    - `VisualIndicatorViewContainer` + `DesktopModeVisualIndicator` + `DragToDesktopTransitionHandler`:
      places `indicatorLeash` directly below `draggedTaskChange.leash` (`setRelativeLayer(..., -1)`)
      after reparenting onto `transitionRoot.leash`, so the rounded Material You
      drop-zone glow renders above Home/Wallpaper instead of at layer `0` behind Home.
    - `DragToDesktopTransitionHandler`: applies `startTransitionFinishTransaction`
      and finishes the transient drag transition before starting `TRANSIT_TO_FRONT`
      into the panel TDA, and preserves the panel's `(left, top)` surface position
      when re-dragging a task already inside `Panel0Tasks`/`Panel1Tasks`.
    - `DesktopModeWindowDecorViewModel`: keeps the app handle's status-bar input
      layer alive after a live Duo panel drop instead of disposing it.
  - **Staged & flashed image:**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-livepanel2.img`
    sha256 `6929b0eb43555c9f4c9e014f336904522a950516c2e07e159422e8713aca650b`
    (`IMAGE_OK`).

- **Live per-panel handle drag + open-panel routing + single-panel Trebuchet (`kuu-livepanel.img`, verified `IMAGE_OK`, dirty-flashed to `system_a`):**
  - `frameworks/base` `7c7c36253` / patch `platform_frameworks_base/0048-Duo-reparent-dragged-apps-live-into-per-panel-TaskDi.patch`:
    re-enables `DuoDisplayAreaPolicyProvider` (`Panel0Tasks`/`Panel1Tasks`) by
    default on Duo while preserving spanned fullscreen launches when both panels
    are empty; routes Home launches to the opposite open panel when exactly one
    panel holds a live app (`LaunchParamsUtil` -> `openPanelForLaunch`);
    registers `FEATURE_DUO_PANEL_0_TASKS` / `FEATURE_DUO_PANEL_1_TASKS` in
    `RootTaskDisplayAreaOrganizer` (`getDuoPanelTaskDisplayAreaToken`); and in
    `DragToDesktopTransitionHandler`, reparents handle-dragged apps directly
    into the target panel's `TaskDisplayArea` on `CANCEL_SPLIT_LEFT` /
    `CANCEL_SPLIT_RIGHT` so the app stays **live & interactive immediately**
    (instead of hiding behind the static logosplash `FloatingTaskView`) while
    preserving the `DesktopModeVisualIndicator` drop-zone glow.
  - `Launcher3` `571b173` / patch `platform_packages_apps_Launcher3/0054-Duo-anchor-single-panel-dock-to-open-panel-when-live.patch`:
    `QuickstepLauncher` listens to `TaskStackChangeListeners` and anchors the
    single-panel dock & search bar to the open panel whenever a live app
    occupies exactly one Duo panel.
  - **Staged & flashed image:**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-livepanel.img`
    sha256 `7a51d7f0ec2e4a83f25af4eef93b57233becd330c0f0c9836f1b478895ce8364`
    (`IMAGE_OK`; dirty-flashed via `fastbootd`, 17 sparse chunks, 133.8 s).

- **Split-select instructions toast visibility lock (`kuu-splitfill2.img`, verified `IMAGE_OK` & staged; `Launcher3QuickStep.apk` installed live via wireless ADB):**
  - `Launcher3` `46ef517` / patch `platform_packages_apps_Launcher3/0053-Duo-keep-split-select-instructions-toast-hidden-acro.patch`:
    overrides `SplitInstructionsView.setVisibility(int)` to enforce `GONE` when
    `mHiddenOnDuo` is set (spanned Duo horizontal/vertical halves), blocking
    `PendingAnimation.setViewAlpha` / `AlphaUpdateListener` from flipping the
    toast back to `VISIBLE` during the split-select fade-in animation.
  - **Staged image (includes all patches through Launcher3 `0053` + PostureProcessor `0007`):**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-splitfill2.img`
    sha256 `e6adf2fc3024e7566a0833d3f92debe5bb36d148fcc76789fad697b91c04e78e`
    (`IMAGE_OK`; remember to `pm uninstall-system-updates com.android.launcher3`
    after dirty-flashing `system.img` so `/system_ext` isn't shadowed by the
    wireless-ADB APK install).

- **QoL audit & polish (`kuu-qol.img`, verified `IMAGE_OK` & staged pending USB flash):**
  - `PostureProcessor` `c7e3fc4` / patch `0007-Duo-keep-latched-smart-panel-side-on-Manual-Automati.patch`:
    keeps `ScreenPickerEngine`'s latched panel when toggling `Manual -> Automatic`
    via the Quick Settings `Active Screen` tile while folded-back (instead of
    snapping back to stale `currentPosture`), and removes a redundant `else`
    compiler warning in `postureType()`.
  - `skills/kuu-system-image-build/scripts/verify-image.sh`: dumps
    `plat_file_contexts` and `ueventd.rc` to `$tmp` before `grep -q` so
    `verify-image.sh` runs cleanly under `set -euo pipefail` with zero SIGPIPE
    false failures.
  - `tools/hinge_lint.py`: adds Surface Duo 1 geometry (`1350/84/1800`)
    alongside Duo 2 and auto-detects the Duo ADB serial (`--serial`).
  - **Staged image (includes all patches through Launcher3 `0052` + PostureProcessor `0007`):**
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-qol.img`
    sha256 `b7ace233b264ee122c405295ad6d9e4e9936e31730c1033bf1858eae61c60ecb`
    (`IMAGE_OK`, ready for USB dirty flash).

- **Full-panel split-select staging + open-panel dock anchoring + hidden instructions toast (image verified & staged pending USB flash):**
  Launcher3 `041794e` + `40a7aaf` / Kuu patches
  `platform_packages_apps_Launcher3/0051-Duo-fill-target-panel-on-split-select-and-anchor-doc.patch`
  and `0052-Duo-hide-split-select-instructions-toast-on-unfolded.patch`.
  - **Behavior:** when dragging a fullscreen app to the left/right (or
    top/bottom) split edge on an unfolded Duo, `getInitialSplitPlaceholderBounds`
    (`PortraitPagedViewHandler.kt` / `LandscapePagedViewHandler.kt`) fills the
    entire target panel (`[0,0,1350,1800]` or `[1434,0,2784,1800]`, or vertical
    halves) instead of shrinking into AOSP's narrow edge strip; `FloatingTaskView`
    keeps the full app snapshot visible (`alpha=1`) instead of hiding it behind
    a dark icon box; `SplitInstructionsView` is hidden (`GONE`) on spanned Duo
    displays; and `SplitSelectStateController` + `Launcher` temporarily anchor
    the single-panel dock & search bar to the opposite (open) panel without
    overwriting saved `DUO_DOCK_PREFS`, restoring cleanly on exit.
  - **Build/package:** incremental `siso ninja` `systemimage` succeeded;
    verified `IMAGE_OK`; staged
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-splitfill.img`
    sha256 `c0c47df53f69079853d5929c97a1babafea39b4e990c6fc00fcfae503849cbd7`
    (pending USB dirty-flash). User verified `0051` live ("basically perfect,
    we just have that toast to hide").

- **Top-panel volume slider in two-panel vertical orientation + heyajulia About phone credit (flashed & hardware-verified):**
  - `frameworks/base` SystemUI patch `0047-Duo-shift-volume-dialog-into-top-panel-in-two-panel-.patch`:
    `VolumeDialogViewModel` exposes `verticalOffsetPx`, shifting the vertical
    volume dialog (`VolumeDialogViewBinder`) up by `-((h - spec.panel) / 2f)`
    (`-717 px` on Duo 1) when `DuoPanelGeometry.mode` is `MODE_SPANNED` or
    `MODE_GAPLESS` and `h > w` (horizontal hinge), centering it cleanly in the
    top panel (`0..1350`) instead of straddling the hinge (`1350..1434`);
    preserves stock half-opened offset otherwise and automatically updates
    touchable bounds via `getBoundsInWindow`.
  - `packages/apps/Settings` patch `0007-Kuu-credit-heyajulia-for-wallpapers-and-boot-animati.patch`:
    adds clickable **Artwork & boot animation** credit for `heyajulia`
    (Yökuu, Päiväkuu, and Pocket Kuu, linking to
    `https://github.com/heyajulia/kuu-boot-animation`) right under
    `System Image` in **Settings → About phone** (`my_device_info.xml` +
    `strings.xml`). Also credited in `README.md`.
  - **Build/package:** incremental `siso ninja` `systemimage` succeeded;
    verified `IMAGE_OK`; staged
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-voltop-credits.img`
    sha256 `e1744dfa31ffae381672a16f657dca8ba893ea04d8eec29e0511e3ca19845194`.
    **Flashed & hardware-verified:** dirty-flashed `system_a` via `fastbootd`
    (17 sparse chunks, 134 s, `/data` preserved); booted `sys.boot_completed=1`,
    slot `_a`, zero crashes; live screenshots confirmed vertical volume dialog
    centered in top panel (`vol_vertical.png`) and heyajulia credit in About
    device (`about_heyajulia2.png`).

- **Swipe-to-fling dock & Google search bar between panels when unfolded (flashed & boot-verified):**
  Launcher3 `5858801` / Kuu patch
  `platform_packages_apps_Launcher3/0050-Duo-swipe-dock-and-search-bar-between-panels-when-un.patch`.
  - **Behavior:** in unfolded two-panel spanned Duo mode (`2784x1800`,
    `NORMAL` state, not dragging), swiping right anywhere on the `Hotseat`
    (dock icons, empty space, or Google search bar `mQsb`) drags the dock
    1:1 across the hinge gap and spring-flings it onto the right panel
    (`x=1434..2784`); swiping left flings it back onto the left panel
    (`x=0..1350`). Swiping away from the hinge applies a damped rubber-band
    bounce (`max 42 dp`) with a subtle edge haptic tick (`CLOCK_TICK`) and
    springs cleanly back; committing fires `GESTURE_END` haptic feedback and
    persists `mDuoDockPanel` in `com.android.launcher3.duo_dock`. Folded
    single-panel mode, vertical All Apps swipes, icon taps, and long-press
    drags are unaffected.
  - **Implementation:** `ActivityContext` adds `canSwipeDuoDockPanel()`,
    `getDuoDockPanel()`, and `setDuoDockPanel(int)`; `Launcher` implements
    them over `mDuoDockSpanned` / `mDuoDockPanel` / `DUO_DOCK_PREFS`;
    `Hotseat` tracks raw-screen touch coordinates (`getRawX()`/`getRawY()`)
    and raw-coordinate `VelocityTracker` events, animates `TRANSLATION_X`
    with `SpringAnimation` (`stiffness=380`, `dampingRatio=0.85` on commit;
    `500`/`0.72` on bounce-back), and swaps `lp.leftMargin` flicker-free on
    animation end.
  - **Verification (device APK installed via wireless ADB + screenshots):**
    unfolded `2784x1800` (`comp=2`), swipe right on dock icons (`300,1640 ->
    1100,1640`) flung dock + QSB cleanly onto right panel (`1434..2784`,
    `dock_fling_right.png`); opposite-direction swipe & partial drag bounced
    back; Launcher restart persisted host panel; swipe left on Google search
    bar (`2400,1540 -> 1600,1540`) flung dock + QSB cleanly back onto left
    panel (`0..1350`, `dock_fling_left.png`); folded state restored cleanly,
    zero crashes.
  - **Build/package:** incremental `siso ninja` `systemimage` succeeded
    (7m 55s); verified `IMAGE_OK`; staged
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-dockfling.img`
    sha256 `c85d8aae40d3ccfe26adaeefa7e8d1601f4d427c3c6c82ddee673e23ac2965fd`.
    **Flashed & boot-verified:** dirty-flashed `system_a` via `fastbootd`
    (`is-userspace: yes`, `unlocked: yes`, 17 sparse chunks, 134 s, `/data`
    preserved); booted `sys.boot_completed=1`, slot `_a`, zero crashes,
    `com.thain.duo` and `com.android.launcher3` running.

- **Dual-IMU ML screen-picker & flip decision engine (flashed & hardware-verified):**
  PostureProcessor `7fbf6f4` / Kuu patch
  `packages_thain_services_PostureProcessor/0006-Duo-dual-IMU-ML-screen-picker-and-flip-decision-engi.patch`.
  - **Behavior:** replaces Microsoft's flaky static-gravity DSP screen switching
    while folded on Surface Duo 1 with a compact dual-IMU ML classifier
    (`ScreenPickerClassifier`, `18 -> 24 (tanh) -> 5 (softmax)`, 581 weights) +
    state machine (`ScreenPickerEngine`) directly inside `PostureProcessorService`:
    - **Deliberate-rotation-only folded flips (`>= 330°`):** detects natural
      180° flips around either the side-to-side (Y) or top-over-bottom (X) axis
      across portrait/landscape and upright/reclined orientations while ignoring
      in-plane portrait↔landscape spin (`rgz`), tilts, and jostles; arms an
      850 ms refractory lock to eliminate bounce-back and suppresses spurious
      Microsoft DSP single-screen flips and 360° dual-screen glitches.
    - **Dual → Single fold-back stationary-panel memory:** accumulates
      `FOLD_KEEP_LEFT` vs `FOLD_KEEP_RIGHT` votes while curling back
      (`185°..335°`) so the stationary panel facing the user stays active on
      demotion.
    - **Tent & Ramp postures:** detects deliberate 180° world-yaw spins in Tent
      mode (`215°..325°`) while suppressing jitter, and uses deterministic
      flat-panel rejection in Ramp mode (`200°..325°`).
    - **Power & safety:** dual IMUs (`Accelerometer_0/1`, `Gyroscope_0/1` at
      50 Hz) are registered/unregistered in lockstep with
      `registerPostureSensors()`/`unregisterPostureSensors()` (zero battery
      impact while screen off/closed). Gated by
      `persist.sys.phh.duo.smart_panel` (default `1`; `0` restores stock DSP).
  - **Training & tooling:** `kuu/tools/screen_picker/capture_session.py` +
    `train_screen_picker.py` + 5 live 50 Hz Duo sessions (7,568 samples).
    Offline replay: 5/5 (100%) fold-back stationary panel, 8/8 top-over-bottom
    flips, 11/11 side-to-side flips with 0 bounce-backs, Tent 180° spin
    detected.
  - **Build/flash/verification:** incremental `siso ninja` `systemimage`
    succeeded (4m 38s); verified `IMAGE_OK`; staged
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-smartpanel.img`
    sha256 `bf0e648cb921d1d389fad4292c2cd226f1e6c24314e06621cf73e804670bb2d8`.
    Dirty-flashed `system_a` via `fastbootd` (17 sparse chunks, 134 s, `/data`
    preserved); booted `sys.boot_completed=1`, slot `_a`, zero crashes,
    `dumpsys sensorservice` confirmed all 4 IMUs registered under
    `PostureProcessorService$DualImuSensorListener`; user physically verified
    live handling ("this seems fantastic!").

- **Dock + Google search bar locked to one single-panel screen (Launcher APK active, image staged pending USB flash):**
  Launcher3 `4378645` / Kuu patch
  `0049-Duo-keep-dock-and-search-bar-on-one-screen.patch`.
  - **Behavior:** the Hotseat/QSB now always use the folded single-panel geometry
    (`1350x1800`, `HotseatProfile qsbWidth 1095`, 6 dock icons, same paddings)
    even when the display expands to two panels (`2784x1800`). In dual mode it
    occupies one physical panel only: left `x=0..1350` or right
    `x=1434..2784`. In single mode it stays in logical `0..1350`; folding/unfolding
    therefore leaves the dock/QSB where they were on the same physical screen.
    Host panel follows `duo_display_composition` only while it is a single-panel
    value (`0` left / `1` right); `2` keeps the last host. The last host panel is
    persisted in Launcher SharedPreferences (`com.android.launcher3.duo_dock`)
    so an unfolded Launcher restart/boot keeps it; first boot defaults left.
  - **Implementation:** `Launcher` caches the real folded profile as
    `mDockDeviceProfile` (`findDuoSingleDockProfile`) and falls back to a built
    `1350x1800` single-panel profile when starting unfolded; exposes
    `getDockDeviceProfile()` / `getDockPanelOffsetX()`.
    `ActivityContext` defaults for other devices. `Hotseat` uses the dock
    profile for all layout/metrics, sets `lp.width=1350` + `lp.leftMargin=host
    offset` in `setInsets`, and updates them via `onDockProfileOrPanelChanged()`.
    `CellLayout` and `ShortcutAndWidgetContainer` resolve `HOTSEAT` containers
    through the dock profile. `LauncherState` floating-search margins use global
    QSB coordinates/`getDockDeviceProfile()`, and `DropTargetBar` centers
    Remove/Uninstall over the host panel.
  - **Verification (device APK installed `13:55:01`, screenshots + dumpsys):**
    folded Hotseat `0,1484-1350,1800`, QSB local `127,0-1222,126`; unfolded
    host-left Hotseat stayed `0,1484-1350,1800` with QSB on left panel only and
    right panel bottom empty; after switching single panel to right (`comp 1`)
    and unfolding (`comp 2`) dock+QSB rendered on right panel (`x=1434..2784`,
    screenshot `check_host.png`); Launcher process restart in dual mode rebuilt
    dock via persisted prefs/single profile with identical QSB width and dock
    layout (`fallback2.png`); folded-to-dual dock/QSB had no reflow.
  - **Build/package:** incremental `systemimage` succeeded; verified
    `IMAGE_OK` (equivalent verifier with pipefail disabled); staged
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-dockhost.img`
    sha256 `e973533de958fd4294674017dfafebd33c27283904fcd4955270b1b78bec44de`.
    **Flashed & boot-verified:** after USB reconnected, booted bootloader to
    fastbootd (`is-userspace: yes`, `unlocked: yes`, slot `_a`) and
    dirty-flashed `system_a` only (17 sparse chunks, 134 s, `/data`
    preserved). Rebooted: `sys.boot_completed=1`, slot `_a`, `wm size`
    physical `2784x1800` / override `1350x1800`, `duo_display_composition=0`,
    Launcher running (no crash), Hotseat `0,1484-1350,1800` and QSB
    `127,0-1222,126` (screenshot `boot_folded.png`). Runtime APK and flashed
    image both carry Launcher3 `4378645`.

- **Foldable drag/rearrange across home slices + normal spring-loaded page cards (current, flashed & verified):**
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-dragslice.img`
  sha256 `aeb1ab1f957d9c20a674bf8225dbc09409f0bc28a51351a7f65b24923d9bfb23`
  (`IMAGE_OK`; dirty-flashed `system_a` via fastbootd, 17 sparse chunks,
  134 s, `/data` preserved; booted `sys.boot_completed=1`, slot `_a`, USB
  online; installed Launcher data APK also updated). Launcher3 `56c3d1e` /
  Kuu patch `0048`:
  - **Bug:** on folded single-panel vertical home, dragging an icon to
    another page (e.g. moving Piru from the calendar slice to the weather
    page beneath the weather widget) could not change pages; spring-loaded
    rearrange mode showed one oversized virtual-unfolded page card spanning
    both halves instead of normal single-panel cards.
  - **Root cause:** folded home exposes each unfolded `CellLayout` as two
    logical PagedView slices (`getPagesPerChild() == 2`) backed by one view.
    `Workspace.verifyInsidePage()` tested the full 2742 px virtual child
    bounds for both slices, so edge-dragging onto a neighboring slice returned
    the same `CellLayout` as the current target; `setDropLayoutForDragObject`
    never saw a target change, and `SpringLoadedDragController` keyed only on
    `CellLayout` + `isVisible(screen)` (true for both slices), so hover alarms
    never snapped to the adjacent slice. `CellLayout` also drew its spring-
    loaded/edit-mode background card across the full virtual width.
  - **Fix:** slice-aware `verifyInsidePage()` uses
    `getScrollForPage(page)` + viewport width for the slice horizontal range;
    `Workspace` tracks `mDragTargetPage` / `mNeighbourDragTargetPage` and arms
    the spring controller when the logical page changes even when the backing
    `CellLayout` is shared; `SpringLoadedDragController` stores the target
    page and checks `getVisiblePageIndices()` before `snapToPage(targetPage)`;
    `CellLayout` draws one background card per logical slice in spring-loaded/
    edit mode for the virtual unfolded home.
  - **Verification:** simulated folded single-panel (`wm size 1350x1800`,
    `duo_display_composition=0`) with the updated Launcher: dragging Piru
    from page 1 to the left edge held 0.9 s snapped to page 0 (weather page);
    the page card is now centered at single-panel width with the next slice
    peeking at the right edge instead of a full two-panel-width sheet. Drag
    cancel restored the page; simulated folded state restored to unfolded
    (`wm size reset`, comp 2). Image verified `IMAGE_OK`, dirty-flashed to
    `system_a` and booted cleanly.

- **Stable widget text sizes across fold/unfold (Launcher APK active, image build pending):**
  Launcher3 `058f324` / Kuu patch `0047`
  (`0047-Duo-keep-widget-size-ranges-stable-across-fold-unfol.patch`).
  Root cause of the remaining widget text resize/reflow: on every fold/unfold,
  `Launcher.onHandleConfigurationChanged` kept the home layout profile and
  skipped model rebind, but `reapplyUi()` dispatched insets into
  `Workspace.setInsets()`, which unconditionally called
  `updateWorkspaceWidgetsSizes()` -> `WidgetSizeHandler.updateSizeRangesAsync()`.
  That recomputed widget size options from the physical display's
  `idp.supportedProfiles` (folded 1350x1800 vs unfolded 2784x1800), so responsive
  widgets such as `xyz.draumaz.sustenance`'s FastingWidget got a new
  `LocalSize` and changed its clock text size/layout (e.g. 50.8sp/32.8sp ↔
  24sp) after every fold/unfold. The workspace widget host views themselves
  stay the same size because the Duo virtual home layout is unchanged.
  `Workspace.setInsets()` now tracks the last widget-size home profile and skips
  `updateWorkspaceWidgetsSizes()` when `Launcher.isSameHomeLayoutProfile()`
  says the home layout did not change. Hardware-verified by installing the
  rebuilt Launcher3QuickStep APK: repeated physical fold/unfold cycles
  (`12:15:11` through `12:17:08`) produced zero FastingWidget recompositions and
  no widget text resize; user confirmed "perfection." Clean release FastingWidget
  APK also reinstalled with the temporary size logging removed. Incremental
  `systemimage` rebuild finished (`verify-image.sh` all checks incl. Launcher
  platform signer; equivalent run with pipefail disabled printed `IMAGE_OK` —
  the script's `debugfs | grep -q` hits SIGPIPE under `pipefail`); staged
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-widgetstable.img`
  sha256 `ad9589b95931257c5843635c98ffb23fba211a1ef27333af00ab5e16f852bb20`.
  Dirty-flashed `system_a` only via fastbootd (17 sparse chunks, 154 s,
  `/data` preserved); booted with `sys.boot_completed=1`, slot `_a`,
  `wm size` override `1350x1800`, `duo_display_composition=0`, no Launcher
  crash; user already confirmed the live APK fix prior to flashing.


- **Fold/unfold jump-cut transition + Launcher continuity (current, flashed & verified):**
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-jumpcut.img`
  sha256 `a0f307ace16fb54ecc66e3769d11e29df0ae1048fd395f9d66955e21f4b3234b`
  (`IMAGE_OK`, 4,571,254,784 bytes; dirty-flashed `system_a` via fastbootd;
  `/data` preserved; booted, USB stayed attached). Includes Launcher3 `c8d52b0`
  / patch `0017` (home continuity across profile rebuild) plus frameworks/base
  `c1c3b6055` / patch `0046`:
  `DefaultTransitionHandler.getRotationAnimationHint` now returns
  `ROTATION_ANIMATION_JUMPCUT` for Duo single-panel↔spanned display-size
  changes (detected from start/end bounds against `DuoPanelGeometry`), instead
  of falling through to the default `ROTATION_ANIMATION_ROTATE`
  `ScreenRotationAnimation` snapshot/fade that caused the brief black flash
  while Launcher/SystemUI text/layout reflowed. Other rotations/non-Duo
  devices unchanged. Hardware-verified after flash: simulated unfold/fold
  transition finish now occurs ~5 ms after transition sent (previously
  ~155–190 ms ScreenRotationAnimation), with no `ScreenRotationAnimation`
  and no Launcher model rebind. `foldflash.img` and `pageslice2.img` are
  superseded intermediate builds.

- **No-rebind fold/unfold continuity (Launcher APK active, image staged pending USB flash):**
  Launcher3 `c8d52b0` / Kuu patch `0017` fixes the brief black flash and
  text-size reflow when curling a display back. On fold/unfold `InvariantDeviceProfile`
  rebuilds its `supportedProfiles` list, so `Launcher.onHandleConfigurationChanged`
  saw a different `DeviceProfile` instance even when the virtual unfolded home
  profile and the real unfolded profile had identical layout values; it then ran
  `recreateControllers` + `mModel.rebindCallbacks`, re-inflating every workspace
  icon/widget (logged `addInScreenFromBind`/widget creation) and generating the
  flash/reflow. Continuity now compares layout values via
  `isSameHomeLayoutProfile` (device width/height/available size/insets, grid
  columns/rows, and `WorkspaceProfile` equality), keeping the mounted workspace
  untouched across fold/unfold. Hardware-verified by installing APK
  `10:20:53`: simulated fold/unfold logs show no `addInScreenFromBind`, widget
  creation, or CellLayout re-add, and a 5 s 60 fps `screenrecord` shows no black
  frame during the transition. Staged image
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-foldflash.img`
  sha256 `213f1da13387bd8739f2e30e969cee48257d7adfa25a9f4dbaccc5d5810280f5`
  (`IMAGE_OK`); USB is currently absent, so dirty-flash of `system` is pending
  (runtime APK update already active).

- **Fold-stable home + right-half page swiping + wallpaper anchor/pivot + screen-off sensor release (current, flashed & verified):**
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-pageslice2.img`
  sha256 `280f1fd2626020c6e54ede57b6f94f9672bd930e8578e52488be6ac936beef28`
  (`IMAGE_OK`, 4,571,254,784 bytes; fastbootd resized `system_a`; embedded
  boot `8e7a1e4f...`, 5.4 kernel `#147`; dirty-flashed to `system_a`, `/data`
  preserved, boot verified; supersedes `pageslice.img`). Includes:
  - frameworks/base `946c10c4e` / Kuu patch `0045`: fixes the remaining folded
    wallpaper 71 px shift. `WindowState.updateSurfacePosition` applied the
    wallpaper zoom scale around the folded parent frame center (675) instead
    of the unfolded center (1392), translating the wallpaper by
    `(1 - mWallpaperScale) * (675 - 1392) ≈ +71 px`. Pinning the pivot to
    `spannedWidth / 2` for the Duo wallpaper on a single-natural panel makes
    folded SF layer transform match unfolded (`Wallpaper BBQ wrapper` tx
    `-139` both, previously folded `-68`); verified after flashing
    `pageslice2` (`services.jar` sha256 `a412b351...`).
  - Launcher3 `7d06315` / Kuu patch `0016`: virtual unfolded home layout kept
    while folded (workspace pages use the unfolded profile, CellLayout content
    is clickable across the full unfolded width, Hotseat/QSB stay on the real
    single-panel profile). PagedView exposes each workspace page as two logical
    slices; swiping from the active left panel reaches the right half (fasting
    widget, TwoPane/HingeVeil icons) and both halves of every page, with
    logical-page/screen-ID mapping fixed across Workspace, accessibility,
    drag, organizer, wallpaper offset, and state animation callers.
  - frameworks/base `af72b655b` / Kuu patch `0044`: `DuoPanelGeometry` helpers
    and virtual unfolded geometry for `WallpaperService`/`WallpaperController`
    so folded single panels show the correct slice of the spanned wallpaper
    without rescaling or recropping; panel flips keep the same unfolded
    wallpaper layout.
  - PostureProcessor `203af89` / Kuu patch `0005`: register Posture/Hinge
    sensors only while interactive (or on hall-open), unregister on
    `ACTION_SCREEN_OFF`/hall-close; Hall listener stays registered to wake on
    lid open. Previously 15 Hz Posture/Hinge sensors stayed registered during
    screen-off and kept the sensor DSP/kernel suspend aborting
    (`smp2p-sleepstate`), draining battery overnight.
  - Hardware-verified folded (`wm size 1350x1800`, `duo_display_composition=0`):
    swipe right-to-left moves left page -> right page (fasting widget visible)
    -> next page left -> next page right and back; tapping HingeVeil on the
    right slice launches it; dock shows all 6 icons and QSB stays centered;
    composition 0->1 selects the right slice with the matching right-half
    wallpaper and 1->0 restores left slice; `wm size reset` (2784x1800 spanned)
    shows full-width weather + fasting widgets/icons and `wm size 1350x1800`
    refolds to the same left view with no reflow; screen-off 60 s test shows
    PostureProcessor Posture/Hinge Angle sensor connections gone while only the
    Hall listener remains, no `FailedSuspendDelay` abort logs. Not yet
    measured: overnight battery drain and physical hinge fold/unfold (tested
    via window-size/override transitions).
- **Per-panel calibration + fast screen-on + 0% brightness slider + USB first-attach fix + Duo live-activity popup anchor (previous image, flashed & verified):**
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261220-kuu-hunpopup.img`
  sha256 `d46bb3ee220271bba1f84f23d110c83c4ec5af6296e1ac07efc0e6f6d2f6eb3c`
  (`IMAGE_OK`; embedded boot `8e7a1e4f92707a3467f111ac35ed2a5e96ba37ca0e1248e481381eb57bf0161b`;
  kernel `#147`, commit `993019d37`, `5.4.302-kuu-5.4+`). Built from the
  existing panel-calibration tree (panelcal image not flashed) plus:
  - parallel dual-DSI bridge pre-enable in `msm_atomic_helper_commit_modeset_enables`
    (`msm_drm.duo_parallel_dsi_pre_enable`), overlapping the two ~227 ms
    `dsi_display_prepare`/`dsi_display_enable` panel-on sequences;
  - deferred Duo DV panel post-unprepare during the final Sleep In 120 ms
    post-wait (`msm_drm.duo_defer_panel_off`), removing the SDM
    `RightPowerOff` 120 ms stall from wake (`RightPowerOff` still runs its
    non-wait cleanup synchronously).
  - Root-cause baseline on current `#142`/apphandles2: key→SF setPowerMode
    starts in ~18 ms; `SF.setDisplayPowerMode took 606 ms` (two DSI panels
    serialized ~227+229 ms + `RightPowerOff` ~128 ms); `power_screen_state`
    latency ~627–643 ms.
  - HingeVeil wake path fixed and installed via wireless ADB: commit `252ea28`
    (APK sha256 `5259a868c1b20d273d620cf77e837f8e916ec0561a83122cae99ba795acd1cfc`)
    starts the power-open reveal immediately on display ON, reuses the cached
    power-off frame even on lockscreen, and no longer blocks on a fresh
    `takeScreenshot()`; log-verified no screenshot wait.
  - Settings calibration screen fixed: `DuoPanelCalibrationFragment` added to
    `SettingsGateway.ENTRY_FRAGMENTS` (Settings commit `d829fe1`, Kuu patch
    `0006`), so the fragment passes `SettingsActivity.isValidFragment()`.
  - 0% brightness slider fix: `BrightnessSliderViewModel.initialValue` had
    been changed to `GammaBrightness(0)` by Kuu patch `0004` (`16e5c2440`)
    because `GammaBrightness`'s runtime range check rejected `-1`; that made a
    real 0% brightness (gamma 0) match the "uninitialized" sentinel and
    `BrightnessSliderContainer` returned early, hiding the slider in Quick
    Settings and the Settings brightness dialog. Restored `-1` sentinel and
    allowed it explicitly in `GammaBrightness` while keeping range validation
    for real values (`frameworks/base` `7b8481614`, Kuu patch `0042`).
  - USB first-attach fix: 5.4 DWC3 `dwc3_gadget_run_stop_util()` advanced
    `gadget_state` even when `dwc3_gadget_run_stop()` timed out, and the
    `dwc3_gadget_vbus_session()` start path skipped the core soft reset that
    `dwc3_gadget_pullup(1)` performs. First attach after boot could hit
    `DWC3_CONTROLLER_ERROR_EVENT` / `failed to stop controller` / stuck
    `ACTIVE` state and leave USB data dead until replug. Kernel `993019d37`
    makes state updates transactional (only `ACTIVE` on success), runs
    `dwc3_device_core_soft_reset()` before `vbus_session()` start, clears
    `pullups_connected` on start timeout, and propagates timeout error events.
  - Live-activity popup fix: on Duo unfolded split shade, the notification stack
    is laid out on the right panel while promoted ongoing live-activity chips
    sit in the left status bar, so tapping a chip opened its pinned HUN on the
    right panel, disconnected from the chip. While the shade is collapsed,
    `NotificationStackScrollLayout` now mirrors the stack into the chip's panel
    when the top visible heads-up row corresponds to a visible status bar chip,
    tracking base translation separately so transition translations still
    apply; expanded-shade and folded single-shade behavior are unchanged
    (`frameworks/base` `1f55bdac4`, Kuu patch `0043`).
  - **Hardware verified (2026-12-20 ~16:05 PST, fastwake image `9cb5821e...`):**
    dirty-flashed via fastbootd to `system_a` only (`/data` preserved), booted
    persistently on kernel `#144` (`5.4.302-kuu-5.4+`),
    `sys.boot_completed=1`, `init.svc.bootanim=stopped`,
    `init.svc.surfaceflinger=running`, no system_server crash. Wake cycles
    measured `SF.setDisplayPowerMode took 266–273 ms` (previous ~606 ms),
    `Screen on took 306–316 ms` / `power_screen_state` 308–316 ms (previous
    ~627–643 ms); `atrace` showed both DSI panel prepares starting within 3 ms,
    enables finishing within 4 ms, and panel-off post_disable ~1.5 ms. UI test
    of `Settings$DuoPanelCalibrationActivity`: screen opened (`topResumedActivity`
    = calibration activity, no crash); switch enabled calibration, left gamma
    slider changed 1.00→1.21 (`SF left gamma=1.210`), right gamma slider
    →1.21 and right brightness slider →0.038; `Reset both panels` restored
    all defaults and disabled `active=0`. Reboot persistence: after normal
    reboot settings stayed `enabled=1`, left/right gamma 1.21, right
    brightness 0.038 and `SurfaceFlinger panel calibration active=1` with
    matching values; UI summaries showed 1.21/1.21; Reset both + switch off
    restored `enabled=0`/`active=0`. Hinge overlay lookup returned
    `hinge-[1350,0,1434,1800]`; rotations 0/90/180/270 all produced
    screenshots (~2.10–2.15 MB). Folded single-panel mode (`wm size
    1350x1800`, `duo_display_composition=0`) mapped calibration
    `singlePanel=0` with active left gamma 1.15, produced a screenshot, and a
    wake cycle measured `SF.setDisplayPowerMode took 272 ms` / `Screen on
    took 306 ms`; restored dual size/composition and default calibration off.
    HDR/protected: display advertises HDR types `[2,3,4]` @500 nits; a locally
    generated HEVC Main10 PQ/BT.2020 HDR10 clip played in Photos with
    `dataspace=BT2020_ITU_PQ` on the active output layer; drmserver32,
    Widevine and ClearKey 1.3 HAL services are running/enabled.
  - **Hardware verified (2026-12-20 ~16:35 PST, brightfix image `f5ee3b82...`):**
    dirty-flashed via fastbootd to `system_a` only, booted persistently on
    kernel `#144` (`sys.boot_completed=1`, SurfaceFlinger running, no
    SystemUI crash). With adaptive brightness off and brightness set to 0%
    (`screen_brightness=1`, `mBrightnessState=0.0`), both the QS
    `com.android.systemui:id/brightness_slider` and Settings->Display Brightness
    level dialog (`com.android.systemui:id/brightness_dialog_slider`) kept
    their enabled SeekBars and responded to taps (QS 1→95, dialog 1→28 then
    back to 1). Restored adaptive brightness mode 1, `screen_brightness=102`,
    rotation lock 1/accel 0.
  - **Hardware verified (2026-12-20 ~17:14 PST, usbfix image `b5d64991...`):**
    dirty-flashed `system` only via fastbootd to `system_a`, booted
    persistently on kernel `#147` (`sys.boot_completed=1`, SurfaceFlinger
    running, bootanim stopped, USB configured). On `#147` (both via RAM
    `fastboot boot` and persistent boot), 3 consecutive PC unplug/replug cycles
    each re-enumerated cleanly (`USB_STATE=CONNECTED` → transient
    `DISCONNECTED` → `CONNECTED`/`CONFIGURED`) with no
    `DWC3_CONTROLLER_ERROR_EVENT`, `failed to start/stop controller`,
    `Core soft reset`, or `could not transition HS PHY to L2`. Cold-boot with
    cable absent verified: rebooted over wireless ADB at `usb_present=0`
    (`udc_state=not attached`, `kernel_state=DISCONNECTED`), then a single PC
    plug at t=70.26 s produced QMP update / DWC3 resume and
    `USB_STATE=CONNECTED`→`CONNECTED`/`CONFIGURED` at t=70.70–70.84 s;
    `udc_state=configured`, wired adb `900225303067` appeared, and dmesg had
    no DWC3 error events.
  - **Hardware verified (2026-12-20 ~21:30 PST, hunpopup image `d46bb3ee...`):**
    dirty-flashed `system` only via fastbootd to `system_a`, booted persistently
    on kernel `#147` (`sys.boot_completed=1`, SurfaceFlinger running, bootanim
    stopped). With simulated unfolded layout (`duo_display_composition=2`,
    `wm size reset` -> 2784x1800) and the LiveMedia promoted ongoing notification
    playing (Spotify), tapping the left status bar live-activity chip at
    (160,24) produced `headsUpPinnedStatus=PinnedByUser`,
    `hasPinnedHeadsUpRow=true`, `mStackScroller` translationX `-1344.0`
    (right-panel layout mirrored left), and HUN touchable region
    `(80,48,1360,412)`. Screenshot OCR showed the LiveMedia heads-up popup in
    the left panel directly below the chip; tapping the popup at (700,250)
    launched Spotify (`topResumedActivity=com.spotify.music/.MainActivity`),
    dismissed the HUN, and reset NSSL translationX to `0.0`. Restored folded
    display settings (`duo_display_composition=0`, `wm size 1350x1800`, density
    320); folded single shade (`shadeMode=Single`, `mUseSplitShade=false`) chip
    tap produced HUN with translationX `0.0` and touchable region
    `(128,48,1222,412)`, confirming folded layout unchanged. No SystemUI crash
    or FATAL/AndroidRuntime errors; left home screen and paused Spotify.
- **Hinge split + app handles + right-panel spanned handle (current, flashed & verified):**
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261219-kuu-hingepad-apphandles2.img`
  sha256 `0850884feb669a57552fec805b8b222a9c31c16533e5584e521c536eaebf6e3c`
  (`IMAGE_OK`; embedded boot `89702431...` / kernel `#142`). Dirty-flashed via
  fastbootd to `system_a` (`/data` preserved); booted cleanly on `#142`.
  Includes:
  - Duo 1/2 overlays report physical hinge bands (`hinge-[1350,0,1434,1800]`,
    `hinge-[1344,0,1410,1892]`), and `SplitPresenter` snaps fullscreen ratio
    splits to the hinge edges (`0038`, AOSP `10070d495` / overlay `fea0be8`).
  - Stock top-centre app handles visible for single/dual pane; hidden when
    custom nested multi-split (3/4 panes) is active. AOSP `f217840d5`
    (`0039`, updated) flips per-panel nested state notification, so unchanged
    panel tasks relayout too. `DesktopModeWindowDecorViewModel` relayouts all
    Duo split decorations.
  - Spanned full-display app handles move from the hinge to the right panel
    center: `SplitScreenUtils.adjustAppHandleXForDuo()` used by both
    `CaptionController` and legacy `WindowDecoration`; AOSP `f2923cecb`
    (`patches/duo/platform_frameworks_base/0040-Duo-move-spanned-app-handle-to-right-panel.patch`).
  - Incremental Shell/systemimage rebuild succeeded in 9m41s; `verify-image.sh`
    printed `IMAGE_OK`.
  - Hardware verification on `apphandles2`: overlay lookup returned
    `hinge-[1350,0,1434,1800]`; 2-pane split showed Caption input frames at
    each panel center (`[579,0][779,48]` and `[2005,0][2205,48]`); exiting
    split with ConnectBot single fullscreen spanning both panels produced
    Caption frame `[2009,0][2209,48]` (center x=2109, right panel center).
    Earlier `apphandles` build verified 3-pane nested captions all
    `NOT_VISIBLE`; the per-panel 4-pane relayout fix is included here.
  - Note: `adb reboot fastboot` landed in bootloader on this run
    (`is-userspace:no`); `fastboot reboot fastboot` entered fastbootd
    (`is-userspace:yes`, `is-logical:system_a:yes`) before flashing.
- **Earlier images (all superseded):**
  `...20261219-kuu-hingepad-apphandles.img` sha256 `a9686a5c...` (flashed
  during testing; 2-pane/3-pane handle visibility and hinge overlay verified);
  `...20261219-kuu-hingepad.img` sha256 `2c41f608...` (not flashed, hinge fix
  only). Atest for `WMJetpackUnitTests` could not build because the trimmed
  source tree lacks `tests/testables`, `flag-junit`, and tradefed defaults
  definitions; manual `javac` of `SplitPresenterTest` + helpers passed.
- **Charging robustness fix (previous):**
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-chargingfix.img`
  sha256 `b9eb8d1bbd80402f3c2b6ebae5a7956475074349239e8452d8e53dbb22d357a3`
  (`IMAGE_OK`; kernel `c43bbfb8c` / `#142`, boot image
  `89702431b3c35dcbbc0a29bd8d0f53cda1a303516a6a4ebb86931cbf0c3a8b2c`).
  Dirty-flashed via fastbootd to `system_a` (`/data` preserved), booted
  persistently on slot `_a` with kernel `#142` (`5.4.302-kuu-5.4+`).
  Fix: Type-C Rp ICL refresh on attach and CC IRQ, stock Surface Duo APSD
  re-run workaround on unchanged Type-C mode, slow-plugin APSD retry, a
  Type-C 500 mA floor for FLOAT/UNKNOWN, and `POWER_SUPPLY_PROP_USB_TYPE`.
  Hardware-verified on `#142` (fastboot-booted RAM test): 10+ wall
  unplug/replug cycles with both connector orientations all settled at
  `SW_ICL=3,000,000 uA` and ~2.2–2.8 A battery charging; logs show
  `charger: Type-C Rp ICL ... -> 3000000 uA (typec_mode=8)` per plug and no
  `get prop 64 is not supported in usb` errors. Persistent boot shows the
  same log at attach. Prior system image (now previous):
  `aosp-arm64-ab-gapps-17.0-20261218-kuu-noapphandle.img` sha256
  `57e2f2b61c2d3fd04e9ef6d279e090f67aebe2f55a621ffca80019841ed5ed30`.
- **Previous image:** adds deep-link/external-launch auto-split
  (including reused browser tasks) and removes the redundant top-centre app
  handles on Duo:
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-noapphandle.img`
  sha256 `57e2f2b61c2d3fd04e9ef6d279e090f67aebe2f55a621ffca80019841ed5ed30`
  (`IMAGE_OK`; includes `platform_frameworks_base/0029`–`0037`, Launcher3
  `0013`–`0015`, PostureProcessor `0002`–`0004`, treble_app `0005`,
  `device_phh_treble/0043`, `vendor_gapps/0006`). Dirty-flashed via fastbootd
  to `system_a` (`/data` preserved) and booted cleanly on slot `_a`
  (`5.4.302-kuu-5.4+`, no crash logs). Hardware-verified on this image in
  folded single-panel mode: fullscreen apps no longer draw the top-centre app
  handle. Pending on unfolded dual panels (device was folded at flash time):
  split panels show no app handles and the reused-Firefox deep-link launch
  from Kestrel enters hinge-pinned split. Previous `autosplit.img`
  (`44abbb23...`) remains hardware-verified for Taskbar-summon auto-split;
  previous `spanlaunch.img` (`ea68ab46...`) verified default spanning and
  hinge drag; previous `hingespan.img` (`29fc1a6b...`) verified hinge span;
  previous `nopeek-hallfix.img` (`12d21d40...`) verified Peek removal + Hall
  dedup.
- **Repos:** `kuu` patch commit `c1afb69` adds
  `platform_frameworks_base/0037-Duo-remove-redundant-app-handles.patch`
  (AOSP `frameworks/base` `530a03156`) hiding the top-centre app handle on all
  Duo fullscreen/split tasks, and commit `27cd60f` adds
  `platform_frameworks_base/0036-Duo-auto-split-deep-links-over-a-spanned-app.patch`
  (AOSP `frameworks/base` `4aeb64c05`) adding Shell external-launch auto-split
  (including reused target tasks). Both are pushed to `origin/dev-17` with
  this docs follow-up. Previous `kuu` commits: `6eb8787` docs for auto-split;
  `6a9fc60` adds Launcher3
  `0015-Duo-auto-split-when-summoning-a-second-app-over-a-sp.patch` (AOSP
  Launcher3 `07a8bdd`); `86a234e` adds `0035` (AOSP `351e380bf`) and Launcher3
  `0014` (AOSP `f2d8827`) restoring default spanning launches; `6fc937a` adds
  hinge-span patch `0034` (AOSP `e46f4d044`); `e7c544a` has PostureProcessor
  `0003`/`0004`, treble_app `0005`, device `0043`, vendor_gapps `0006` (AOSP
  PostureProcessor `e29decd`/`c0f0261`, treble_app `7354ad7`, device
  `6780d82`, gapps `f58fdc5`). Earlier patches: `0032` (`8d74d5145`) and
  Launcher3 `0013` (`39f80bc`) per-panel routing (superseded by
  `0035`/`0014`), `0033` (`a2b47603f`), PostureProcessor `0002`
  (`6a90823`). AOSP changes are committed locally; remotes are
  `android.googlesource.com`/TrebleDroid, so patches are distributed via
  `kuu`.
- **Build host:** Docker builder `kuu-a17-builder` + incremental
  `siso ninja` with JDK 25 and `--local_jobs 4`. Thalassa uses 8 GiB
  compressed swap and 48 GiB persistent NVMe swap.

---

## 0. Hard Rules / Safety

- **Always pass `-s 900225303067`** (the wired Surface Duo 1; confirm with
  `adb devices -l`) to `adb` and `fastboot`. Other devices are connected
  (Pixel 9 / watch / an adb TLS device); never touch them. Never unlock the
  device yourself; only flash when `getvar unlocked` is `yes`.
- **Boot images** · For a temporary test use bootloader fastboot with
  `boot` while the owner is nearby. Use the open, wired Duo. For the
  tested Kuu upgrade path, verify userspace fastboot, unlocked status
  and the current slot before writing only `system`. Kuu installs a
  changed embedded kernel on first startup. Allow for one automatic
  restart. Never flash DTBO or wipe data. Direct bootloader boot writes
  can wedge this device. A separate boot repair needs the owner's
  explicit agreement and the matching recovery pair.
- **Publication** · Push Kuu only to `origin` (`draumaz/kuu`). Never
  push to the upstream project. Check the release tag, current branch
  tips and packaged kernel independently. Publish the verified archive
  and its checksum before promoting the stable feed. See the
  [update procedure](../../tools/ota/README.md).

### Earlier milestones

- **Kuu rebrand (merged into `dev-17` and kernel `duo-5.4`; `-rebrand` branches deleted):** rebrands
  Duo-DE to **Kuu** without touching `main-17` or the released tag. Kernel
  branch **`duo-5.4`** (then at `4a60ad557`, rebrand commit `6ec367ee5`, pushed to `duo/duo-5.4`) changes `CONFIG_LOCALVERSION` to `-kuu-5.4`
  (`uname -r` = `5.4.302-kuu-5.4+`). Prebuilts: boot image sha256
  `8029bf6fd53e5b7376e581ca501561342122e6e8ba634c68e9f4b1f68cf1674c` (VP9 crop fix `4a60ad557`; previous `a05ac72f1` image `c618051f...`; prior rebrand image `4dca3e38...`);
  WLAN module `prebuilts/modules/5.4.302-kuu-5.4+/qca_cld3_wlan.ko` sha256
  `2c2c4624b81ac80b4b07974093d49def564ef0e536e1b5a5d8e3bf1e4531e225`.
  System-side: V07 Pocket Kuu boot animation
  (`vendor_surface` patch `0005`, sha256 `936f1d33...`), About device text
  `Kuu, based on Android 17` (`platform_packages_apps_Settings/0004`),
  Kuu Treble Settings strings and V07-inspired icon
  (`treble_app/0003`, TrebleApp.apk sha256 `4873ad60...`),
  Kuu default wallpapers Yökuu/Päiväkuu (`treble_app/0004`,
  `platform_packages_apps_WallpaperPicker2/0001`,
  `vendor_ponces/0003`; fresh-setup default `kuu_yokuu`),
  `vendor_surface` module-path patch `0004`, default 400/320 density override
  committed on `dev-17` (`device_phh_treble/0040`).
- **Dogfood fixes (2026-12-16, on `dev-17` / kernel `duo-5.4`):** kernel
  `a05ac72f1` fixes HID-over-SPI output report framing and returns 0 from
  `HID_REQ_SET_REPORT`, so the touch HAL's feature-report writes and MT-mode
  switches succeed (boot image `c618051f...`). `packages_thain_rro_overlays/0001`
  enables WindowManager's hinge-angle rotation pause on Duo (max angle 330,
  400 ms hinge timeout, 1000 ms display-switch timeout) to suppress rotation
  while folding/unfolding; `device_phh_treble/0042` marks device state 3
  (FOLDED) as `PROPERTY_FOLDABLE_DISPLAY_CONFIGURATION_OUTER_PRIMARY` so
  WindowManager creates its FoldController under device_state_property_migration.
  `platform_packages_apps_Settings/0005` sends Settings -> System -> System
  updates directly to `me.phh.treble.app/.UpdaterActivity`. Hardware-verified on
  the flashed `ad9360ab...` image (2026-12-16): Settings opens UpdaterActivity
  directly, rotation stays locked while folding shut, and side-of-finger touch
  works.
- **VP9 YouTube battery-drain fix (2026-12-16, kernel `4a60ad557`):** 5.4
  `vb2_fill_vb2_v4l2_buffer()` only copied `data_offset` for OUTPUT queues, so
  the stock 4.14 OMX IL's per-buffer extradata slab offsets
  (`v4l2_plane.reserved[1]` -> `data_offset`) were dropped on the decoder
  capture queue. Every capture buffer's extradata plane mapped to slab offset
  0, the SM8150 VP9 firmware wrote extradata to slice 0 only, and the OMX IL
  fell back to the V4L2 reserved-field crop (a per-frame input tag), emitting
  an invalid `OMX_IndexConfigCommonOutputCrop` every frame
  (`Wrong cropped rect (0, N, 0, N)` / per-frame port reconfig / ACodec
  format-change failures, codec+surface churn). Fix copies `data_offset` for
  all multiplanar planes in
  `drivers/media/common/videobuf2/videobuf2-v4l2.c`. Verified on kernel
  `#140` (`fastboot boot`): IL logs `Read FBD crop from output extra data`,
  0 reserved-field crops, 0 port-reconfig crop events, 0 `Wrong cropped rect` /
  ACodec errors (old kernel `#134`: 1304 wrong-crop / 1264 ACodec errors in
  20 s). Boot image sha256 `8029bf6f...`.
- Kernel build must use the exact clang toolchain, `nice -n 10`, `-j4`,
  `HOSTCFLAGS="-DOPENSSL_IS_BORINGSSL"`.
- Kernel working tree is **clean** (no remaining debug hacks). The old
  `security/selinux/selinuxfs.c` enforcement override hack was removed after
  the ROM init patch (`e4da989`); the boot image cmdline still passes
  `androidboot.selinux=permissive`.
- User is available for physical tests via the `question` tool. The wired
  headphone/headset-mic test was skipped by the user at final validation, so
  that path remains unverified.
- Do **not** `cat /sys/kernel/debug/gpio` on 5.4 — it hangs debugfs and the
  device drops off USB.
- Device is a `user` Android 17 build: `adb root` fails, no `su`, `/system` and
  `/vendor` are read-only. You cannot `insmod` from shell.
- Host build note: `soong_build` can peak above 22 GB RSS on AOSP 17 and was
  OOM-killed in soong bootstrap (exit -1) until swap was added. Thalassa uses
  zram first, followed by `/swapfile-duo` (16 GiB) and `/swapfile-builds`
  (32 GiB). Both NVMe files have dedicated systemd swap units. Check
  `swapon --show` / `free -h` before building. Incremental Java/XML rebuilds
  should use Docker + `siso` (see `PROMPT.md` §3 and `SKILL.md`), not a full
  Soong/lunch regen.
- The graph step for 2805 exceeded the disposable builder's 28 GiB
  combined memory and swap limit. A 23 GiB RAM limit with 43 GiB
  combined worked for graph regeneration. The subsequent four-job
  image build used a separate container with 21 GiB RAM and up to
  39 GiB combined. Leave capacity for the host and other jobs.

---

## 1. Workspace / Build / Boot Recipes

### Key paths
- Recents and Gapless spanning · `kuu/builds/aosp-arm64-ab-gapps-17.0-20261228-kuu-refine05.img`
  (`9d174b4`, build `2026122805`, 4,571,824,128 bytes, kernel #183).
  SHA-256 `6f48b1811d38b6f9931d467cae3af43ffc1788cb36f4c3926f4e33911e8f42a5`.
  Checks and rollback details are in `<workspace>/scratch/refine05/`.
- Refinement image · `kuu/builds/aosp-arm64-ab-gapps-17.0-20261228-kuu-refine04.img`
  (`626274a`, build `2026122804`, 4,571,828,224 bytes, kernel #183).
  SHA-256 `77edd797cfbae60bec8d361cc00097b7866e3909df0abea6b645c3a0f80c62d7`.
  Checks are in `<workspace>/scratch/refine04/`.
- Power button correction · `kuu/builds/aosp-arm64-ab-gapps-17.0-20261228-kuu-hingeveil-power.img`
  (`7c8230a`, build `2026122803`, 4,571,738,112 bytes, kernel #183).
  SHA-256 `ec44ee952a2edf9b85f42322ea25a49d2c4be06ab4683b264db4f5aa45aa9ff0`.
  Checks and rollback details are in `<workspace>/scratch/hingeveil-power/`.
- HingeVeil image · `kuu/builds/aosp-arm64-ab-gapps-17.0-20261228-kuu-hingeveil.img`
  (`2f161a0`, build `2026122802`, 4,571,738,112 bytes, kernel #183).
  SHA-256 `5f124faddff8995e02cf3634f75eb2e51627096c55578c704fc5a3fefc13525a`.
  Private checks are in `<workspace>/scratch/hingeveil-rom/`.
- Development image · `kuu/builds/aosp-arm64-ab-gapps-17.0-20261228-kuu-polish.img`
  (`642a2dd`, build `2026122801`, 4,571,672,576 bytes, kernel #183).
  SHA-256 `15f2218abdc071b9e895f426409d560f9e52654f990f8194fe6a9178265581dc`.
  Private logs and checks are under `<workspace>/scratch/duo-polish/`.
- Kernel source: `<workspace>/kernel_sm8150_54`
  - branch `duo-5.4`, remote `duo` = `https://github.com/draumaz/kernel_microsoft_surfaceduo.git`
  - The local `duo-5.4` checkout at `a9b9964f2` contains the separate
    #181 SPMI experiment. Preserve it locally. The release line starts
    from `be5ef98d0` (#170) and adds `7af55ea67` (#182, read-only touch
    version), then `81869007a` (#183). The verified local release ref
    is `kuu-charger-183`. Check the remote and packaged boot before
    starting new kernel work. Do not push the experimental tip.
- Temporary power measurements in `scratch/alc179` (ALC) and
  `scratch/idle180` (NPU and Apps platform cache). See each README
  and the image-specific SHA-256 files. Exclude all diagnostic
  images, endpoints, user data and traces from packaging.
- Stock 4.14 reference tree: `<workspace>/kernel_microsoft_surfaceduo`
- ROM build system · `<workspace>/kuu`, working branch `dev-17`.
  Release branch `main-17`. The patched device product and
  `build/aosp.mk` must agree on the stable URL, variant and increasing
  build number. See [Kuu updates](KUU_OTA_PLAN.md).
- AOSP tree: `<workspace>/aosp`
- Packaged boot · `kuu/prebuilts/boot/5.4/boot.img` (#188)
  SHA-256 `044b426527b670aa8ed2c766beefa21015cc2b2c6f6b1e32d3ced603d8de8c3a`.
  Use the [packaging notes](../../prebuilts/boot/5.4/README.md) for provenance.
- Legacy #159 boot backup · `<workspace>/kernel_backups/boot_54_live_android.img`
  (kernel `5ac314f4c`, SHA-256
  `93286f251221df565cd7c8d2bd67f58ac266a2842c789713bbd0bfa414ab49bc`, previous image
  `boot_54_live_android.pre_uffd.img`, earlier
  `boot_54_live_android.pre_powerfix.img`, earlier
  `boot_54_live_android.pre_spihidfix.img`; earlier `boot_54_live_android.pre_chargingfix.img` sha256
  `8029bf6fd53e5b7376e581ca501561342122e6e8ba634c68e9f4b1f68cf1674c`; earlier `boot_54_live_android.prev_vp9crop.img` sha256 `c618051f5a331add4350f60badeea633f1ca39d66347bbbc96b688cac91ff78e`; prior pre-touchfix boot saved as
  `boot_54_live_android.pre_touchfix.img` sha256 `4dca3e3827dfb4942ba19329be10f7310934d88fe060332ec7d57bde3767c62c`;
  previous Duo-DE clean boot saved as
  `boot_54_duode_live_android.img` sha256 `5ee04c04...`. Previous clean boot
  saved as `boot_54_live_android.ec465d8a4.img` sha256 `2121a419...`; older
  backups
  `.pre_vencctrl.img` (`85b81e06...`), `.pre_fgspam.img` (`1775131f...`),
  `.pre_brightness.img` (`850a11f8...`), `.pre_batt.img`, `.pre_selinux.img`,
  `.pre_mic.img`, etc.)
- Boot ramdisk for repacks: extract from the current boot image with
  `aosp/system/tools/mkbootimg/unpack_bootimg.py` (or repack
  `kernel_backups/unpacked_boot/ramdisk`); `/tmp/live_54_rd.cpio.gz` is not
  persistent across host cleanup.
- **Local images** · Superseded test builds were retired on December 27.
  The earlier image entries below are historical. Check the contents of
  `kuu/builds/` before using any filename. The five compressed release
  archives matched their raw copies byte for byte.
- **Kuu system image v2026.12.27** · `kuu/builds/aosp-arm64-ab-gapps-17.0-20261227.img`
  (4,571,668,480 bytes), SHA-256
  `ae03899709438a371c108d704833d89eedf49f3ea7e140643294d41871926fac`. The archive in the same directory
  (1,866,377,692 bytes) has SHA-256
  `f58013168ba2a8ff4a3f5423a572792016a81d9bf09f6a59a9287eca0419e09e`. Both image copies passed
  `verify-image.sh`. The system passed the read-only filesystem and
  AVB checks. Compare these hashes before using any local copy.
- Local recovery pair from build `2026122702` in `scratch/kuu183/recovery`.
  Verify both files against `SHA256SUMS` before use. The #159 pair is
  separate in `scratch/kuu182/recovery`.
- Previous system image · `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261227-kuu-handledrop-front.img`
  SHA-256 `f7dbb7cb3d63daaeae2b1390a778b364c673bec6243bc3276b2ac73541956154`
  Both copies passed `verify-image.sh`. The staged copy passed a
  read-only ext4 check. Installed on `system_a` and verified on USB.
  Embedded boot remains #159.
- Retired: `aosp-arm64-ab-gapps-17.0-20261227-kuu-handledrop-rotation.img`
  SHA-256 `45aff3f8f3852eb71dace1ebeea10c6111034b68b3768b55bce9f5f8b12b72e0`
  Fixed rotation but could swap the window behind the visible tile.
- Retired: `aosp-arm64-ab-gapps-17.0-20261227-kuu-handledrop.img`
  SHA-256 `9a03689a86381d1af32be83288aa53a62e02fc54126c4ea0281c039760f6fa73`
  First app handle build. The preview can retain stale targets across rotation.
- Pre-handle baseline: `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261225-kuu-uffd.img`
  SHA-256 `a00e6091ababd4269f3789c68a547be94e7ed6f87acdabcdf4484e7431049f3d`
- Earlier system image: `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261225-kuu-powerfix.img`
  SHA-256 `0a8713b4a8be0a8b61fa2952d59109206bc2b30e8e9c9d797dc775e2056aba93`
- Earlier system image: `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-chargingfix.img`
  sha256 `b9eb8d1bbd80402f3c2b6ebae5a7956475074349239e8452d8e53dbb22d357a3`
  (built 2026-12-18 22:08 PST; `IMAGE_OK`; embeds boot `89702431...`;
  kernel `c43bbfb8c`; dirty-flashed via fastbootd to `system_a` with `/data`
  preserved and booted cleanly on `_a` with kernel `#142`).
  Previous system image:
  `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-noapphandle.img`
  sha256 `57e2f2b61c2d3fd04e9ef6d279e090f67aebe2f55a621ffca80019841ed5ed30`
  (built 2026-12-18 18:11 PST; `IMAGE_OK`; embeds boot `8029bf6f...`;
  includes `platform_frameworks_base/0029`–`0037`, Launcher3 `0013`–`0015`,
  PostureProcessor `0002`–`0004`, treble_app `0005`, `device_phh_treble/0043`,
  and `vendor_gapps/0006`; dirty-flashed to `system_a` via fastbootd with
  `/data` preserved and booted cleanly on `_a`; folded single-panel fullscreen
  app-handle removal visually verified; unfolded dual-panel verification
  pending). Previous image:
  `aosp-arm64-ab-gapps-17.0-20261218-kuu-autosplit.img` sha256 `44abbb23...`;
  earlier `deeplink.img` (`7b732c0a...`, built with deep-link auto-split only
  and superseded before flashing); previous
  `aosp-arm64-ab-gapps-17.0-20261218-kuu-spanlaunch.img` sha256 `ea68ab46...`;
  previous `hingespan.img` sha256 `29fc1a6b...`; previous `nopeek-hallfix.img`
  sha256 `12d21d40...`; previous `hinge300.img` sha256 `518836e5...`;
  previous `panels2.img` `88e0797f...`; previous `panels.img` `43e57c2b...`;
  previous `halfpanel6.img` `a4020f2b...`; released image
  `aosp-arm64-ab-gapps-17.0-20261215.img` sha256 `c6066d10...` (uploaded as
  `.img.xz` sha256 `9ed25c9f...` in release `v2026.12.15`); latest dogfood
  image: `aosp-arm64-ab-gapps-17.0-20261217-kuu-dogfood.img` sha256
  `c4bbffdd...`. Previous system backups:
  `system_54_pre_flashlight.img` (`7bdc7eae...`),
  `system_54_pre_selinux.img` (`c46cfe2d...`).
- Kuu rebrand system image (merged into `dev-17`): `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261215-kuu.img`
  sha256 `8b393f0c67b89eb382963387071b5bf958690dc897ca270fc1886c1b1ae69217`
  (built 2026-12-16 00:46 PST; `verify-image.sh` `IMAGE_OK`; embeds
  `5.4.302-kuu-5.4+` boot image `4dca3e38...`, matching WLAN module
  `2c2c4624...` under `/system/etc/modules/5.4.302-kuu-5.4+/`, V07 Pocket Kuu
  bootanimation `936f1d33...`, TrebleApp `Kuu Treble Settings` + V07-inspired
  icon, Settings `Kuu, based on Android 17`, and the default 400/320 density
  override).
- Kuu multi-split system image (2026-12-16): `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261216-kuu-multisplit7.img`
  sha256 `9f6eefe17e9c5c4bd993cac158fbbae9a8d02829d30f9de2decaf78e50b17364`
  (`IMAGE_OK`; embeds boot image `c618051f...`; flashed via fastbootd to
  `system_a` with `/data` preserved; previous `multisplit5.img` was
  `0718d2ad...`, `multisplit4.img` `09541b78...`, `multisplit.img`
  `f432afb2...`). Patches `platform_frameworks_base/0023` + `0024` + `0025`
  + `0026` and `platform_packages_apps_Launcher3/0011`:
  `0023` implements Duo nested multi-split (up to 4 panes: 3 panes = one full
  panel + the other split perpendicular, 4 panes = 2x2) gated by
  `persist.sys.phh.duo.multisplit` (default off; device currently set to `1`);
  triggers: drag onto a pane or app-handle split button -> split-select nests
  the chosen app into that pane; debug command
  `wm shell splitscreen moveToDuoPane <taskId> <basePosition> [extraFirst]`.
  `0024` fixes nested split counterpart resolution and hit-testing, positions
  Duo app handles/status-bar input layers/menus from task global bounds, fixes
  null `RemoteTransition` fullscreen exit, pins the panel divider to the hinge
  when spanned (non-interactive, hidden grabber), and adds per-panel nested
  divider handles in the pane gap (vertical drag in landscape, horizontal in
  portrait, independent ratios). `0025` adds the 25/50/75% snap positions and
  shrinks the nested divider handle to 40dp (vs 80dp app handles). `0026`
  refines the divider to rest at any ratio with 25/50/75% as magnetic snap
  points, 250ms stock kinetic fling animation, and drag-to-edge 100% pane
  dismissal (removes the disappearing pane's task, promotes the survivor);
  shows half-panel nested drop highlights at the actual split ratio;
  dragging an app into an already-nested panel replaces only the targeted
  half's task (base or extra) while evicting the old task to background; and
  publishes all visible nested task ids in the recents split pair.
  `platform_packages_apps_Launcher3/0011` isolates each split target in
  recents animation and maps nested panes to their fractional screen bounds,
  fixing taskbar/overview transparency flashing and stale pane sizing.
  Hardware-verified: 3/4-pane shell creation, portrait/landscape 2x2 bounds
  and rotation, app-handle split-select nested launch, closing an extra pane
  collapses to 3 panes, exiting split evicts extra tasks, all four app handles
  open the correct menu and drag without crash, fullscreen from base/extra
  nested panes exits split with the chosen task fullscreen, outer hinge
  divider pinned, nested divider handles drag independently and reflow on
  rotation; free ratio rest verified (35% -> top 0-597 / bottom 665-1800 on
  1800px panel), magnetic snap (25% -> 416/484; fling from 25% -> 50% ->
  866/934), nested 40dp handle vs 80dp app handle, half-panel drop highlight
  and pane-specific replacement verified for both top/base and bottom/extra
  halves (old task evicted, survivor preserved), 100% dismiss verified for
  extra pane (removed, base fills panel) and base pane (removed, surviving
  extra reparented full panel, split stays active), 3/4-pane taskbar/recents
  swipe recordings stable with no transparency flashing or stale pane size,
  overlays removed on split exit. Device restored to home,
  `accelerometer_rotation=1`, `user_rotation=0`.
  Pending: physical fold/unfold after the 0024/0025/0026 divider changes.
- Kuu dogfood system image (2026-12-17): `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261217-kuu-dogfood.img`
  sha256 `c4bbffdd76311eed5cf366b3c29cf92e126254f2b7a46b872cc25de3227bfddf`
  (`IMAGE_OK`; built on `dev-17` `f08d4e5` with embedded boot `8029bf6f...`;
  adds `platform_frameworks_base/0027` (SplashScreenView centers the splash
  icon in the right Duo panel using `DuoPanelGeometry` when unfolded
  spanned/gapless; unchanged folded/non-Duo), `0028` (SystemUI screen recorder:
  scans MediaCodecList for a decoder with real capabilities instead of legacy
  `OMX.qcom.video.decoder.avc`'s bogus 256x256 XML caps, guards
  `getSupportedFrameRatesFor`, checks an AVC encoder accepts the size, picks a
  valid AVC level, cleans up projection/recorder/temp files on start failure,
  and only records the RecordingContext on success so no empty video is saved),
  and `platform_packages_apps_Launcher3/0012` (gesture-nav overview enter uses
  `EMPHASIZED_DECELERATE`/`FAST_OUT_SLOW_IN`/`LINEAR` instead of
  `OVERSHOOT_1_2`; `OVERVIEW_SLIDE_IN_DURATION` 380 -> 480 ms; overview settle
  velocity 0.8 -> 0.4 dp/ms). Flashed via fastbootd to `system_a` (`/data`
  preserved) and hardware-verified on device: cold-start Settings splash icon
  centroid at x=2108/2784 (right-panel center = 2109; no longer on the hinge),
  QS Screen record at 2784x1800@30 produced a valid H.264 MP4 (31.4 s, 98
  frames, 3.1 MB) with no error notifications and `dumpsys media_projection`
  null after stop, and Launcher overview transition logged
  `onStateTransitionStart/End: Overview` 08:59:54.602 -> 55.148 (~546 ms,
  380 ms before). Pending human feel-check of the real swipe-up-and-hold
  gesture and folded-device splash check.
- Duo nested-split taskbar/recents backdrop fix (2026-12-17, committed, built,
  flashed, hardware-verified): kuu commit `2fbfc34` (pushed to
  `origin/dev-17`), AOSP `frameworks/base` commit `9620bc1fb`, exported patch
  `kuu/patches/duo/platform_frameworks_base/0029-Duo-keep-nested-split-backdrop-black-during-taskbar-.patch`.
  Root cause: the nested divider window (`DuoNestedDividerView` in
  `StageCoordinator.java`) drew only the white handle on a transparent
  `TYPE_NAVIGATION_BAR_PANEL` window and the split panes had no persistent
  black surface behind them; when the transient-taskbar swipe started the
  recents gesture, the stage dim layers were hidden/transformed and the pane
  leashes were rounded, so wallpaper showed through the pane gap around the
  nested handle and around the display corners until the gesture cancelled on
  finger lift. Change: add an opaque black color layer (`"Duo nested backdrop"`,
  layer `-1`) parented to the task display area leash
  (`mRootTDAOrganizer.getDisplayAreaLeash(mDisplayId)`) below all tasks while
  any Duo pane is nested; `updateDuoNestedDividers()` now also calls
  `updateDuoNestedBackdrop()`, gated on
  `isDuoMultiSplitEnabled() && mSplitLayout != null && mSplitRootTaskInfo != null
  && isSplitActive() && isSplitScreenVisible() && !mKeyguardActive &&
  isDuoNestedActive()` (deliberately not `mSplitRootTaskInfo.isVisible`, so it
  stays up through taskbar/recents gestures); `removeDuoNestedDividers()`
  releases it via `releaseDuoNestedBackdrop()`. Also give
  `DuoNestedDividerView` `setBackgroundResource(R.color.split_divider_background)`
  so the handle strip is black independently of the backdrop. Built
  `systemimage` at 14:52 (239 steps, 28m35s) into
  `aosp/out/target/product/tdgsi_arm64_ab/system.img` and flashed to the device
  (build date 22:24 UTC 2026-12-17; live `dumpsys SurfaceFlinger` shows
  `Duo nested backdrop#175` as the first child of `DefaultTaskDisplayArea#9`);
  before/mid/after taskbar-gesture screenshots on a 3-pane split (left full
  pane + right Kestrel/YouTube) show the nested strip/backdrop staying dark
  with no wallpaper peeking around the handle or display corners. That
  intermediate image was superseded by `halfpanel5.img` below, which includes
  `0029` + `0030` and is recorded in `kuu/builds/`.
- Kuu nested-split drop fixes system image (2026-12-17): `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261217-kuu-halfpanel5.img`
  sha256 `fa4b70fea687396f5e8959eca9fffe2a722485535a0389919acb80c3065184c6`
  (`IMAGE_OK`; build date 03:06:54 UTC 2026-12-18; embeds boot `8029bf6f...`;
  includes `platform_frameworks_base/0029` and `0030`). Patch `0030`
  (`kuu/patches/duo/platform_frameworks_base/0030-Duo-whole-panel-nested-replacement-and-existing-task.patch`,
  kuu commit `d774871`, AOSP `frameworks/base` commit `61a1cf408`) adds a
  20% center-band whole-panel replacement target for nested Duo panels with
  matching full-panel highlight, accessibility label, controller wrappers,
  and delayed old-task eviction so replacing both panes no longer dismisses
  the split; makes nested divider windows `FLAG_NOT_TOUCHABLE` during drags
  so center drops reach `DragLayout`; and handles drops of apps already open
  in split stages (same-panel half swap, cross-panel task swap/move, source
  panel collapse when moving an extra-pane task, and `allowExistingTask`
  relocation), suppressing collapse during pending pane swaps. Dirty-flashed
  via fastbootd to `system_a` (`/data` preserved); post-flash boot verified
  `sys.boot_completed=1`, slot `_a`, kernel `5.4.302-kuu-5.4+`, no crash-log
  entries. Manual UI retest of whole-panel center drops and drops of apps
  already open in split panes is still pending.
- Kuu nested-split divider layering fix image (2026-12-17): `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261217-kuu-halfpanel6.img`
  sha256 `a4020f2be713b9585e1e740ea5d5693ce27e9e2b8f20328ca0451a8ba723978a`
  (`IMAGE_OK`; built 23:06 PST; includes `0029` + `0030` + `0031`). Patch
  `0031` (`patches/duo/platform_frameworks_base/0031-Duo-keep-nested-split-dividers-below-system-UI.patch`,
  kuu commit `af95aab`, AOSP `frameworks/base` commit `15bdb24c9`) creates the
  nested divider window as `TYPE_APPLICATION_OVERLAY` (layer 11) instead of
  `TYPE_NAVIGATION_BAR_PANEL` (layer 25), keeping the divider above app panes
  but below the status bar, notification shade/QS, IME, and other system
  overlays; adds an optional `windowType` override to
  `AdditionalSystemViewContainer`; and tracks overview visibility through
  `ShellController`'s `OverviewVisibilityChangeListener` in
  `SplitScreenController` to hide the nested dividers/backdrop while Launcher
  overview is visible. Dirty-flashed via fastbootd to `system_a` (`/data`
  preserved) and booted cleanly. Hardware-verified: `dumpsys window` shows the
  divider at `mBaseLayer=111000` below `StatusBar` (151000) and
  `NotificationShade` (171000); QS expanded screenshot has no divider strip;
  pressing recents removes the `Duo nested divider` window and recents has no
  leftover black strip/white handles; divider drag still works
  (`[0,866][1358,934]` -> `[0,1213][1358,1281]` and back); pressing back hides
  overview and restores the divider window. Manual UI retest of the `0030`
  whole-panel/split-app drop paths is still pending.
- Kuu per-panel launch system image (2026-12-18): `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261217-kuu-panels.img`
  sha256 `43e57c2b6c8567360c0460642f375c13a6672d2d304d184d6e69524ecf2c1e41`
  (`IMAGE_OK`; includes `0029`–`0032` and Launcher3 `0013`). Patches:
  `platform_frameworks_base/0032-Duo-enable-and-harden-per-panel-DisplayArea-launch-r.patch`
  (AOSP `frameworks/base` `8d74d5145`, kuu commit `fe155f3`) and
  `platform_packages_apps_Launcher3/0013-Duo-use-per-panel-DisplayArea-launches-instead-of-fo.patch`
  (AOSP Launcher3 `39f80bc`). `DuoDisplayAreaPolicyProvider.panelsEnabled()`
  now defaults on for Duo with `persist.debug.phh.duo.disable_panels` kill-switch
  (and `persist.sys.phh.duo.panels` opt-out); `panelForLaunch` rejects
  non-standard/no-display/pinned/non-default-display launches, removes the
  CATEGORY_LAUNCHER requirement so deep shortcuts with source bounds route,
  allows undefined activity type for new records, and accepts tokenless
  taskbar launches from the home package when no split/spanned task is visible.
  `LaunchParamsUtil` runs panel routing before the launchDisplayId fallback so
  Launcher's `launchDisplayId=0` cannot bypass panels. Launcher3
  `ActivityOptionsWrapper` skips the legacy freeform/display-wide bounds
  override on unfolded Duo while still calling `goToState(NORMAL)` to close
  AllApps/overview; Taskbar sets
  source bounds from the tapped icon and leaves fullscreen launches as
  `WINDOWING_MODE_UNDEFINED` for panel routing. Dirty-flashed via fastbootd to
  `system_a` (`/data` preserved) and booted cleanly. Hardware-verified: policy
  active (`Panel0Tasks` `[0,0][1350,1800]`, `Panel1Tasks`
  `[1434,0][2784,1800]`); tapping Wikipedia on left opened it in `Panel0Tasks`
  while Launcher stayed interactive on the right; tapping right Taskbar YouTube
  opened it in `Panel1Tasks` while Wikipedia stayed left; Home minimized only
  the focused panel; portrait rotation snapped Panel1 top `[0,0][1800,1350]`
  and Panel0 bottom `[0,1434][1800,2784]` with the open app resized; Recents
  overview displayed above both panels; kill-switch restored legacy spanned
  fullscreen. Still pending manual verification: folder/AllApps/deep shortcut
  entry points, non-resizable/PIP/lockscreen, physical folded single-screen,
  and nested multi-split regression.
- Kuu panels recents-focus fix image (2026-12-18): `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-panels2.img`
  sha256 `88e0797ffef58279ba363a817df22ae7ee207e5a10cd813e3e66c11f93cc11e0`
  (`IMAGE_OK`; built 00:25 PST; includes `0029`–`0033` + Launcher3 `0013`).
  Patch `0033`
  (`patches/duo/platform_frameworks_base/0033-Duo-keep-recents-focus-on-launcher-during-panel-gest.patch`,
  kuu commit `00eb830`, AOSP `frameworks/base` `a2b47603f`) fixes the
  dismiss-to-desktop/recents gesture glitch: `ActivityTaskManagerService.
  focusTopTask()` now asks `DuoDisplayAreaPolicyProvider.getFocusTopTask()` to
  prefer the top visible/focusable leaf task in `DefaultTaskDisplayArea`
  (Launcher/Recents) instead of the global top-to-bottom search picking a
  visible panel app and yanking focus back mid-gesture; falls back to the
  original display-wide search if none exists. Hardware-verified: swipe-up from
  focused right YouTube minimized only Panel1 while Wikipedia stayed left;
  swipe-up from focused left Wikipedia minimized Panel0 and focused Launcher
  home; Recents overview still opens above both panels; no bounce/stuck glitch.
  Dirty-flashed via fastbootd to `system_a` (`/data` preserved) and booted
  cleanly.
- Kuu hinge300 posture system image (2026-12-18): `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-hinge300.img`
  sha256 `518836e59338513c533522bcdd0b1160c351d6e965c17d402bc54484034f0e2a`
  (`IMAGE_OK`; built 00:41 PST; includes `0029`–`0033`, Launcher3 `0013`, and
  PostureProcessor `0002`). Patch
  `packages_thain_services_PostureProcessor/0002-Duo-power-second-panel-on-at-300-degrees-while-unfol.patch`
  (kuu commit `8bf242d`, AOSP PostureProcessor `6a90823`) adds an angle-based
  dual-screen override on Duo 1 in Automatic mode: promote Brochure/Flip
  single-screen postures when hinge opens to <=300° (`persist.sys.phh.duo.dual_on_angle`,
  default 300), ignore single-screen posture updates while promoted below
  330° (`persist.sys.phh.duo.dual_off_angle`, default 330), demote at >=330°,
  and clear promotion on firmware Book/Flat, hall close, or leaving Automatic.
  Tent/Ramp stay single-screen, peek (<50°) untouched, and both hinge sensor
  registrations use `SENSOR_DELAY_UI`. Dirty-flashed via fastbootd to
  `system_a` (`/data` preserved) and booted cleanly; user confirmed the hinge
  behavior looks great on the flashed 300° build.
- Kuu no-app-handle + deep-link auto-split system image (2026-12-18): `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-noapphandle.img`
  sha256 `57e2f2b61c2d3fd04e9ef6d279e090f67aebe2f55a621ffca80019841ed5ed30`
  (`IMAGE_OK`; built 18:11 PST; includes `0029`–`0037`, Launcher3
  `0013`–`0015`, PostureProcessor `0002`–`0004`, treble_app `0005`, device
  `0043`, vendor_gapps `0006`). `platform_frameworks_base/0036` (AOSP
  `frameworks/base` `4aeb64c05`) adds Shell external-launch/deep-link
  auto-split in `StageCoordinator.handleRequest()`: when split is inactive and
  a standard fullscreen app launches over a focused fullscreen standard app
  spanning both unfolded Duo panels, it selects the previous top task by
  focus/lastActiveTime across all tasks (excluding the trigger, so Home/Recents
  launches do not split with stale background tasks), requires different
  packages/tasks, moves the trigger task to the side stage at
  `SPLIT_POSITION_BOTTOM_OR_RIGHT`/`SNAP_TO_2_50_50` and the previous top task
  to main via `prepareEnterSplitScreen`, and sets
  `TRANSIT_SPLIT_SCREEN_PAIR_OPEN` on the enter transition. This covers deep
  links even when the browser task already exists (Android keeps its original
  `MAIN` baseIntent when a VIEW intent reuses the task); launching from Home
  stays fullscreen. `platform_frameworks_base/0037` (AOSP `frameworks/base`
  `530a03156`) hides the stock top-centre app handle on all Duo tasks
  (fullscreen and split) by making
  `SplitScreenUtils.shouldHideAppHandleInSplitPortrait()` return true on
  Surface Duo, and suppresses the drag force-show bypass plus stale
  handle/manage-windows menus in `DefaultWindowDecoration`,
  `DesktopModeWindowDecoration`, and `AppHandleController`; nested divider
  handles remain unchanged. Dirty-flashed via fastbootd to `system_a`
  (`/data` preserved), booted cleanly on slot `_a` (`5.4.302-kuu-5.4+`, no
  crash logs). Hardware-verified in folded single-panel mode: fullscreen apps
  have no top-center app handle. Pending unfolded dual-panel check: split
  panels have no app handles and reused-Firefox deep-link launch from Kestrel
  enters hinge-pinned split (previous pre-fix build verified fresh-Firefox
  Kestrel link tap -> main left `[0,0][1358,1800]`, side right
  `[1426,0][2784,1800]`, divider `[1358,0-1426,1800]`; old reused-task build
  missed split, fixed in `4aeb64c05`).
- Kuu auto-split on second app system image (2026-12-18): `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-autosplit.img`
  sha256 `44abbb2389b9ae835d21bf9b0f9b9d4296c8e6d8b0424af83cd8a0a78d6a4bee`
  (`IMAGE_OK`; built 16:26 PST; includes `0029`–`0035`, Launcher3
  `0013`–`0015`, PostureProcessor `0002`–`0004`, treble_app `0005`, device
  `0043`, vendor_gapps `0006`). Launcher3 `0015` (AOSP `07a8bdd`) adds auto
  Duo split in `TaskbarActivityContext`: when the top task is a fullscreen
  standard app spanning both panels (geometry-gated, default display, not
  home/recents, not overview or split-select, non-promise, current user), a
  Taskbar tap on another app launches into split instead of replacing it.
  Paths cover new app intents (`SystemUiProxy.startIntentAndTask`), deep
  shortcuts (`startShortcutAndTask`, `LauncherApps.getShortcutIntent`
  fallback), and running single tasks (`startTasks`), always with the current
  task in main, the summoned app in the side stage at
  `SPLIT_POSITION_BOTTOM_OR_RIGHT` and `SNAP_TO_2_50_50`; existing
  `SplitLayout.isDuoHingePinned` pins/locks the divider at the hinge. Same
  package, other profiles, promise icons, home/recents, overview, and
  non-spanned/fullscreen top tasks keep existing launch behavior.
  Hardware-verified: Wikipedia fullscreen spanned `[0,0][2784,1800]`;
  tapping KittyTune in the in-app Taskbar split the display with Wikipedia
  main left `[0,0][1358,1800]`, KittyTune side right `[1426,0][2784,1800]`,
  divider `Rect(1358,0-1426,1800)` at the hinge with no visible handle
  (`StageCoordinatorSplitDivider focused=false`); repeated test with Firefox
  spanned and KittyTune summoned also entered split via
  `startIntentAndTask`. Pending: deep-shortcut hardware test and running-task
  `startTasks` hardware path (logic covered).
- Kuu default spanning-launch system image (2026-12-18): `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-spanlaunch.img`
  sha256 `ea68ab46ede239e05b9ddcde980245e6628569c66dcf241a29c364887cfd57af`
  (`IMAGE_OK`; built 15:59 PST; includes `0029`–`0035`, Launcher3
  `0013`–`0014`, PostureProcessor `0002`–`0004`, treble_app `0005`, device
  `0043`, vendor_gapps `0006`). `platform_frameworks_base/0035` (AOSP
  `351e380bf`) reverts the per-panel launch default: `panelsEnabled()` is
  opt-in only (`persist.sys.phh.duo.panels`/`persist.debug.phh.duo.panels`,
  default false), `panelForLaunch` and its helpers are removed from
  `DuoDisplayAreaPolicyProvider`, and `LaunchParamsUtil` no longer calls it, so
  normal launches resolve to `DefaultTaskDisplayArea` spanning the display.
  Launcher3 `0014` (`f2d8827`) changes `ActivityOptionsWrapper` and
  `TaskbarActivityContext` to use geometry-based unfolded-Duo detection and
  leave single-app launches at default fullscreen (no legacy freeform
  one-panel bounds), removing the panel-routing property checks. The hinge
  span drop feature from `0034` remains active for split/nested states.
  Hardware-verified: boot shows only `DefaultTaskDisplayArea`
  (`Panel0Tasks`/`Panel1Tasks` absent); tapping home workspace Wikipedia and
  hotseat Kestrel opens fullscreen `[0,0][2784,1800]`; taskbar drag to left
  creates split, and hinge drag then exits split and opens Beeper fullscreen
  `[0,0][2784,1800]`. Device restored to Home, no crash logs.
- Kuu drag-to-hinge span system image (2026-12-18): `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-hingespan.img`
  sha256 `29fc1a6be05800f6c995d8e1a9a261a2ae52d4e971f4b664c4a7a218e1ed5853`
  (`IMAGE_OK`; built 14:37 PST; includes `0029`–`0034`, Launcher3 `0013`,
  PostureProcessor `0002`–`0004`, treble_app `0005`, device_phh_treble `0043`,
  vendor_gapps `0006`). `platform_frameworks_base/0034` (AOSP `e46f4d044`)
  adds a highest-priority 20% center/hinge band `TYPE_DUO_SPAN` target in
  `SplitDragPolicy` on unfolded two-panel Duo displays, with both-panel
  highlight and accessibility announcement in `DragLayout`. Dropping a task,
  shortcut or pending intent (or a fullscreen drop on unfolded Duo) exits and
  clears any Shell split/nested sub-panels, then launches fullscreen into
  `DefaultTaskDisplayArea` with `launchTaskDisplayArea` token, fullscreen
  windowing and `reparentLeafTaskToTda`; `SplitScreenController` exposes
  `isDuoSpannedDisplay` and `startDuoSpannedTask/Intent/Shortcut`. Nested
  panel center replacement and half-panel targets remain outside the hinge
  band. Hardware-verified: dragging from the taskbar to the hinge from
  fullscreen launched the app spanning `[0,0][2784,1800]`; from a 2-pane
  Shell split with an existing task exited split (`SplitRoot` invisible) and
  brought that task full-display; from a 3-pane nested split (`duo_side_extra`
  active) reparented/evicted the extra pane, removed the `Duo nested divider`
  overlay, and launched the new app full-display. Unit tests cover hinge hit
  geometry, task/shortcut/intent dispatch, nested-panel coexistence, and
  unfolded-Duo fullscreen drops. Not yet hardware-tested: shortcut drag path
  (unit-tested) and 4-pane nested replacement (shares the 3-pane removal path).
- Kuu no-Peek + Hall-spam fix system image (2026-12-18): `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-nopeek-hallfix.img`
  sha256 `12d21d40226b897184ea12566316c1714625b30e6cd4e48d758f48a90641e333`
  (`IMAGE_OK`; built 08:03 PST; includes `0029`–`0033`, Launcher3 `0013`,
  PostureProcessor `0002`–`0004`, treble_app `0005`, device_phh_treble `0043`,
  vendor_gapps `0006`). Peek removal:
  `packages_thain_services_PostureProcessor/0003` deletes PeekController,
  RotatedLayout, PeekNotificationListenerService, ListenerNotificationSource,
  BatteryBoxView, peek layouts/drawables/attrs, manifest listener entry,
  constraintlayout/coroutines static libs, and all service peek hooks while
  preserving Closed/Peek enum mappings, composition=2, screen on/off receiver,
  posture lock, hall wake/sleep, and hinge forwarding;
  `treble_app/0005` removes the Peek settings UI/property hook (rebuilt signed
  TrebleApp.apk copied to vendor/hardware_overlay); `device_phh_treble/0043`
  and `vendor_gapps/0006` drop `com.thain.duo` from default notification
  listener access. Hall dedup:
  `packages_thain_services_PostureProcessor/0004` uses nullable previous Hall
  state (first-event-safe for boot-open/boot-closed), ignores duplicate
  identical Hall events, de-duplicates `MSG_TURN_OFF_SENSORS`, lowers Hall
  registration to `SENSOR_DELAY_NORMAL`, deterministically picks the non-wakeup
  `microsoft.sensor.hall_effect` sensor, and cleans up hinge registration/handler
  in `onDestroy()`. Hardware-verified: closed 36s produced exactly one
  `hall value: 1 -> 0` and one `0 -> 1` on reopen with zero repeated close
  spam; cracked <50° produced no Peek overlay; no Peek service in package;
  TrebleApp/overlay configurations exclude Peek/com.thain.duo. Dirty-flashed
  the final image via fastbootd to `system_a` (`/data` preserved) and booted
  cleanly. Note: existing `/data/system/notification_policy.xml` still contains
  the old approved listener component and NotificationManagerService reflects
  it back into secure `enabled_notification_listeners`; the removed service
  only causes a one-time "service not found" warning per boot/rebind, and a
  fresh `/data` will not have it.
- Kuu VP9 drain-fix system image (2026-12-16): `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261216-kuu-batteryfix.img`
  sha256 `3f5306c3c46901f69a08d64e1a083dc4683e9aa3c0f99cd3595b0c94c4657158`
  (`IMAGE_OK`; built on `dev-17` `2da3b75`, so it includes the multi-split
  patches `0023`-`0026` + Launcher3 `0011`; embeds the VP9 crop-fix boot image
  `8029bf6f...` from kernel `4a60ad557`). Flashed via fastbootd to `system_a`
  with `/data` preserved; `rw-system.sh` auto-installed `8029bf6f...` to
  `boot_a` (one reboot) and a subsequent normal reboot comes up on
  `5.4.302-kuu-5.4+ #140`. Post-flash YouTube 1080p verification: IL logs
  `Read FBD crop from output extra data` (216), 0 reserved-field crops, 0
  `Wrong cropped rect` / ACodec errors, 1 initial `PORT_RECONFIG` crop event,
  `persist.sys.phh.duo.multisplit` still 1.
- Kuu dogfood system image (2026-12-16): `<workspace>/kuu/builds/aosp-arm64-ab-gapps-17.0-20261216-kuu.img`
  sha256 `ad9360ab365142be2655a2fbf6a75164a533e7792780fc08ec44ca2e4b4eea08` (built 2026-12-16 05:00 PST; `verify-image.sh`
  `IMAGE_OK`; embeds boot image `c618051f...`, rotation-pause overlay,
  Settings updater target, and kernel `a05ac72f1`; flash pending USB).
- Ramdisk for repack: `/tmp/live_54_rd.cpio.gz`
- Device DTB built from source: `kernel_sm8150_54/out/arch/arm64/boot/dts/qcom/sm8150-v2.dtb`
- Stock dtbo dump (decompiled): `/tmp/dtbo4_dv_b.dts` (binary `/tmp/dtbo4.dtb`)
- Stock 4.14 base DTB (base only, no dtbo): `<workspace>/kernel_backups/unpacked_boot/dtb11_sm8150_v2.dtb`
- Listener: `/tmp/duo_listen_boot.sh` (stopped now that boot_a is persistently
  flashed with 5.4; it was used for non-destructive test boots and captures to
  `/tmp/duo_captures/<boot_id>_{early,wait,final,touch}/`, log
  `/tmp/duo_listener.log`)
- Staged Wi-Fi module dir: `<workspace>/kernel_backups/modules_5.4.302-kuu-5.4+/`
  and tracked `kuu/prebuilts/modules/5.4.302-kuu-5.4+/qca_cld3_wlan.ko`
  (rebuilt at `6ec367ee5` with vermagic `5.4.302-kuu-5.4+`, sha256
  `2c2c4624b81ac80b4b07974093d49def564ef0e536e1b5a5d8e3bf1e4531e225`;
  previous module hash was `8e9de1bf...`)

### Build kernel Image
```bash
export PATH="<workspace>/aosp/prebuilts/clang/host/linux-x86/clang-r547379/bin:<workspace>/kernel_toolchains/aarch64-linux-android-4.9/bin:$PATH"
cd <workspace>/kernel_sm8150_54
nice -n 10 make -j4 O=out ARCH=arm64 CC=clang LLVM_IAS=1 \
  CROSS_COMPILE=aarch64-linux-android- \
  AR=llvm-ar NM=llvm-nm OBJCOPY=llvm-objcopy OBJDUMP=llvm-objdump STRIP=llvm-strip \
  HOSTCFLAGS="-DOPENSSL_IS_BORINGSSL" Image qcom/sm8150-v2.dtb
```
Note: `make Image` alone does **not** rebuild the DTB. Use the explicit target
`qcom/sm8150-v2.dtb` (not `arch/arm64/boot/dts/...`, which double-prefixes).

### Repack boot image
```bash
python3 <workspace>/aosp/system/tools/mkbootimg/mkbootimg.py \
  --kernel <workspace>/kernel_sm8150_54/out/arch/arm64/boot/Image \
  --ramdisk /tmp/live_54_rd.cpio.gz \
  --dtb <workspace>/kernel_sm8150_54/out/arch/arm64/boot/dts/qcom/sm8150-v2.dtb \
  --cmdline "console=ttyMSM0,115200n8 earlycon=msm_geni_serial,0xa90000 androidboot.hardware=surfaceduo androidboot.hardware.platform=qcom androidboot.console=ttyMSM0 androidboot.memcg=1 lpm_levels.sleep_disabled=1 video=vfb:640x400,bpp=32,memsize=3072000 msm_rtb.filter=0x237 service_locator.enable=1 swiotlb=2048 loop.max_part=7 androidboot.usbcontroller=a600000.dwc3 androidboot.selinux=permissive kpti=off buildvariant=user" \
  --base 0x00000000 --kernel_offset 0x00008000 --ramdisk_offset 0x01000000 \
  --tags_offset 0x00000100 --dtb_offset 0x01f00000 \
  --pagesize 4096 --os_version 11.0.0 --os_patch_level 2023-08 \
  --header_version 2 -o /tmp/boot_54_live_android.new.img
mv -f /tmp/boot_54_live_android.new.img <workspace>/kernel_backups/boot_54_live_android.img
```
**Persistent install (final)**: Surface Duo's bootloader fastboot blocks
direct `fastboot flash boot_a` (`Error flashing partition : Device Error`),
but **fastbootd** allows it. Flash both persistent partitions from Android:
`adb -s <serial> reboot fastboot`, wait for `is-userspace: yes`,
`fastboot -s <serial> flash boot_a kernel_backups/boot_54_live_android.img`
and `fastboot -s <serial> flash system kuu/builds/<img>`, then
`fastboot -s <serial> reboot`. Verified: device now boots straight to 5.4
on cold/normal reboot (no `fastboot boot` / listener needed). Non-destructive
test boot still works with `adb reboot bootloader` + `fastboot boot`; note
flashing boot_a in bootloader mode fails/wedges fastboot (power-cycle to
recover), so use fastbootd. Boot takes ~32-41s from reboot to ADB online; full
boot completed ~14s later. System image flashing via fastbootd ~2 min sibling.

### Build ROM system image
```bash
cd <workspace>/aosp
export ALLOW_MISSING_DEPENDENCIES=true
source build/envsetup.sh
lunch treble_arm64_bgN-cp4a-user
nice -n 10 m -j4 systemimage
```
Incremental build takes ~8+ min if ninja is valid; after AOSP source/init patch
changes with soong analysis it took ~18-30 min. If soong fails during bootstrap
with `exit=-1`, check `journalctl -k` for OOM and free/add swap first.

### Build Wi-Fi module (only this module)
```bash
nice -n 10 make -j4 O=out ARCH=arm64 CC=clang LLVM_IAS=1 \
  CROSS_COMPILE=aarch64-linux-android- \
  AR=llvm-ar NM=llvm-nm OBJCOPY=llvm-objcopy OBJDUMP=llvm-objdump STRIP=llvm-strip \
  HOSTCFLAGS="-DOPENSSL_IS_BORINGSSL" M=drivers/staging/qcacld-3.0 modules
```
Takes ~4–6 minutes. Output:
`out/drivers/staging/qcacld-3.0/wlan.ko` (12 MB). Vermagic for current config:
`5.4.302-kuu-5.4+ SMP preempt mod_unload modversions aarch64`.
The `+` comes from `scripts/setlocalversion --short` because HEAD is not at an
exact annotated tag (it is not caused by a dirty tree), so a clean tree keeps
the same uname/module vermagic. Rebuilt at final HEAD `acd671814`; output sha256
`8e9de1bf3b2fc2fda5f117198ab59e0ed6f22bcd3b38955e2f78bbe00500800b` is identical
to the staged copies:
- `<workspace>/kernel_backups/modules_5.4.302-kuu-5.4+/qca_cld3_wlan.ko` (and `wlan.ko`)
- `<workspace>/aosp/vendor/surface/prebuilts/modules/5.4.302-kuu-5.4+/qca_cld3_wlan.ko`

---

## 1.1 5.4 Kernel Packaging & First-Boot Auto-Install (important)

The 5.4 kernel is now **packed inside the system image** and installed by the ROM
itself; users only dirty-flash `system` via fastbootd (no separate
`fastboot flash boot_a` step).

**Why a first-boot write is needed:** the release artifact is a `system.img`
(logical `system_a` in `super`). The Surface Duo bootloader loads the kernel +
ramdisk + DTB from the physical `boot_a` partition before `/system` exists, so
flashing `system.img` alone cannot directly replace `boot_a`. The ROM therefore
embeds the matched boot image in `/system` and writes it to `boot_a` on first
boot.

**Packaging/build flow (Kuu `405103d`):**
- Tracked boot image: `kuu/prebuilts/boot/5.4/boot.img` (sha256
  `93286f251221df565cd7c8d2bd67f58ac266a2842c789713bbd0bfa414ab49bc`), same
  bytes as `kernel_backups/boot_54_live_android.img`.
- `kuu/prebuilts/boot/5.4/README.md` + `skills/kuu-system-image-build/scripts/stage-boot-image.sh`
  stage it to `aosp/vendor/surface/prebuilts/boot/5.4/boot.img` and generate
  `boot.img.sha256`.
- `patches/duo/vendor_surface/0003-Duo-package-5.4-boot-image-in-system-image.patch`
  adds `PRODUCT_COPY_FILES` in `vendor/surface/config.mk` mapping those files to
  `/system/etc/duo/boot.img` and `/system/etc/duo/boot.sha256`.
- `patches/duo/device_phh_treble/0038-Duo-install-5.4-boot-image-from-system-image-on-first.patch`
  extends `rw-system.sh` (runs `on post-fs` as root in `phhsu_daemon`).
- `verify-image.sh` fails unless `/system/etc/duo/boot.img` matches
  `EXPECTED_BOOT=8029bf6f…` and `boot.sha256` matches.
- When updating the kernel: rebuild boot image, update
  `kuu/prebuilts/boot/5.4/boot.img`, update `EXPECTED_SHA` in
  `stage-boot-image.sh`, `EXPECTED_BOOT` in `verify-image.sh`, and the release
  notes/boot hash in docs, then rebuild/re-verify the system image.

**Runtime behavior (`rw-system.sh`):**
1. Gate: `ro.hardware=surfaceduo` (Duo 1 only; Duo 2 untouched) and
   `/system/etc/duo/boot.img` exists.
2. Reads target sha from `/system/etc/duo/boot.sha256` (fallback: hash image).
3. Chooses marker path: `/metadata/duo_boot_sha256` (fallback `/data/misc/duo_boot_sha256`).
   If marker equals target sha, does nothing — this intentionally preserves a
   manually flashed stock 4.14 fallback or custom boot image.
4. Finds active slot partition: `ro.boot.slot_suffix`, checks
   `/dev/block/by-name/boot<slot>` (then `/dev/block/bootdevice/by-name/...`,
   then `kernel<slot>`, then `find /dev/block ... | grep by-name`).
5. Hashes first `boot.img` bytes of the partition; if already matching, writes
   the marker (no reboot). If different, `dd if=/system/etc/duo/boot.img
   of=<part> bs=4096`, `sync`, re-hashes to verify, writes marker, logs
   `duo_boot: installed 5.4 boot image to <part>; rebooting` to `/dev/kmsg`,
   and triggers one reboot via `setprop sys.powerctl reboot`.
6. On Surface Duo 1 stock 4.14 fallback: SELinux is enforcing (stock cmdline has
   no `androidboot.selinux=permissive`), but `phhsu_daemon` already has
   `dev_type:blk_file rw_file_perms` and `file_type` rw permissions in
   `sepolicy/su.te`, so the write/marker works; then the one automatic reboot
   lands directly on 5.4.
7. Expected test flow: dirty-flash `system.img` only on a device already on 5.4
   with matching boot -> no rewrite/no reboot, marker recorded; dirty-flash
   `system.img` plus temporary `stock_boot_a.img` -> stock 4.14 boots once,
   writes 5.4 to `boot_a`, reboots once into 5.4, `/data` untouched. Recovery
   if anything fails: fastbootd flash `boot_54_live_android.img` (5.4) or
   `stock_boot_a.img`; neither touches `/data`; never flash `dtbo_a`/`-w`.

---

## 2. Current Verified State (final live boot: clean `2f72bb9ce` + system `c6066d10`, 5.4 auto-install + folded-left camera fix verified)

- **Kuu rebrand build ready (merged into `dev-17`, 2026-12-16 00:46 PST):**
  `aosp-arm64-ab-gapps-17.0-20261215-kuu.img`
  (sha256 `8b393f0c67b89eb382963387071b5bf958690dc897ca270fc1886c1b1ae69217`)
  built and verified `IMAGE_OK`; kernel/boot `5.4.302-kuu-5.4+`
  (`4dca3e38...`), module path `5.4.302-kuu-5.4+` (`2c2c4624...`), V07 Pocket
  Kuu boot animation (`936f1d33...`), rebranded TrebleApp/Settings strings and
  icon. Not flashed yet; waiting for user test before merge/release.

- **Volume Up button fixed (verified live)**: `spmi-gpio` `volume_up` IRQ
  (`spmi-gpio` hwirq 5, apid 262/ppid 0xc5) now fires reliably. Root cause:
  `of_platform_populate()` on the pinctrl DT node eagerly mapped its DT
  `interrupts` resources into the parent SPMI PMIC arbiter domain as standalone
  virqs; when gpiolib later created the hierarchical gpio irq for the same
  hwirq, `irq_domain_insert_irq()` could not replace the existing radix-tree
  entry, so the arbiter chained handler resolved the IRQ to the unused DT
  mapping and never called gpio-keys. Fix `2ca981b22` disposes those unused
  platform IRQ mappings in `pmic_gpio_probe()` before gpiochip registration.
  Verified `/proc/interrupts` count 0→4, `getevent` KEY_VOLUMEUP down/up, and
  **user confirmed Volume Up works**.
- **Brightness cap at ~80% fixed (user-confirmed live)**: stock 4.14 DTBO
  overrides the PM8150/PM8150B/PM8150L `adc_tm` nodes with
  `interrupt-names = "thr-int-en"` while the 5.4 `qcom,adc-tm` driver looked up
  `"threshold"`. Probe failed, leaving `skin-therm`, `msm-therm`, etc. without
  temperature readings; `thermal-engine`'s low-temperature monitor then drove
  `panel0-backlight`/`panel1-backlight` cooling devices to state 150
  (`brightness = 105/255`), and `sde_connector` clamped backlight brightness to
  `thermal_max_brightness=105`, so the slider stopped increasing physical
  output around 80%. Kernel `06da1ff4e` falls back to the legacy
  `"thr-int-en"` IRQ name using optional getters (no error spam). Verified all
  thermal zones report real temperatures (~33-38C), `thermal-engine` running,
  `cooling_device17/18 cur_state=0`, and the shell brightness sweep maps the
  full range (`screen_brightness` 0->255 => panel0 sysfs 17->244, panel1
  17->246 through the stock HWC Luminance LUTs; kernel `bl_lvl` ~978-986 of
  1023). **User confirmed the slider now reaches 100%.** Runtime setting was
  restored to auto brightness mode after testing.
- **Battery FG error-spam cleanup (verified live)**: stock 4.14 DTBO overrides
  the PMIC charger `io-channel-names` and removes the FG `charge_done` /
  `recharge_soc` external IIO channels; `qpnp-fg-gen4` `get_batt_psy_props()`
  returned early and logged `Error in getting charge_done, rc=-22` every
  ~8 s. Kernel `7eac96593` keeps polling the remaining battery properties and
  stops logging missing `recharge_soc`. Verified live: `FG_err=0`,
  battery health `Good`, status `Charging`, thermal/backlight state healthy.
- **Custom 320dpi default removed (rebuilt and verified)**: removed patches
  `device_phh_treble/0011` and `0034`, reverted the `aosp.mk` product density
  lines (AOSP commit `8051056`, Kuu `96a59c5`), rebuilt system image
  `ef7a1ba1...` and flashed it. Live ROM default: `ro.sf.lcd_density=400`, `display_density_forced`
  empty at flash time, full 2784x1800 (no size override at final check);
  **user confirmed the new DPI looks great** and later set a runtime
  `display_density_forced=340` in Settings (user preference, not baked into ROM).
- **Trebuchet / swipe lag fixed (verified live)**: the `duo_touch_boost` init
  service was `stopped`: `/system/bin/duo-touch-boost.sh` exited immediately
  because it required `/sys/class/devfreq/soc:qcom,gpubw/min_freq` (does not
  exist on 5.4 KGSL ICC; optional now), and it used `getevent -q`, which on
  this build suppresses all event lines (removed). Fixed in AOSP commit
  `e94d78d` / Kuu patch `0037` (`f33dc7c`), rebuilt+flashed. Live:
  `init.svc.duo_touch_boost=running`; touching/swiping raises GPU min/cur from
  257 MHz to 585 MHz (`devfreq/min_freq` 585000000, `cur_freq` 585000000),
  releases after 2 s hold back to 257 MHz (`trans_stat` 10 transitions,
  including 585→257 downclock verified). **User confirmed swipe performance is
  much better.**
- **Flashlight bring-up (verified live)**: Quick Settings Flashlight tile now
  toggles the rear LED torch on/off. Root cause was ROM SystemUI:
  `FlashlightTileUserActionInteractor` ignored normal Click when
  `FlashlightStrength` was enabled and the device exposes
  `FlashlightModel.Available.Binary` (both cameras report max/default torch
  strength = 1 on Surface Duo). Fixed by ROM patch 0022 / commit `06a07a5`
  (toggles Binary on Click). Kernel `qpnp-flash-v2` was already working: tile
  click calls CameraManager.setTorchMode(0,true), `led:switch_0` goes 0→1,
  `led:torch_0` 135mA, and user physically confirmed the rear LED lights and
  turns off on a second tile tap. Quick Settings tile list restored to the
  user's original custom tiles after testing.
- **Battery polish (verified live)**: stock 4.14 DTBO replaces the 5.4 SPMI
  charger/fuel-gauge nodes with old 4.14 io-channel lists, so smb5 QG IIO
  channels never resolve; previously most battery properties were
  `-ENODATA`, capacity used simple pack average (68 from 70/66), and dmesg
  spammed `smblib_get_batt_current_now` / `fg_gen4_charge_full_update`.
  Kernel `acd671814` now aggregates the two bq27742 packs in smb5 fallback:
  weighted dual-pack RSOC via summed CHARGE_NOW/CHARGE_FULL (with 10% jump
  clamp, matching stock 4.14 MSE formula), summed charge counter/full/full
  design, averaged voltage/temp, summed current with correct sign, averaged
  cycle count, synthetic ID/debug/time-to-full, and populates
  `batt_profile_fcc_ua`/`fv_uv` so battery `constant_charge_current_max` and
  `voltage_max` report real values. Live values at 5 min uptime:
  `capacity=67` (charge_counter 2395000 / charge_full 3550000),
  `current_now=-186000`, `voltage_now=3941500`, `temp=266`,
  `charge_counter=2395000`, `cycle_count=44`, `voltage_max=4400000`,
  `constant_charge_current_max=3703000`, `time_to_full_now=-1`; `dumpsys
  battery` shows Charge counter 2395000, voltage 3940 mV, temperature 26.6 C,
  level 67. Only 4 one-time pre-probe error lines remain at boot (~6.3s before
  bq i2c gauges exist); no recurring FG/smb5 error spam (count stays 4 after
  5+ min). Wifi/storage/SLPI/permissive remain healthy.

- **Persistent 5.4 install completed (final)**: final `boot_a`
  (`5ee04c04...`, clean `2f72bb9ce`: vidc priority/GOP compat + ADC thermal
  IRQ + FG spam fixes + MSE dual-pack charging/battery protection + log
  cleanup) and final `system_a` (`6641e7e1...`, auto-install image; previously
  `38f1b3ef...`) were flashed/verified via **fastbootd** (bootloader fastboot
  rejects direct `flash boot_a` with `Device Error` and wedges fastboot;
  fastbootd writes the block device directly and succeeded). The latest
  upgrade dirty-flashed only the new `system_a` plus temporary
  `stock_boot_a.img` (no data wipe) and verified automatic 4.14 -> 5.4 boot;
  final device state is `boot_a` 5.4 + `system_a` `6641e7e1...`.
  Normal boot goes straight to 5.4 with no host listener/fastboot boot;
  post-flash live verification: `#132` `5.4.302-kuu-5.4+`,
  `sys.boot_completed=1`, `Permissive`, density 400, GMS privileged product
  app, Wi-Fi connected (`<wifi-ssid>`, `wlan` loaded), storage mounted, battery
  charging normally (`-216mA` steady), MSE init + `/sys/kernel/battery` and
  telemetry present, OF `#gpio-cells` spam count `0`, pre-probe battery error
  lines `0`, no crash buffer entries.
- **Edge-case / rotation testing (2026-12-15, unfolded)**: verified rotations
  0/90/180/270 with `wm user-rotation lock`: `dumpsys display` and
  `dumpsys input` viewport orientation match, screenshots switch between
  2784x1800 and 1800x2784 (0/180 and 90/270 logical UI consistent), screen
  off/on preserves rotation (`mScreenState=OFF/Dozing` -> `ON/Awake`), quick
  settings shade renders in portrait, Settings swipes show ~2-5% janky frames
  at 60 Hz. Restored user settings: auto-rotate on (`accelerometer_rotation=1`,
  `user_rotation=2`, `wm user-rotation free`), brightness auto mode, home
  screen. **Fixed (`ec465d8a4`)**: hardware H.264 `screenrecord` firmware
  assert (`HFI_EVENT_SYS_ERROR`, `venus_venc_fw_utils.c:3846`) on full-res
  complex launcher content. Legacy vidc control compat now translates the
  inverted 4.14 PRIORITY enum and maps NUM_P_FRAMES to GOP_SIZE instead of
  IDR_PERIOD to GOP_SIZE, restoring realtime=1 and pframes=119 (stock-like GOP)
  instead of non-realtime/no-GOP. Verified 28 full-res attempts (24 landscape +
  4 portrait), 3 Settings scrolls and 2 720p runs with 0 failures and 0
  `HFI_EVENT_SYS_ERROR`; camera HEVC video and H.264 playback sanity passed.
  See `HISTORY.md` §13.
- **5.4 kernel auto-install from system image (verified on hardware):** the ROM now embeds the 5.4 boot image at `/system/etc/duo/boot.img` (+ `.sha256`) via `vendor_surface` patch 0003 and `rw-system.sh` (device_phh patch 0038). On first boot after flashing the system image, `rw-system.sh` checks `/metadata/duo_boot_sha256` vs the embedded boot image; if `boot<slot>` differs, it writes the boot image (SHA-verified), records the marker, and triggers one reboot (`setprop sys.powerctl reboot`). Flashing only the system image therefore installs the 5.4 kernel by default; once the marker matches, a manually flashed stock 4.14/custom boot is preserved. Prebuilt at `kuu/prebuilts/boot/5.4/boot.img` (sha256 `c618051f...`) staged by `stage-boot-image.sh`.
  **Hardware test passed (2026-12-15 ~20:34 PST, data preserved):** dirty-flashed new `system.img` + temporary `stock_boot_a.img` via fastbootd (no wipe) and rebooted; stock 4.14 ran `rw-system.sh`, wrote the embedded 5.4 boot to `boot_a`, created root-owned 65-byte `/metadata/duo_boot_sha256`, rebooted automatically, and ADB came up on `5.4.302-kuu-5.4+ #132` in ~74s (`sys.boot_completed=1`, build date `Wed Dec 16 03:49:48 UTC 2026`, new boot_id). `/data` intact before/after: identical `/sdcard` layout, `34` third-party packages + same package-list sha256, same `android_id`, `142M`/5 files in `DCIM/Camera`, same GMS codePath. Current device state: `boot_a` 5.4 final + `system_a` `c6066d10...` (folded-left camera PaneManager fix).
- **Folded-left Surface Camera viewfinder fixed (verified live):** the clean-room
  `PaneManager` previously tested `max(widthPixels, heightPixels) <= panel`;
  folded displays are forced to `1350x1800`, so max `1800 > 1350` made it
  report 3 unfolded panes and Surface Camera opened front/mirrored preview
  semantics. AOSP `device/phh/treble` commit `cc92a2f` / patch `0039` uses the
  short side (`min(widthPixels, heightPixels) <= panel`), returns a single
  folded pane `10001`/`10002` chosen from `Settings.Global duo_display_composition`
  (`0`=left, `1`=right), and adds a `ContentObserver` on that setting so live
  folded panel changes trigger pane callbacks. Unfolded behavior keeps the
  stock 3-pane array. Built `system.img` `c6066d10...` was dirty-flashed to
  `system_a` via fastbootd with `/data` preserved; live folded-left check
  (`duo_display_composition=0`, override `1350x1800`): `paneStates size: 1`,
  `PaneState{id=10001, taskPane=Rect(0, 0 - 1350, 1800), inFocus=true,
  occupied=true}`, `isSwitchFront = false`, `openCamera cameraId : 0`; device
  `com.microsoft.device-private.jar` sha256
  `d31abb42b8544c14935d5a5ecdaf473ec85fca7207a7ca906969ce97ed6954f1` matches
  the image. User then physically verified all camera postures (folded-left,
  folded-right, unfolded) show correct orientation in both the viewfinder and
  the saved preview/image output.
- **Final live boot verified**: `uname -r=5.4.302-kuu-5.4+`,
  `sys.boot_completed=1`, `getenforce=Permissive`, `ro.sf.lcd_density=400`,
  `wm density` physical 400/no override, `wm size` 2784x1800 physical with
  persisted override 1350x1800, `emulated;0 mounted`, WiFi connected to
  `<wifi-ssid>`, SLPI `ONLINE`/`RELATED`, battery `dumpsys` values valid,
  `duo_touch_boost` running, volume-up IRQ working.
- `uname -r` = **`5.4.302-kuu-5.4+`** (the `+` is from the untagged git
  HEAD short-version logic, not a dirty tree). Kernel source tree is clean.
- **SELinux permissive via ROM init patch**: `getenforce` = `Permissive`,
  `/sys/fs/selinux/enforce` = `0`, with boot cmdline
  `androidboot.selinux=permissive`. The old kernel `selinuxfs.c` hack is gone.
  Stock 4.14 fallback booted the same system image with `sys.boot_completed=1`,
  density 320, and default `Enforcing` (stock cmdline has no permissive flag).
- Display/density: built-in 2784x1800 @60 Hz, stock `ro.sf.lcd_density=400`
  (custom 320dpi default removed), runtime density override cleared; panel
  states/fold/touch/sensors/vibration/brightness previously user-verified.
- Storage: `private mounted`, `emulated;0 mounted`, `/storage/emulated/0`
  populated. Legacy media directory permission fix verified by camera
  photo/video save.
- Wi-Fi: module present at
  `/system/etc/modules/5.4.302-kuu-5.4+/qca_cld3_wlan.ko` (binary matches
  final-HEAD rebuild), `lsmod` shows `wlan 8220672`, `wlan0` has IP
  `<device-ip>`, `cmd wifi status` connected to `<wifi-ssid>` (5 GHz 11ac,
  RSSI ~-42), ping to `1.1.1.1` succeeds (~4 ms).
- **SLPI**: `/sys/devices/platform/soc/5c00000.qcom,ssc/subsys4/restart_level`
  = `RELATED`, state = `ONLINE`; no SLPI NOC fatal/restart/reboot observed on
  final boot or during extensive earlier camera/photo/video/screenrecord tests.
- **Audio**: speaker/media playback user-confirmed working. Microphone capture
  fixed (`4605219da` direct machine-mic -> codec DMIC/AMIC routes) and verified
  by camera video AAC audio being non-silent (mean -41.6 dB, max -27.5 dB).
  Wired headphone playback and headset-mic physical test was skipped by user
  at final validation and remains unverified.
- **Camera**: preview and still JPEG capture verified earlier (`IMG_...jpg`,
  MediaStore row valid); camera video end-to-end works after H2B + media-dir
  perms + HEVC/ION/flags fixes: recorded `video_20261215_083547.mp4` (HEVC
  1920x1080 112 frames + AAC mono 48 kHz 175 frames, ~8.3 MB, `is_pending=0`,
  clean MediaRecorder stop/onStoreCompleted, non-silent audio, decodes cleanly).
  Rear-camera switch/portrait/flashlight not explicitly retested.
- **Screen recording**: default 2784x1800 records valid H.264 via hardware OMX
  (e.g. 31 frames on a 2s swipe test, 77-95 frames on 3s content-change tests;
  static display yields fewer frames because SurfaceFlinger is idle). 720p
  works too. Decoded 2784x1800 frame matches a screenshot (SSIM 0.975).
  `screenrecord` logs benign OMX unsupported-index warnings but completes and
  MediaScanner broadcast succeeds with no `Encoder failed`.
- **Stock 4.14 fallback**: new system image booted stock 4.14 kernel to
  `sys.boot_completed=1` before booting the final clean 5.4 image; `/data`
  shared, never flash dtbo.

## 3. Completed Kernel Fixes (local status noted per change)

Newest first:

- Local `a9b9964f2` makes a disabled SPMI debug bus bind without
  creating a controller and permits removal with no controller. It
  also checks devm_ioremap for NULL. On temporary #181 the normal
  six SPMI devices remained visible. AOP synchronized and dropped
  the QDSS boot reference. See `scratch/fused181/live.md` and
  `scratch/trial181/README.md`. The mapping failure was tested on
  the host only. No change to the release boot image.
- Kernel `be5ef98d0` serializes SPI HID recovery, keeps the retry budget
  across registration failures and ignores callbacks from stale devices.
  Clean #170 passed the physical fold test. Test-only #171 recovered from
  a reset and a deliberately dropped descriptor. The installed #159 and
  the packaged boot image predate this change.
- Kernel `5ac314f4c` (#159) commits anonymous userfaultfd charges before
  LRU insertion and PTE publication. Temporary #158 confirmed premature
  insertion. ART UFFD GC and the underflow check remain enabled.
- The vendor touch daemon attempted release without acquiring a lock in
  the traced screen cycles. Both fds opened successfully. See HISTORY.md
  for the evidence. The wake-log investigation left the vendor binary
  and wake-lock policy unchanged. The separate driver fix is in
  `be5ef98d0`.

- Kernel `d02d825a3` (#157) uses D2 for SPI HID sleep, flushes dual-display
  work at wake and suspend, logs wake IRQs and defaults to reboot after panic.
  See HISTORY.md for D0/D2/D3 measurements and test limitations.

- **`c43bbfb8c` surfaceduo: make Type-C charger detection and ICL recovery robust**
  - `drivers/power/supply/qcom/smb5-lib.c`: refresh/adopt medium/high Type-C
    Rp ICL on CC state-change and attach/detach handlers
    (`smblib_apply_typec_rp_icl()`); port stock Surface Duo's
    `smblib_rerun_apsd(chg)` workaround when a CC IRQ reports unchanged mode;
    allow Rp medium/high to update ICL even when cached APSD is FLOAT/100 mA;
    retry APSD on slow-plugin timeout; give Type-C FLOAT/UNKNOWN a 500 mA
    default-USB floor instead of 100 mA.
  - `drivers/power/supply/qcom/qpnp-smb5.c`: expose
    `POWER_SUPPLY_PROP_USB_TYPE` (and `usb_types`/`num_usb_types` descriptor)
    mapping `real_charger_type`/PD state to standard SDP/DCP/CDP/PD/USB_TYPE
    values; fixes `get prop 64 is not supported in usb` and restores Android
    charger classification.
  - Verified on `#142` boot: 10+ wall unplug/replug cycles (both connector
    orientations) settled at 3 A input / ~2.7 A battery charge, with
    `charger: Type-C Rp ICL ... -> 3000000 uA (typec_mode=8)` per plug; no
    `get prop 64` errors. Boot image `89702431...`; system image
    `aosp-arm64-ab-gapps-17.0-20261218-kuu-chargingfix.img` (`IMAGE_OK`,
    dirty-flashed fastbootd, persistent boot `#142`).

- **`ec465d8a4` surfaceduo: fix legacy vidc encoder priority and GOP mapping**
  - `techpack/video_kona/msm/vidc/msm_vidc.c`: 4.14 OMX programs
    `V4L2_CID_MPEG_VIDC_VIDEO_PRIORITY` with the 4.14 enum (0 = realtime
    enable), while the 5.4 control is a boolean with inverted meaning; translate
    the value in s_ctrl/g_ctrl so encoder and decoder sessions remain realtime.
    Also map legacy `NUM_P_FRAMES` (offset 6) to `GOP_SIZE` instead of mapping
    `IDR_PERIOD` (offset 5) to it; 5.4 now programs INTRA_PERIOD pframes=119
    (stock-like) instead of pframes=1 (2-frame I/P GOP), and accepts
    IDR_PERIOD as a no-op because the driver programs HFI IDR period directly.
    Fixes intermittent full-res H.264 screenrecord Venus firmware assert
    (`HFI_EVENT_SYS_ERROR`, `venus_venc_fw_utils.c:3846`) on complex content.
- **`7eac96593` surfaceduo: silence missing FG charge_done/recharge_soc IIO errors**
  - `drivers/power/supply/qcom/qpnp-fg-gen4.c`: keep polling battery
    properties when the stock-DTBO-removed `charge_done` channel returns
    -EINVAL, and silently stop on missing `recharge_soc`; removes ~8 s kernel
    log spam (`E FG get_batt_psy_props: Error in getting charge_done, rc=-22`).
    Verified live: `FG_err=0`, health `Good`, status `Charging`.
- **`06da1ff4e` surfaceduo: accept legacy adc-tm IRQ name so thermal sensors work on 5.4**
  - `drivers/thermal/qcom/adc-tm5.c`: accept the stock 4.14 DTBO interrupt
    name `"thr-int-en"` as a fallback for `"threshold"` (using
    `platform_get_irq_byname_optional`). Without it all three SPMI PMIC
    `qcom,adc-tm` probes failed and skin/msm/etc. thermal zones had no
    readings, making `thermal-engine` clamp panel backlight cooling to state
    150 (`thermal_max_brightness=105`). Verified real thermal temperatures,
    cooling state 0, full 0-255 backlight sweep, and user-confirmed 100%
    slider.
- **`2ca981b22` surfaceduo: fix PMIC GPIO volume-up IRQ on 5.4**
  - `drivers/pinctrl/qcom/pinctrl-spmi-gpio.c`: dispose unused platform
    `IORESOURCE_IRQ` mappings created by `of_platform_populate()` before
    registering the hierarchical GPIO irqchip. Prevents stale radix-tree
    mapping collisions in the parent SPMI PMIC arbiter domain that sent the
    GPIO6 volume-up interrupt to an unused virq instead of the gpio-keys IRQ.
    Verified `/proc/interrupts` count increments, `getevent` KEY_VOLUMEUP
    down/up, and user-confirmed volume panel works.
- **`acd671814` surfaceduo: aggregate dual bq27742 gauges for full battery reporting**
  - smb5 fallback when QG IIO list is absent (stock DTBO override): weighted
    combined RSOC from summed bq27742 CHARGE_NOW/CHARGE_FULL with 10% jump
    guard; summed charge counter/full/full-design; averaged voltage/temp and
    cycle count; summed pack current with correct battery sign; synthetic
    debug/id/time-to-full; populated `batt_profile_fcc_ua/fv_uv` in
    `smb5_init_hw`; skipped `fg_gen4_charge_full_update` when no profile is
    loaded. Verified live values and removal of recurring battery log spam.

- **`b13890037` surfaceduo: accept legacy oversized bytesused on >1080p encode input**
  - Stock 4.14 `VENUS_BUFFER_SIZE()` used the interlaced-style NV12_UBWC layout
    for all sizes; 5.4 uses a smaller non-interlace layout above 1920 width
    (e.g. 2784x1800: 7979008 vs 7798784). Old vendor OMX reports `bytesused`
    from the 4.14 size while passing a 5.4-derived plane length, so
    `vb2` `__verify_length()` rejected output buffers with `-EINVAL` and
    MediaCodec failed with `Unable to get output buffers (err=-38)`.
    `msm_vidc_qbuf()` now clamps `bytesused` to the plane length on output
    queues. Verified: default 2784x1800 `screenrecord` records 75 valid
    H.264 frames; decoded frame matches a screenshot (SSIM 0.975, PSNR 40.8).

- **`4605219da` surfaceduo: connect machine mics directly to codec DMIC inputs**
  - Stock 4.14 DT routes microphones through `MIC BIAS` supply widgets
    (`DMIC1 <- MIC BIAS1 <- Digital Mic1`). 5.4 ASoC rejects the
    non-supply -> supply route and ignores supply paths for signal
    connectivity, leaving the codec capture DAPM path unpowered (recorded
    video audio was digital silence, -91 dB). Added direct machine mic ->
    codec pin routes (`DMIC0..5 <- Digital Mic0..5`, `AMIC2..5 <- Headset/
    Handset Mic` in `techpack/audio/asoc/sm8150.c`) while keeping the DT bias
    routes. Verified: camera video MP4 audio track now non-silent
    (mean -41.6 dB, max -27.5 dB) with valid HEVC video.

- **`3a92294e8` surfaceduo: translate legacy QCOM V4L2 buffer flags**
  - Stock 4.14 OMX/Codec2 sends old Qualcomm private V4L2 buffer flag bit
    positions (`CODECCONFIG 0x00020000`, `EOS 0x02000000`,
    `READONLY 0x04000000`, etc.); 5.4 moved them. Translate old<->new in
    `msm_vidc_qbuf`/`msm_vidc_dqbuf`. Fixed missing CSD/EOS, camera video
    `MediaRecorder` stop stalls, and 720p `screenrecord`.

- **`b9cf0c19e` surfaceduo: fix legacy ION heap mask mapping collisions**
  - Clear all translated legacy bits before setting the new heap bit so
    adjacent 4.14 heap IDs (e.g. CP_MM/SECURE/SECURE_DISPLAY) do not collapse
    into multiple bits and break allocations.

- **`f53187781` surfaceduo: handle legacy HEVC UNKNOWN level and profile values**
  - Treat 4.14 HEVC `UNKNOWN` legacy level (26) as no-op and translate the
    old HEVC profile enum values so hardware OMX HEVC config succeeds.

- **`631fd37f1` surfaceduo: translate legacy 4.14 vidc control IDs**
  - Stock 4.14 vendor media/OMX userspace sends old
    `V4L2_CID_MPEG_VIDC_VIDEO_*` control IDs that the 5.4 Kona driver moved or
    replaced with standard `V4L2_CID_MPEG_VIDEO_*` controls (e.g. 0x992007
    NUM_B_FRAMES, 0x992016 STREAM_OUTPUT_MODE, 0x992028 HEVC_PROFILE,
    0x992042 VP9_PROFILE, 0x992004 FRAME_RATE, 0x992005 IDR_PERIOD).
    `techpack/video_kona/msm/vidc/msm_vidc.c` now translates old IDs in
    queryctrl/menu/g_ctrl/s_ctrl/ext_ctrl, splits legacy HEVC tier+level,
    maps legacy rate-control/VP9/rotation values, and accepts old controls
    with no 5.4 equivalent as synthetic/no-op.
  - Verified: OMX AVC encoder `setupVideoEncoder succeeded` (was
    `UnsupportedSetting`/`-1010`), `screenrecord` proceeds past configure.
    Remaining 0-frame recording and camera video session issue are separate
    (see §2).

- **`cde45f297` surfaceduo: unregister DP AUX I2C adapter on init failure**
  - Root cause of dangling `ae90000.qcom,dp_display/i2c-3` kobject causing
    sysfs uevent failures (previously worked around in `fs/sysfs/file.c`):
    `techpack/display/msm/dp/dp_display.c` `dp_init_sub_modules()` registered
    the DRM DP AUX I2C adapter before later DP init failed and returned without
    deregistering it. Fixed error path to deregister (`drm_dp_aux_unregister`)
    and clear AUX state. Removed the `fs/sysfs/file.c` hack. Verified no
    `i2c-3` under `dp_display`, no uevent failure.

- **`d670ae717` surfaceduo: restore 4.14 camera UAPI ABI and sensor read opcodes**
  - Fixed camera provider crash loop / probe failures against stock 4.14
    vendor camera HAL:
    - `techpack/camera-msmnile/include/uapi/camera/media/cam_defs.h`: restore
      32-byte Microsoft `struct cam_control` (`address`/`databytes`), add
      `CAM_READ_DEV` and `CAM_SENSOR_READ_CMD`, `CAM_COMMON_OPCODE_MAX=0x110`.
    - `cam_sensor.h`: add `struct cam_sensor_fill_req`, remove 5.4-only
      `operation_mode`.
    - `cam_req_mgr.h`: max req-mgr handles 64.
    - `cam_sensor_core.c` / `cam_actuator_core.c`: handle the new read opcodes.
    - `cam_vfe_core.c`: guard VFE RD bus init on `bus_rd_hw_info` (fixes VFE RD
      errors when DT lacks RD bus config).
  - Verified: provider stable, 2 cameras listed, both sensors probe
    (`sensor_id 0x351`), no crash loop.

- **`850866be6` surfaceduo: restore 4.14 Codec2 video V4L2 ABI compatibility**
  - Fixed Codec2/MediaCodec crash loop that blocked boot/storage:
    - `techpack/video_kona/msm/vidc/msm_v4l2_vidc.c` + `msm_vidc.c/.h`:
      restore `VIDIOC_G_EXT_CTRLS`/`VIDIOC_S_EXT_CTRLS`,
      `VIDIOC_S_PARM`/`VIDIOC_G_PARM` through `msm_vidc_g_ext_ctrl`,
      `msm_vidc_s_ext_ctrl`, `msm_vidc_comm_s_parm`.
    - `msm_venc.c` + `include/uapi/vidc_kona/media/msm_vidc_utils.h`: restore
      4.14 bitrate-mode enum/menu values (`MBR=2, RC_OFF=3, CBR_VFR=4,
      MBR_VFR=5, CQ=6`).
  - Verified: MediaCodecListGenerator completes, no Codec2 crashes,
    `StorageManagerService` unblocks and emulated storage auto-mounts.

- **`f857d5007` surfaceduo: match 4.14 audio calibration UAPI layout**
  - Root cause of `audio_cal_shared_ioctl: Invalid size sent to driver: 32,
    max size is 512, min size is 36` and no-sound risk: 5.4 defined
    `MSM_CMA_MEM_ALLOC` in
    `techpack/audio/include/uapi/audio/linux/msm_audio_calibration.h`, adding
    `cma_mem` to `audio_cal_data` and growing every calibration struct by 4
    bytes (and shifting `cal_info`); the stock 4.14 audio HAL uses the 32-byte
    `audio_cal_basic` / 16-byte `audio_cal_type_basic` layout.
  - Undefine `MSM_CMA_MEM_ALLOC` and set the internal
    `cal_block->cma_mem = false` in `techpack/audio/dsp/audio_cal_utils.c`
    (stock userspace uses ION `mem_handle`). Verified: calibration ioctl
    errors gone after boot; speaker playback user-confirmed working.

- **`dde074105` surfaceduo: register audio card (fix DAI codec compaction and DT routes)**
  - Root causes (all three needed):
    1. `techpack/audio/asoc/sm8150.c` `msm_populate_dai_link_component_of_node()`
       compacted multi-codec DAI links by counting only codecs with `of_node`.
       Name-only codecs (the DAI-link `tavil_codec`) were silently dropped, so
       `SLIMBUS_0_RX` ended up with only the stub codec and `msm_audrx_init`'s
       `snd_soc_rtdcom_lookup(rtd, "tavil_codec")` returned NULL
       (`msm_audrx_init: component is NULL`, card `-22`). Fixed to preserve
       name-only codecs and only remove disabled-`of_node` codecs.
    2. `techpack/audio/asoc/msm_sm8150_dailink.h`: `lpass_be_slimbus_0_tx`
       listed `wsa-codec.1..4` DAI-link codecs. The stock Duo DT uses
       `qcom,wsa-devs` auxiliary devices (WSA registered as aux dev), so those
       name-only codecs can never match `wsa881x.21170213`. Removed them; the
       link keeps `tavil_codec` + `msm-stub-codec.1`.
    3. The stock 4.14 DTBO `qcom,audio-routing` has optional/invalid routes for
       the 5.4 ASoC core (`SpkrRight IN` with a single WSA, supply-widget mic
       routes). `card->disable_route_checks` only covered `card->dapm_routes`,
       not `card->of_dapm_routes` (the DT routes). Patched
       `sound/soc/soc-core.c` to honor `disable_route_checks` for
       `of_dapm_routes` too, and set `card->disable_route_checks = true` in the
       SM8150 card probe. Verified: card registers, `/dev/snd` nodes created.
    4. Also incorporated in `sm8150.c`: `msm_init_wsa_dev()` aux-device
       registration from `qcom,wsa-devs` / `qcom,wsa-aux-dev-prefix`; the
       component-signature `msm_wsa881x_init()` using the SM8150 WSA port
       numbers `{100,101,102,106}` / `{103,104,105,107}`; defer sematics
       adjusted.
  - Expected benign boot noise: `ASoC: Failed to add route ...` for
    `Digital Mic* -> MIC BIAS*`, `Headset Mic`, `SpkrRight IN` (the DT routes
    the 5.4 core rejects; `disable_route_checks` ignores them). Microphone
    capture is fixed by direct machine-mic -> codec routes added in
    `4605219da`; speaker playback works. Only headphone/headset physical
    routing remains unverified.

- **`31e5f7ce5` surfaceduo: fix uname for external kernel modules**
  - Disabled `CONFIG_LOCALVERSION_AUTO` (in `.config` and
    `arch/arm64/configs/vendor/surfaceduo.config`) via
    `# CONFIG_LOCALVERSION_AUTO is not set` so uname is
    `5.4.302-kuu-5.4` (`+` while dirty) instead of embedding git hash.
  - Needed so the ROM can install `qca_cld3_wlan.ko` at a stable
    `/system/lib/modules/<uname>/` path.

- **`6a77b1bf3` surfaceduo: add WSA codec aux-device and DT fallbacks**
  - `techpack/audio/asoc/codecs/wsa881x.c`: if `qcom,wsa-prefix` is missing
    (stock 4.14 DTBO doesn't have it), derive from the SoundWire address:
    low byte 0x12/0x14 => `SpkrRight`, else `SpkrLeft`.
  - `techpack/audio/soc/pinctrl-wcd.c`: accept stock `qcom,num-gpios` as
    fallback for `qcom,gpios-count`.
  - `arch/arm64/boot/dts/qcom/msm-wsa881x.dtsi`: added `qcom,wsa-prefix` to
    nodes (base DTB; note the runtime audio nodes actually come from the stock
    DTBO, so the driver fallback is what matters).
  - `techpack/audio/asoc/sm8150.c`: ported qcs405-style WSA aux-dev
    registration, component `msm_wsa881x_init`, and defer handling.
  - Verified: `wsa881x.21170213` probes as `SpkrLeft`,
    `msm_init_wsa_dev: registered 1 WSA auxiliary device(s)`.

- **`44060c729` surfaceduo: use dual bq27742 gauges for battery capacity**
  - Enabled `CONFIG_BATTERY_BQ27XXX=y` + `_I2C=y` (both in `.config` and
    `arch/arm64/configs/vendor/surfaceduo.config`). Stock DTBO has
    `ti,bq27742` on `qupv3_se17_i2c` (pack1) and `qupv3_se1_i2c` (pack2),
    both 0x55; nodes bind as `bq27742-0` / `bq27742-1`.
  - `drivers/power/supply/qcom/smb5-lib.c`
    `smblib_get_prop_batt_capacity()`: when `smblib_get_prop_from_bms()` returns
    `-ENODEV`, average `bq27742-0`/`bq27742-1` `POWER_SUPPLY_PROP_CAPACITY`
    (using `power_supply_get_by_name`/`put`), fall back to 50% only if gauges
    absent. Verified level 28–29%.

- **`f51158101` surfaceduo: remap legacy ION heap ids for vendor userspace**
  - Root cause of "No Sensors" / missing Hinge Angle / fold screen-off:
    stock vendor userspace (`libadsprpc`/`sscrpcd`, FOD, camera/audio HALs)
    uses the 4.14 ION ABI bit positions (ADSP=bit 22, QSECOM=bit 27, etc.).
    5.4 registers heaps at different bits (ADSP=bit 4, etc.). `sscrpcd`
    `rpcmem` allocations failed `-ENODEV`, sensor registry never came up,
    sensors HAL `num_sensors=0`.
  - Fix: `drivers/staging/android/ion/ion.c` `ion_alloc_fd()` remaps legacy
    heap bits to current bits **on the /dev/ion userspace path only** (kernel
    clients unchanged). Map: CP_MM 8->9, SECURE 9->10, SECURE_DISPLAY 10->11,
    SPSS 13->14, SECURE_CARVEOUT 14->15, QSECOM_TA 19->1, CAMERA 20->2,
    ADSP 22->4, USER_CONTIG 26->6, QSECOM 27->7, AUDIO 28->8.
  - **Do NOT change the global heap IDs in the DT/header**: that variant hung
    early boot (no ADB, stuck at boot logo).
  - Verified: 47 sensors incl. Hinge Angle/Surface Hall/Posture; user-confirmed
    fold-close screen off.

- **`706ba36d5` surfaceduo: fix DCS backlight byte orientation on 5.4**
  - Since 5.4, `mipi_dsi_dcs_set_display_brightness()` sends 16-bit level LSB
    first; Qualcomm panels expect MSB first. Swapped value was out of range,
    so panel stayed at max -> slider appeared dead.
  - Fix: `techpack/display/msm/dsi/dsi_panel.c`
    `dsi_panel_update_backlight()` uses
    `mipi_dsi_dcs_set_display_brightness_large()` (MSB first). Verified.

- **`02b90bcd6` surfaceduo: add DA7280 haptics driver from 4.14**
  - Copied `kernel_microsoft_surfaceduo/drivers/input/misc/da7280.{c,h}` to
    5.4, added `linux/pinctrl/consumer.h` include, Kconfig/Makefile entry
    `CONFIG_INPUT_DA7280_HAPTICS=y` in `surfaceduo.config`/.config. Stock DT
    node `dlg,da7280` at i2c1 0x4A already present. Verified vibration.

- **`250bb4d44` surfaceduo: mark SPI-HID ready before userspace requests**
  - Touch HAL issues feature reports right after opening hidraw; `ready` was
    only set by a later descriptor refresh, so first raw requests returned
    `-ENODEV` and touch stayed dead until next screen off/on.
  - Fix: `drivers/hid/spi-hid/spi-hid-core.c`: set `ready=true` after
    descriptor fetched (before `hid_add_device`), clear in
    `spi_hid_disconnect_hid`, and after `ll_open` powers controller sleep
    200 ms then set `ready=true`. Verified touch works immediately.

- **`7262ea5e9` + `50d9955a9`: touch/pen SPI HID bring-up**
  - IRQ storm fix: `disable_irq_nosync()` in IRQ handler + deferred
    `irq_enable_work` re-enable after transfer completes/error, reset
    `input_transfer_pending` on failure.
  - Single full-duplex read-approval/header/body transfer with separate
    TX/RX buffers (`input_txrx`, `input_rx_buf`); 4.14 power/reset sequence;
    200 ms post-reset settle in probe; GENI clock divider programmed after
    `clk_set_rate()` in `drivers/spi/spi-msm-geni.c`.
  - Touch descriptor reports `wInputRegister = 0`; fall back to
    `SPI_HID_DEFAULT_INPUT_REGISTER` (0x1000) or body reads return `0xFF`
    (`Bad body length 65532 > 8`). Restored normal 25 MHz SPI.
  - Verified: `/dev/hidraw0`, `/dev/input/event*` `surface_touchscreen`.

- **`be6101a78`: DV_B panel selection + DSI idle_ctrl stream fix**
  - `drivers/soc/qcom/socinfo.c` exposes `socinfo_get_platform_subtype()`;
    `techpack/display/msm/dsi/dsi_display.c` appends Microsoft
    `platform_types[]` suffix (`_ev1_5`/`_ev2`/`_dv`) to panel names so DV_B
    selects `qcom,mdss_dsi_panel_lg_v2_amoled_cmd_c3_dv` / `_cmd_r2_dv`
    (SW43416).
  - Ported 4.14 `qcom,mdss-dsi-idle_ctrl` workaround (parse
    `mdp_idle_ctrl_en/len`, enable `block_dma_within_frame` = `DSI_TRIG_CTRL`
    bit 12, suppress burst mode when active) in `dsi_panel.c`,
    `dsi_ctrl_hw_cmn.c`, `dsi_defs.h`. Fixed physical dead-CRT/rainbow lines
    while framebuffer screenshot looked clean.

- **`9e61baa91`: Bluetooth `qca,wcn3990` power match/supplies**
  - `drivers/bluetooth/btpower.c` matched only `qcom,*`; stock DTBO uses
    `compatible = "qca,wcn3990"` with `qca,bt-vdd-*` supplies -> NULL deref
    at ~67s. Added `qca,*` matches, supply table, voltage/current-level
    parsing. Fixed boot panic loop. Bluetooth powers on.

- **`9cbbbe13c`: earlier base bring-up** — UFS FBE inlinecrypt DUN fix, audio
  topology panic fix, USB ADB enumeration, 50% battery fallback (now replaced
  by `44060c729`), FBE `O_CREAT -EINVAL` fix, config updates.

---

## 4. Kernel Working Tree / Temporary Hacks

**Clean.** `security/selinux/selinuxfs.c` hack (forcing `new_value = 0` in
`sel_write_enforce()`) was **removed** after adding a ROM/init fix.

- Root cause: `CONFIG_SECURITY_SELINUX_BOOTPARAM` is off in 4.14/5.4 and AOSP
  user-build init is compiled with `ALLOW_PERMISSIVE_SELINUX=0`, so
  `IsEnforcing()` ignored `androidboot.selinux=permissive` and forced
  enforcing, breaking bring-up. The ROM patch
  `patches/duo/platform_system_core/0001-Init-honor-androidboot.selinux-permissive-on-user-bu.patch`
  (`e4da989`) makes `IsEnforcing()` honor an explicit permissive boot cmdline
  even when `ALLOW_PERMISSIVE_SELINUX=0`; default behavior without the flag is
  still enforcing. The boot image already passes `androidboot.selinux=permissive`.
- `git status` on `kernel_sm8150_54` is clean. Note: kernel release still ends
  in `+` (`5.4.302-kuu-5.4+`) because `scripts/setlocalversion --short`
  appends `+` whenever HEAD is not at an exact (annotated) tag — not because
  the tree was dirty. `CONFIG_LOCALVERSION_AUTO` remains off for stable uname.
- Earlier hack `fs/sysfs/file.c` was removed after the real DP AUX fix
  `cde45f297`. Do **not** DT-disable `sde_dp` (removes `/dev/dri/card0`).


---

## 5. Kuu ROM Commits (branch `dev-17`, merged from `dev-17-kernel` and pushed to `origin`; `dev-17-kernel` deleted)

- `9d174b4` adds TrebleApp 0014 and the matching README link.
  `59891bc` adds Launcher3 0073 and 0074, framework 0076, device 0054
  and [picker checks](../../tools/multitasking/README.md). Framework
  0076 supersedes 0075. The two patches ship together in 2805.
- `bf305d7` queues TrebleApp 0012 and 0013 and framework 0075.
  `626274a` completed build 2804 with TrebleApp 0011, PostureProcessor
  0014 and device 0053. All 14 patches reproduced the source trees.
- `69f155a` included `treble_app` `f3db85a` (`0008`),
  `e23c74f` (`0009`), `6233e22` (`0010`); `PostureProcessor` `ce9cf39`
  (`0012`), `f03bb23` (`0013`); `frameworks/base` `1cd266694` (`0073`),
  `2c6704154` (`0074`). All seven patches replayed to byte-identical Git
  trees. New host suite `kuu/tools/multitasking/check_multitasking.sh`
  plus updated `check_tile.py` (`--classes`) and `MotionTest.java`.
- `7c8230a` preserves the Power button reason on entry to Doze.
  `frameworks/base` `cbd5e079e8` (0071) and `device/phh/treble`
  `97bd827174` (0052) produced build `2026122803`. All seven patches
  across both HingeVeil commits replayed to identical Git trees.
- `2f161a0` integrates HingeVeil in PostureProcessor `d410eb5321` (0011),
  the Duo overlay `41c0466e4d` (0003), `frameworks/base` `b835cb7578`
  (0070), TrebleApp `89a67848f3` (0007) and `device/phh/treble`
  `85c5354b3d` (0051). All five patches reproduced the source trees.
- `642a2dd` exports PostureProcessor `e006dd22ff` as 0010,
  `frameworks/base` `612f3283f6` as 0069 and `device/phh/treble`
  `e5f7e6dd77` as 0050. Includes the Active Screen host check and
  two Shell menu tests. All three patches replayed to matching Git
  trees. The original Duo ran build `2026122801` for the hardware checks.
- `77cd2ac` packages #183, the matched WLAN module path and the updated
  build and verification checks. Product patch 0049 reserves `2026122703`.
- `468aa20` wires Settings to the Kuu stable feed and verifies both the
  compressed download and raw image. The installer remains disabled.
- `e17bfc4` keeps the compositor running at the existing physical density
  and checks the retail vendor identity before skipping either missing
  Qualcomm factory action. Includes host tests for init and the kernel
  touch version reader.


All current commits are pushed to `origin` (`draumaz/kuu`); never push to `upstream`.
Newest first:

- `cb26f51` exports `frameworks/base` `9a0a5e0dc` as patch
  `platform_frameworks_base/0068`. Refreshes the split preview after
  each drag and picks the front tile when windows overlap.
- `5fcbfd5` records the initial 34 passing tests and the one flag skip.
- `f1ec7c9` exports handle drop patch `platform_frameworks_base/0067`
  and limits the README example to the verified taskbar gesture.
- `7d80ad4` closes the power session and documents the battery history replay.
- `043f4d2` records the #181 SPMI handoff and the paired ADB controls.
- `5232724` verifies the six-hour #159 control and records the clock,
  display and regulator comparisons.
- `d92b36c` separates QDSS rate and mailbox evidence and documents
  the display client checks.
- `9daf4cc` shortens the README while retaining the gallery, credits
  and update procedure.
- `343363f` documents the reproduced #170 control, isolated #181
  candidate, oscillator accounting and ACV comparison.
- `f6d1482` records the return to #159, gallery verification and
  interconnect driver registration checks.
- `4f4444f` shows the one- and two-screen layouts and independent
  split dividers in the README with six light and dark renders.
- `2b2cde9` adds seven native-resolution screenshots of the stacked,
  single-screen landscape and three- and four-app views.
- `49750c1` records the first gallery and replays the #180 suspend data.
- `8298412` adds light and dark Surface Duo renders, full-size screenshot
  links, a dock animation and before/after stills to the README.
- `93ac45c` records #180 A and the loss of contact after the NPU change.
- `4a0cebc` records both #179 windows and startup checks on #180.
- `aef28fc` verifies the active ALC reading on #178.
- `ca41014` records the failure of #177 and the stock ALC and NPU paths.
- `7202137` separates the fused SPMI consumer from temporary gauge traffic.
- `76b77f5` distinguishes pack gauge readings and prepares DDR telemetry.
- `ebe3c11` records the overlap bounds, late gauge readings and
  interconnect command limits.
- `6dbcd4b` records the memory floors, vote replay and MMCX failure.
- `484cb6e` records #172 touch recovery, the QDSS and interconnect
  handoffs, the NPU DDR request and two failed experimental boots.
- `7686006` records the physical fold and recovery tests for kernel
  `be5ef98d0`. The ROM and its bundled boot image are unchanged.
- `ac1cf57` introduces Kuu with two on-device screenshots, original
  wallpapers and duo-de attribution. Documentation only, no new image.

- `kuu/builds/aosp-arm64-ab-gapps-17.0-20261225-kuu-uffd.img`
  SHA-256 `a00e6091ababd4269f3789c68a547be94e7ed6f87acdabcdf4484e7431049f3d`.
  Embedded boot SHA-256 `93286f251221df565cd7c8d2bd67f58ac266a2842c789713bbd0bfa414ab49bc`.

- Wi-Fi `faef60c` (platform_packages_modules_Wifi/0001) filters multicast in
  deep Doze on Surface Duo, retaining locks for exit. Treble `9cf3c77`
  (device_phh_treble/0045) prevents duplicate thermal and charger processes.
- Image `kuu/builds/aosp-arm64-ab-gapps-17.0-20261225-kuu-powerfix.img`
  SHA-256 `0a8713b4a8be0a8b61fa2952d59109206bc2b30e8e9c9d797dc775e2056aba93`.
  Embedded boot SHA-256 `ec2c2e4ed4f011ad04ec68dd8ad71fce3b7c55d74a0dcba38c4080ec6dc96cc6`.
- **`c1afb69` Duo: remove redundant app handles**
  - Adds `platform_frameworks_base/0037-Duo-remove-redundant-app-handles.patch`
    (AOSP `frameworks/base` `530a03156`): hides the Duo top-centre app handle
    on fullscreen and split tasks, keeps it hidden while dragging, and closes
    stale handle menus; see `noapphandle.img` under "Key paths".
- **`27cd60f` Duo: auto-split deep links over a spanned app**
  - Adds `platform_frameworks_base/0036-Duo-auto-split-deep-links-over-a-spanned-app.patch`
    (AOSP `frameworks/base` `4aeb64c05`): generic Shell `handleRequest`
    external-launch auto-split for a second app/deep link over a spanned app,
    including reused browser tasks, selecting the real previous top task so
    Home/Recents launches stay fullscreen; see `noapphandle.img` under "Key
    paths".
- **`6a9fc60` Duo: auto-split when summoning a second app over a spanned app**
  - Adds `platform_packages_apps_Launcher3/0015-Duo-auto-split-when-summoning-a-second-app-over-a-sp.patch`
    (AOSP Launcher3 `07a8bdd`): Taskbar taps on a second app while the top
    task is a fullscreen standard app spanning the Duo enter hinge-pinned
    split with the current app main and new app side; see `autosplit.img`
    under "Key paths".
- **`86a234e` Duo: restore default spanning app launches**
  - Adds `platform_frameworks_base/0035-Duo-restore-default-spanning-app-launches.patch`
    (AOSP `frameworks/base` `351e380bf`) and
    `platform_packages_apps_Launcher3/0014-Duo-launch-single-apps-fullscreen-spanning-both-pane.patch`
    (AOSP Launcher3 `f2d8827`): removes per-panel launch routing/default panel
    policy and restores default fullscreen spanning app launches; see
    `spanlaunch.img` under "Key paths".
- **`6fc937a` Duo: span app across both panels on hinge drop**
  - Adds `platform_frameworks_base/0034-Duo-span-app-across-both-panels-on-hinge-drop.patch`
    (AOSP `frameworks/base` `e46f4d044`): center/hinge `TYPE_DUO_SPAN` drag
    target that clears split/nested sub-panels and launches the dropped
    task/intent/shortcut fullscreen spanning both panels in
    `DefaultTaskDisplayArea`; see `hingespan.img` under "Key paths".
- **`e7c544a` Duo: remove Peek mode and deduplicate closed-lid hall events**
  - Adds PostureProcessor `0003` (remove Peek implementation; AOSP `e29decd`)
    and `0004` (deduplicate Hall events while closed; AOSP `c0f0261`),
    treble_app `0005` (remove Peek settings; `7354ad7`), device_phh_treble
    `0043` (`6780d82`), vendor_gapps `0006` (`f58fdc5`); see
    `nopeek-hallfix.img` under "Key paths".
- **`8bf242d` Duo: power second panel on at 300 degrees while unfolding**
  - Adds `packages_thain_services_PostureProcessor/0002-...patch` (AOSP
    PostureProcessor `6a90823`): angle-based promote <=300° / demote >=330°
    override for Brochure/Flip on Duo 1 Automatic mode; see `hinge300.img`
    under "Key paths".
- **`00eb830` Duo: keep recents focus on launcher during panel gestures**
  - Adds `patches/duo/platform_frameworks_base/0033-...patch` (AOSP
    `frameworks/base` `a2b47603f`): `focusTopTask()` prefers
    `DefaultTaskDisplayArea` Launcher/Recents task when Duo panels active, so
    swipe-up dismiss doesn't bounce focus back to a visible panel app; see
    `panels2.img` under "Key paths".
- **`fe155f3` Duo: open launched apps on the tapped panel**
  - Adds `patches/duo/platform_frameworks_base/0032-...patch` (AOSP
    `frameworks/base` `8d74d5145`) and
    `patches/duo/platform_packages_apps_Launcher3/0013-...patch` (AOSP
    Launcher3 `39f80bc`): default-enable per-panel DisplayArea policy,
    harden source-bounds routing and Taskbar/Launcher launch options; see
    `panels.img` under "Key paths".
- **`af95aab` Duo: keep nested split dividers below system UI**
  - Adds `patches/duo/platform_frameworks_base/0031-...patch` (AOSP
    `frameworks/base` `15bdb24c9`): nested divider window created as
    `TYPE_APPLICATION_OVERLAY` (below status bar/QS) and hidden while overview
    is shown; see `halfpanel6.img` under "Key paths".
- **`d774871` Duo: whole-panel nested replacement and existing-task drops**
  - Adds `patches/duo/platform_frameworks_base/0030-...patch` (AOSP
    `frameworks/base` `61a1cf408`): 20% center-band whole-panel nested
    replacement with full-panel highlight, delayed old-task eviction, divider
    drag passthrough, and swaps/moves for apps already open in split stages.
    See the `halfpanel5.img` bullet under "Key paths".
- **`9773aff` docs: rewrite README for Kuu**
  - Concise Kuu README for Surface Duo 1 (current features, installation,
    documentation links, licensing); removed legacy README images except the
    Kuu logo.
- **`2fbfc34` Duo: keep nested split backdrop black during taskbar gestures**
  - Adds `patches/duo/platform_frameworks_base/0029-...patch` (AOSP
    `frameworks/base` `9620bc1fb`): TDA-level opaque black backdrop behind
    nested multi-split panes while nested + opaque `split_divider_background`
    on `DuoNestedDividerView`. See the 2026-12-17 bullet under "Key paths" for
    root cause, build/flash and on-device verification.
- **`f422b79` Duo: splash icon right panel, screen recorder fix, smoother overview (2026-12-17 dogfood)**
  - Adds `0027` (SplashScreenView right-panel centering),
    `0028` (SystemUI screen recorder decoder/level/cleanup fix) and
    Launcher3 `0012` (gesture overview enter smoothing); records the flashed,
    hardware-verified 20261217 dogfood image `c4bbffdd...` in HANDOFF.
- **`2da3b75` Duo: free nested split placement, pane replacement, and recents fix**
  - Adds `0025` (quarter snap ratios, 40dp nested handle), `0026` (free
    placement, pane replacement, 100% dismiss) and Launcher3 `0011`
    (nested-pane recents isolation/fractional bounds).
- **`88d0e34` Duo: fix nested multi-split handling and add pane resize**
  - Adds `0024`: nested counterpart resolution/hit-testing, Duo app-handle and
    menu positions from task bounds, hinge-pinned panel divider, per-panel
    nested divider handles, null-RemoteTransition fullscreen exit.
- **`1be6c47` Duo: add nested multi-split for three and four panes**
  - Adds `0023`: nested multi-split behind `persist.sys.phh.duo.multisplit`,
    split-select nesting and `wm shell splitscreen moveToDuoPane`.
- **`d88bbdd` Duo: VP9 crop fix boot image + rebuild system image (batteryfix)**
  - Updated embedded 5.4 boot image to `8029bf6f...` (kernel `4a60ad557`),
    CE batteryfix system image `3f5306c3...`.
- **`f08d4e5` chore: drop legacy TrebleDroid A16 syncbot workflow and sync script**
  - Removed the scheduled syncbot workflow/script (cleanup).
- **`f33dc7c` Duo: add patch fixing GPU touch boost for 5.4 kernel**
  - Adds `patches/duo/device_phh_treble/0037-...patch` (matching AOSP
    `device/phh/treble` commit `e94d78d`): `duo-touch-boost.sh` now treats the
    legacy 4.14 `soc:qcom,gpubw` bus floor as optional and runs `getevent`
    without `-q`; service stays running and boosts Adreno to 585 MHz while
    touching. Verified live and user confirmed swipe perf much better.
- **`96a59c5` Duo: remove custom 320dpi default density patches**
  - Removes `device_phh_treble/0011` and `0034`; matching AOSP commit `8051056`
    removes the `ro.sf.lcd_density=320` lines from `device/phh/treble/aosp.mk`.
    New system image defaults to stock vendor 400dpi; user confirmed it looks
    great.
- **`06a07a5` Duo: let Quick Settings flashlight tile toggle binary torch state**
  - Patch `patches/duo/platform_frameworks_base/0022-...patch` fixes
    `FlashlightTileUserActionInteractor.kt` so a normal Click toggles
    `FlashlightModel.Available.Binary` when `FlashlightStrength` is on (the
    mapper only advertises CLICK for Binary devices such as Surface Duo where
    max/default torch level = 1). Verified tile on/off, LED switch/state, and
    user-confirmed physical rear LED lighting.
- **`e4da989` Duo: honor androidboot.selinux=permissive in user-build init**
  - Adds `patches/duo/platform_system_core/0001-...patch`: `IsEnforcing()` in
    `init/selinux.cpp` checks `StatusFromProperty()` even on user builds, so
    an explicit `androidboot.selinux=permissive` is honored (default remains
    enforcing). Replaces the kernel `selinuxfs.c` hack; requires ROM
    rebuild/flash plus clean kernel boot.
- **`c1f3d64` Duo: set SLPI SSR restart level to related**
  - Patch `0036` in `phh-on-data.sh` sets the SLPI `restart_level` to
    `RELATED` early at boot, preventing SLPI NOC errors from escalating to a
    full SoC reset/panic.
- **`a56a94f` Duo: fix H2B queueBuffer conversion for old HIDL 1.0 buffer queues**
  - Patch `0002` under `patches/duo/platform_frameworks_native/` changes
    `H2BGraphicBufferProducer.cpp` to convert HIDL 1.0 `QueueBufferInput`
    fields explicitly instead of flatten/unflatten layout, fixing every H2B
    `queueBuffer` `-22` (and virtual display/screenrecord and camera surface
    failures). `aosp/frameworks/native` HEAD `6549c27`.
- **`04c6851` Duo: fix legacy media directory permissions at boot**
  - Patch `0035` adds a `phh-on-data.sh` recursive pass giving group bits to
    `media_rw` directories/files that lack them (stock 4.14 sdcardfs left
    `/data/media/0/DCIM/Camera` mode `02700`, unreadable by MediaProvider FUSE;
    caused camera FD/MediaRecorder failures). Also applies to existing
    misowned directories.
- **`720b05f` Duo: move default density to product build.prop**
  - Patch `0034` moves `ro.sf.lcd_density=320` to
    `PRODUCT_PRODUCT_PROPERTIES` so product build.prop overrides vendor 400;
    built/flashed and verified (`getprop ro.sf.lcd_density` = 320 on fresh
    image, stock 4.14 and 5.4).
- **`d73e74b`** stage qcacld module under `/system/etc/modules/<uname>/`
  (vendor patch 0002 + device patch 0033 bind-mount in `rw-system.sh`).
- **`dcc890c`** include `vendor/surface/config.mk` from product (patch 0032).
- **`6905f91`** PaneManager reports stock pane ids/arrays so Surface Camera
  calls `openCamera` (patch 0031).
- **`b42d5c5`** install matched 5.4 `qca_cld3_wlan.ko` (vendor patch 0001;
  binary staged untracked at
  `aosp/vendor/surface/prebuilts/modules/5.4.302-kuu-5.4+/qca_cld3_wlan.ko`).
- **`34c5b95`** initial display density 320 (patch 0011); **`ba29d72`**
  earlier `/system/lib/modules` bind-mount (superseded by 0033).
- Newest ROM patch files: `patches/duo/platform_system_core/0001-...`,
  `patches/duo/device_phh_treble/0034..0036`, `patches/duo/vendor_surface/0001..0002`,
  `patches/duo/platform_frameworks_native/0001..0002`.


---

## 6. Audio — Working & How It Works

**Current result (verified):** speaker/media playback user-confirmed working;
camera video AAC audio capture now **non-silent** (mean -41.6 dB, max -27.5 dB)
after kernel commit `4605219da`. `sm8150-tavil-snd-card` registers, `/dev/snd`
nodes exist, audio HAL starts, calibration ABI fixed (`f857d5007`), and
`dumpsys media.audio_flinger` shows `AudioOut_D`.

**Microphone DAPM root cause/fix (`4605219da`):** stock 4.14 DT routes mics
through `MIC BIAS` supply widgets (e.g. `DMIC1 <- MIC BIAS1 <- Digital Mic1`).
5.4 ASoC rejects the non-supply -> supply route and ignores supply paths in
`is_connected_ep()` signal connectivity, so the codec capture path
(`AIF1 Capture` -> `DMIC1`/`ADC`) remained unpowered and capture recorded
digital silence even though the mic mux routes were selected. `sm8150.c` now
adds direct machine-mic -> codec-pin routes (`DMIC0..5 <- Digital Mic0..5`,
`AMIC2..5 <- Headset/Handset Mic`) while keeping DT bias routes for micbias
supply. Verified camera video produces non-silent AAC alongside HEVC.

**Still pending physical check:** wired headphone playback/headset-mic. The
jack/GPIO/route path was not user-tested yet.

**Debug path (useful for future):** boot DT sound node `sound-tavil` has
`qcom,wsa-max-devs=<1>`, `wsa-devs=<&wsa881x_70213>`,
`wsa-aux-dev-prefix="SpkrLeft"`, hph-en0/en1 GPIOs, codec stub+ext-disp, and
`qcom,audio-routing` with invalid supply-mic routes. 5.4 machine driver fixes:
register aux WSA dev, fix codec component `of_node` matching/compaction,
drop bogus `wsa-codec.1..4` entries, and set
`card->disable_route_checks = true` (plus `soc-core.c` covering
`of_dapm_routes`) so invalid DT routes don't fail card probe. Debugfs:
`/sys/kernel/debug/asoc/components`, `/sys/kernel/debug/asoc/dais`.


---

## 7. Remaining Tasks / Next Steps (priority)

1. **Done and verified on final boot:** Wi-Fi, storage, stock 400dpi default,
   SELinux permissive init patch/clean kernel, camera preview/photo/video, mic
   capture, screenrecord, SLPI restart_level=RELATED mitigation, **Volume Up
   (`2ca981b22`, user-confirmed)**, **GPU touch boost / swipe lag fix
   (`e94d78d`/patch `0037`, user-confirmed)**, **flashlight Quick Settings tile
   + physical LED (user-confirmed)**, **brightness 80% cap fix
   (`06da1ff4e`, user-confirmed slider reaches 100%)**, and **battery polish**
   (dual bq27742 aggregation, full battery psys properties, no recurring
   battery log spam).
2. **Optional user physical checks:** wired headphone playback and headset
   microphone (user skipped earlier), rear-camera switch/portrait/flashlight
   capture modes.
3. **Battery/charging port complete (optional check 3):** Microsoft 4.14
   `ms-chg.c` / `ms-battery-protection.c` are ported in `2f72bb9ce` with bq
   HVT/manufacturer/protector/SOH helpers, deferred async MSE init fallback,
   and `/sys/kernel/battery` + telemetry sysfs. Verified live on `#132`.
   Optional check 4 (OF `qcom,num-gpios` spam + 4 pre-probe battery lines)
   verified count 0. Note BQ gauges can report `Discharging` briefly while
   host USB limit is below boot load; smb5 charges normally and steady
   current is ~-200 mA.
4. **Cleanup state:** kernel fixes pushed to `duo duo-5.4` (HEAD `2f72bb9ce`),
   ROM `dev-17`/`main-17` pushed to `origin` (HEAD `405103d` + tracked
   `docs/` + camera fix commits; tag `v2026.12.15`), clean kernel tree;
   rebrand merged into `dev-17` (pushed to `origin`) and kernel `duo-5.4`
   at `6ec367ee5` (pushed to `duo`), rebrand branches deleted; release `v2026.12.15` re-rolled with
   `aosp-arm64-ab-gapps-17.0-20261215.img.xz` (sha256 `9ed25c9f...`) and
   `.img.xz.sha256`; final system image `c6066d10...` (embeds 5.4 boot image
   and auto-installs it on first boot via `rw-system.sh`; PaneManager
   folded-left fix `0039`/`cc92a2f`) and boot image `5ee04c04...` flashed
   persistently via fastbootd; dirty-flash stock-4.14 -> auto-install -> 5.4
   hardware test passed with `/data` preserved, then the updated system image
   was dirty-flashed preserving `/data` and folded-left Surface Camera logs
   verified pane `10001`, `isSwitchFront=false`, `openCamera cameraId:0`;
   wlan module hash `8e9de1bf...` unchanged and verified loaded.
   Temporary extra 16G swapfile `/mnt/external/swapfile-duo2` may remain
   active on host. Tracked docs live in `kuu/docs/` (sanitized handoff,
   port history, release notes).

## 8. Important Technical Findings & Corrections

- **DTBO vs 5.4 base DTB phandles (corrected theory):** ABL does correctly
  renumber the stock DTBO's local phandles. On the live device
  `sound-tavil/qcom,hph-en0-gpio = 0x0000047f` and the
  `msm_cdc_pinctrl_hph_en0` node's phandle is also `0x47f`; `qcom,wsa-devs`
  resolves to the correct `wsa881x_70213`. The earlier phandle-collision
  hypothesis for the audio failure was **wrong** — the real audio blockers were
  the DAI-link codec compaction/drop and DAPM route checks (§6).
  - The `204/402` warnings `OF: .../wcd_pinctrl@5: could not get #gpio-cells for
    .../qcom,limits-dcvs@0` are a separate benign issue: the gpiolib OF hog
    scanner sees the property name `qcom,num-gpios` (ends in `-gpios`) and
    tries to parse its first cell (5) as a phandle; 5 resolves to
    `limits-dcvs@0` which has no `#gpio-cells`. It is just log spam; could be
    silenced by skipping `qcom,num-gpios` in the hog scanner if desired.
  - Stock 4.14 base DTB (`kernel_backups/unpacked_boot/dtb11_sm8150_v2.dtb`)
    has the matching stock phandle layout and 4.14 ION bit-number `reg` values
    (e.g. `qcom,ion-heap@22 reg=<22>`), but using it with the 5.4 ION driver
    requires adapting ION heap `reg` parsing/IDs (5.4 expects bitmasks and
    applies `__ffs`). We did **not** switch base DTB; the 5.4 base works for
    display/touch/sensors/audio.
- **ION heap IDs:** 5.4 `include/uapi/linux/msm_ion_ids.h` uses `ION_BIT(n)`
  bitmasks and `ion_device_add_heap` converts with `__ffs`; stock vendor
  userspace uses 4.14 bit numbers (ADSP 22, QSECOM 27, etc.). Do not globally
  change the header/DT — it hung boot earlier. The `/dev/ion` legacy remap in
  `ion_alloc_fd()` is the working solution.
- **Wi-Fi:** `CONFIG_QCA_CLD_WLAN=m` is intentional: uncompressed Image is
  ~35 MB and must stay under the stock 40 MB ABL ceiling, so qcacld cannot be
  built-in. Module name `wlan.ko` (renamed/staged as `qca_cld3_wlan.ko` for
  the stock init script). `icnss`/`cnss-daemon`/WLAN FW are built-in/ready on
  5.4; only module loading is missing.
- **Storage / SoundPicker crash (corrected root cause):** earlier theory that
  5.4 lacked `sdcardfs` plus Phh FUSE-disabled caused unmounted storage was
  **wrong**. The real blocker was the **Codec2 video HAL crash loop** in
  `MediaCodecListGenerator`, which stalled `StorageManagerService` during boot
  (`emulated;0 unmounted due to system locked`). After `850866be6` restored
  the 4.14 video V4L2 ABI, `emulated;0` mounts automatically, storage is
  `/storage/emulated/0` populated, and Sounds/SoundPicker works. Existing ROM
  FUSE settings are fine; **no FUSE ROM patch needed**.
- **Battery:** stock DT has two `ti,bq27742` gauges (i2c buses `qupv3_se17` and
  `qupv3_se1`), plus PM8150B `qcom,fg-gen4` and `ms,pack1_fg`/`ms,pack2_fg`
  in the stock `qpnp,fg` node. Stock 4.14 DTBO overrides the 5.4 SPMI
  charger/fuel-gauge nodes with old 4.14 io-channel lists, so smb5 QG IIO
  channels do not resolve. Kernel `acd671814` adds a dual bq27742 aggregation
  fallback in `smblib_get_prop_from_bms` (weighted combined RSOC, summed
  charge counter/full/full-design, averaged voltage/temp/cycle count, signed
  pack current sum, synthetic ID/debug/time-to-full), populates
  `batt_profile_fcc_ua/fv_uv` in `smb5_init_hw`, and skips FG
  `charge_full_update` when no battery profile is loaded. Verified live via
  battery sysfs and `dumpsys battery`; recurring battery log spam gone.
- **Touch SPI-HID:** `CONFIG_SPI_HID=y`; touch descriptor `wInputRegister=0` ->
  fallback `0x1000`; 25 MHz works now; IRQ is level-high and must be disabled
  at IRQ entry/deferred re-enable; hidden descriptor length 8192; must use
  single full-duplex transfer with separate TX/RX buffers.
- **SELinux:** `CONFIG_SECURITY_SELINUX_BOOTPARAM` is not set in stock 4.14
  or 5.4, and AOSP user-build init has `ALLOW_PERMISSIVE_SELINUX=0` so it
  ignored `androidboot.selinux=permissive` and forced enforcing. ROM patch
  `e4da989` (`patches/duo/platform_system_core/0001-...`) changes init
  `IsEnforcing()` to honor the explicit permissive cmdline on user builds;
  default without the flag is unchanged (enforcing). The kernel
  `selinuxfs.c` hack has been removed and the tree is clean. The boot image
  cmdline carries `androidboot.selinux=permissive`.
- **Video/Codec2 ABI:** stock 4.14 vendor Codec2 HAL expects 4.14 V4L2 ext-ctrl
  and `S_PARM`/`G_PARM` ioctls plus the 4.14 bitrate-mode enum values; 5.4
  removed/changed them. `850866be6` restores them (`msm_v4l2_vidc.c`,
  `msm_vidc.c`, `msm_venc.c`, `msm_vidc_utils.h`).
- **Camera UAPI ABI:** stock 4.14 camera HAL expects Microsoft's 32-byte
  `struct cam_control` (`address`/`databytes`), `CAM_READ_DEV`/`CAM_SENSOR_READ_CMD`
  read opcodes and `struct cam_sensor_fill_req`; 5.4 changed/hid them. Restored
  in `d670ae717` along with req-mgr handle count 64, removal of `operation_mode`
  UAPI, and VFE RD bus init guard. Provider is stable; camera preview, JPEG
  capture, and hardware HEVC video (+ non-silent AAC) are all verified.
  Remaining camera work is only optional rear/portrait/flash-capture testing;
  see also the flashlight tile fix (`06a07a5`, SystemUI binary torch click).
- **DP AUX fix:** `dp_init_sub_modules()` could fail after registering the
  DRM DP AUX I2C adapter, leaving a dangling `dp_display/i2c-3` kobject whose
  `uevent` writes crashed. `cde45f297` deregisters the AUX adapter on that
  error path; `fs/sysfs/file.c` hack removed. Do **not** DT-disable `sde_dp`
  (breaks DRM `/dev/dri/card0`).
- **Density/launcher:** Launcher3 `RotationHelper` only allows rotation for
  "large screens" (`smallestSizeDp >= 600` or desktop/external). Single panel
  1350x1800 @400dpi = 540dp -> `NOSENSOR` (portrait). Density 320 = 675dp ->
  rotates. The taskbar-all-icons LSPosed module's notes also assume density
  320 (2x).
- **Kernel version/uname:** `CONFIG_LOCALVERSION="-kuu-5.4"`;
  `LOCALVERSION_AUTO` disabled; kernel tree is clean (no uncommitted hacks).
  The `+` in `5.4.302-kuu-5.4+` comes from `scripts/setlocalversion --short`
  because HEAD is not at an exact annotated tag — not from a dirty tree — so
  a clean build keeps the same uname/module vermagic. Rebuild `wlan.ko` after
  kernel commits to keep the staged module synced.
- **Legacy V4L2 buffer flags / high-res encoder size:** old 4.14 OMX uses
  4.14 flag bit positions (translated in `msm_vidc.c`) and 4.14
  `VENUS_BUFFER_SIZE()` for NV12_UBWC, which is larger than 5.4's layout above
  1920 width. The old stack passes 4.14-derived `bytesused` with a 5.4-derived
  plane length; `msm_vidc_qbuf` clamps `bytesused` to plane length so vb2
  accepts the buffer. Both fixes are required for high-res screenrecord/camera.
- **SLPI:** SLPI fatal `NOC_error.c:310` was seen during camera tests; root
  cause still unknown. `phh-on-data.sh` sets SLPI `restart_level=RELATED` early
  at boot so SSR does not trigger a full SoC reset/panic. Verified SLPI stays
  `ONLINE`/`restart=RELATED`; no SLPI crash/reboot during extensive camera/
  photo/video testing after mitigation.
- **Media storage permissions:** stock sdcardfs left `DCIM/Camera` owned
  `media_rw` mode `02700`; MediaProvider FUSE couldn't traverse it, breaking
  camera file creation/MediaRecorder. `phh-on-data.sh` recursively adds group
  access to `media_rw` dirs/files missing group bits; `Camera` directory was
  also recreated cleanly. Verified photo save and video finalize.
- **H2B BufferQueue:** old HIDL 1.0 `QueueBufferInput` layout differs from new;
  flatten/unflatten shifted fields causing `-22` on every queueBuffer and
  virtual display `-38`. Fix converts fields explicitly in
  `H2BGraphicBufferProducer.cpp` (ROM patch `a56a94f`).
- **Boot flow / stock fallback:** `adb reboot` from 5.4 -> stock 4.14 -> the
  listener detects 4.14, reboots bootloader, `fastboot boot` test image. The
  stock 4.14 kernel is the safety net (`/data` shared); never flash.
- **Crash check:** `dmesg | grep -iE "Kernel panic|Oops|BUG:"` can false-match
  "debug" (case-insensitive `bug:`). Camera provider is now stable without a
  crash loop on `d670ae717`/`cde45f297`; a one-time provider death was seen
  once after piping `dumpsys media.camera | head -80` on an earlier boot and
  was not reproduced (avoid piping that dumpsys into `head`). Do not `cat
  /sys/kernel/debug/gpio` on 5.4 (hangs/drops USB).

---

## 9. Quick Debug Recipes

- Live state:
  ```bash
  adb -s <serial> shell 'uname -r; getprop sys.boot_completed'
  adb -s <serial> shell 'cat /sys/bus/spi/devices/spi1.0/ready; cat /sys/bus/spi/devices/spi1.0/bus_error_count'
  adb -s <serial> shell 'dumpsys sensorservice | head -5'
  adb -s <serial> shell 'dumpsys battery | grep -E "level|status"; for p in /sys/class/power_supply/bq*; do echo "$p $(cat $p/capacity)/$(cat $p/status)"; done'
  adb -s <serial> shell 'cat /proc/asound/cards; ls /dev/snd'
  adb -s <serial> shell 'wm size; wm density; dumpsys window displays | grep -E "mCurrentAppOrientation|mRotation="'
  adb -s <serial> shell 'sm list-volumes all; ls /storage/emulated/0 | head'
  ```
- Camera / video / storage:
  ```bash
  adb -s <serial> shell 'dumpsys media.camera | grep -E "Number of camera devices|Active Camera Clients|Camera [0-9]+|Device [0-9]+ status"'
  adb -s <serial> shell 'logcat -d -b all | grep -aE "CameraService|CamX|CHI|CameraApp|CameraController" | tail -80'
  adb -s <serial> shell 'logcat -d -b all | grep -aiE "codec2|MediaCodecListGenerator|CCodec|Codec2" | tail -80'
  ```
  Camera app APK/DEX inspection: `/tmp/SurfaceCamera.apk`,
  `/tmp/sc_dexdump.txt` (`dexdump -d` of classes.dex).
- Wi-Fi (after ROM flash):
  ```bash
  adb -s <serial> shell 'ls -l /vendor/lib/modules /system/lib/modules /system/etc/modules/5.4.302-kuu-5.4+; lsmod | grep wlan; ip link show wlan0'
  adb -s <serial> shell 'dmesg | grep -iE "wlan|qcacld|icnss|cnss|wlan_fw" | tail -60'
  ```
- Audio:
  ```bash
  adb -s <serial> shell 'dmesg | grep -iE "sound-tavil|snd_soc_register_card|Sound card|msm_audrx_init|failed to init SLIMBUS"'
  adb -s <serial> shell 'cat /sys/kernel/debug/asoc/components; grep -iE "tavil|wsa|stub" /sys/kernel/debug/asoc/dais'
  ```
- Device DT inspection (permissive):
  ```bash
  adb -s <serial> shell 'p=/sys/firmware/devicetree/base/soc/qcom,msm-audio-apr/qcom,q6core-audio/sound-tavil; for f in "$p"/*; do echo "$(basename "$f"): $(od -An -tx1 "$f" | tr -d "\n" | head -c 120)"; done'
  ```
  Remember DT cells are big-endian for phandles: phandle 0x47f bytes are
  `00 00 04 7f`; `od -tx4` on little-endian host shows `7f040000`.
- DTBO/DBT tools:
  - `fdtget -t x /tmp/dtbo4.dtb /fragment@33/__overlay__ qcom,hph-en0-gpio`
  - `out/scripts/dtc/dtc -I dtb -O dts <file.dtb>` to decompile
  - Stock DTBO has `__symbols__`, `__fixups__`, `__local_fixups__`.
- Capture logs: `/tmp/duo_listener.log`, `/tmp/duo_captures/<boot_id>_stream/dmesg_latest.txt`,
  `/tmp/duo_captures/<boot_id>_{early,wait,final,touch}/`.
- Reboot to test a new image: rebuild/repack `boot_54_live_android.img`, then
  `adb -s <serial> reboot`; listener routes stock -> fastboot -> image.
  Wait ~2 min for full boot. If device hangs/no USB, the user can force power
  off; listener will boot the current `boot_54_live_android.img` from stock or
  fastboot. Keep a known-good backup before risky DTB/Image changes.

---

## 10. Handy File Pointers

- Kernel audio: `techpack/audio/asoc/sm8150.c`, `msm_sm8150_dailink.h`,
  `codecs/wcd934x/wcd934x.c`, `codecs/wsa881x.c`, `soc/pinctrl-wcd.c`,
  `sound/soc/soc-core.c` (route checks),
  `techpack/audio/include/uapi/audio/linux/msm_audio_calibration.h`
  (calibration ABI; keep `MSM_CMA_MEM_ALLOC` undefined).
- Kernel video/Codec2: `techpack/video_kona/msm/vidc/msm_v4l2_vidc.c`,
  `msm_vidc.c/.h`, `msm_venc.c`,
  `techpack/video_kona/include/uapi/vidc_kona/media/msm_vidc_utils.h`.
- Kernel camera: `techpack/camera-msmnile/include/uapi/camera/media/cam_defs.h`,
  `cam_sensor.h`, `cam_req_mgr.h`,
  `drivers/cam_sensor_module/cam_sensor/cam_sensor_core.c`,
  `drivers/cam_sensor_module/cam_actuator/cam_actuator_core.c`,
  `drivers/cam_isp/isp_hw_mgr/isp_hw/vfe_hw/cam_vfe_core.c`.
- Kernel DP: `techpack/display/msm/dp/dp_display.c` (AUX deregister error path).
- Display: `techpack/display/msm/dsi/dsi_panel.c`, `dsi_display.c`,
  `dsi_ctrl_hw_cmn.c`, `dsi_defs.h`; panel selection via
  `drivers/soc/qcom/socinfo.c` + `platform_types[]` in `dsi_display.c`.
- Touch: `drivers/hid/spi-hid/spi-hid-core.c/.h`, `drivers/spi/spi-msm-geni.c`.
- ION: `drivers/staging/android/ion/ion.c` (`ion_alloc_fd` legacy remap),
  `include/uapi/linux/msm_ion_ids.h` (5.4 bitmasks — do not change globally).
- Battery: `drivers/power/supply/qcom/smb5-lib.c`,
  `drivers/power/supply/bq27xxx_battery*.c`.
- Haptics: `drivers/input/misc/da7280.c/.h`.
- ROM patches: `kuu/patches/duo/device_phh_treble/` (0011 density,
  0030 module bind-mount, 0033 read modules from system/etc/modules,
  0034 density product prop, 0035 media dir perms, 0036 SLPI SSR related),
  `kuu/patches/duo/platform_frameworks_native/0002` (H2B fix),
  `kuu/patches/duo/platform_frameworks_base/0022` (SystemUI binary
  flashlight tile click fix),
  `kuu/patches/duo/vendor_surface/` (0001/0002 module install),
  `kuu/patches/duo/platform_system_core/0001` (init permissive honor).
- Storage/FUSE: no longer a blocker/code change needed (Codec2 fix resolved
  mounting; existing ROM FUSE settings work).
- Camera app analysis: `/tmp/SurfaceCamera.apk`, `/tmp/sc_dexdump.txt`.
- Older detailed logs: `HISTORY.md` Sections 8–11.

## 11. Suggested Next Action After Compaction

Investigate the stale no-hinge overlay after an on/off round trip.
Check the package parser cache and resource resolution separately.
Verify both effective resources and actual split bounds before promotion.
Use distinct apps when checking pair restore in Recents. Avoid repeated
restarts to clear the divider. The last attempt stalled before ADB.
Coordinate any further device work with the owner.

Check the current release and [signed manifest](../../config/ota-signed.json)
before beginning another update. Do not reuse a tag or build number.
Read [the installation prerequisites](KUU_OTA_PLAN.md) before attempting
in-place updates. Do not experiment with slot selection on the owner's Duo.
Use [the startup analysis](STARTUP_CRASHES.md) to distinguish the four
aborts from the three independent retries. The phone remains the
owner's daily device. Coordinate a restart and return it after testing.

For idle power, read [NEXT_AGENT_POWERFIX.md](NEXT_AGENT_POWERFIX.md).
Keep the #181 experiment local. The unplugged test is complete. Use
the elapsed BatteryStats timeline in `scratch/retry181` for Wi-Fi. GCC
and two ICC links remain unresolved. Leave NPU and ALC unchanged.

**Historical (2026-12-18):** device was on
`kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-noapphandle.img`
sha256 `57e2f2b61c2d3fd04e9ef6d279e090f67aebe2f55a621ffca80019841ed5ed30`
(`IMAGE_OK`; includes `platform_frameworks_base/0029`–`0037`, Launcher3
`0013`–`0015`, PostureProcessor `0002`–`0004`, treble_app `0005`,
device_phh_treble `0043`, vendor_gapps `0006` — kuu `c1afb69`/`27cd60f`,
AOSP `frameworks/base` `530a03156`/`4aeb64c05`/`351e380bf`/`e46f4d044`,
Launcher3 `07a8bdd`/`f2d8827`, PostureProcessor `c0f0261`/`e29decd`,
treble_app `7354ad7`, device `6780d82`, gapps `f58fdc5`; see the 2026-12-18
bullets under "Key paths"). Dirty-flashed via fastbootd to `system_a`
(`/data` preserved); boot verified `sys.boot_completed=1`, slot `_a`, kernel
`5.4.302-kuu-5.4+`, no crash logs. Hardware-verified on this image (folded
single-panel): fullscreen apps have no top-center app handle. Pending:
unfolded dual-panel verification that split panels have no app handles and
that Kestrel's link tap enters hinge-pinned split when Firefox already has a
normal-launched task; plus previous pending items (deep-shortcut hardware path,
running-task `startTasks` hardware path, shortcut drag hardware check, 4-pane
nested replacement, Treble Settings UI visual check, broader prior
entry-point/nested split regression checklist, battery health check).
Previous image:
`aosp-arm64-ab-gapps-17.0-20261218-kuu-autosplit.img` (sha `44abbb23...`,
Taskbar auto-split hardware-verified); earlier `deeplink.img` (`7b732c0a...`,
superseded before flashing); previous
`spanlaunch.img` (sha `ea68ab46...`, default spanning verified); previous
`hingespan.img` (sha `29fc1a6b...`, hinge spanning verified); previous
`nopeek-hallfix.img` (sha `12d21d40...`,
Peek removal + Hall dedup hardware-verified; stale approved listener note in
dirty `/data/system/notification_policy.xml` unchanged); previous
`hinge300.img` (sha `518836e5...`); previous `panels2.img` (sha `88e0797f...`);
previous `panels.img` (sha `43e57c2b...`); previous `halfpanel6.img` (sha
`a4020f2b...`); released image `aosp-arm64-ab-gapps-17.0-20261215.img`;
previous dogfood image (sha `c4bbffdd...`, kernel `5.4.302-kuu-5.4+ #140`).

1. Release `v2026.12.15` is published on clean kernel `2f72bb9ce` + system
   image `6641e7e1...` (`.img.xz` `65540205...`; pushed kernel `duo-5.4`;
   ROM `dev-17`/`main-17` at `405103d` + tracked `docs/` commit, tag and
   GitHub release updated), with
   the 5.4 boot image bundled at `/system/etc/duo/boot.img` and auto-installed
   to `boot_a` on first boot (hardware-verified stock 4.14 -> 5.4 dirty test,
   `/data` preserved). Volume-up, 400dpi default, GPU touch boost, flashlight,
   brightness 100%, battery reporting, MSE charging/battery protection,
   OF/battery boot-log cleanup and the full-resolution H.264 screenrecord fix
   are verified. Rotation/edge-case sweep passed. Final boot and system images
   are flashed persistently; device is on `6641e7e1...` + 5.4 (`#132`).
2. Remaining work is optional verification/polish: wired headphone/headset mic
   physical test and rear camera/portrait/flashlight capture modes.
3. If rebuilding the ROM image: stage assets with `stage-wifi-module.sh` and
   `stage-boot-image.sh`, add temporary swap for soong (>30 GB peak on this
   host), keep `androidboot.selinux=permissive` cmdline, preserve the
   `5.4.302-kuu-5.4+` module path, and remember the new SystemUI patch 0022
   is required for Quick Settings flashlight tile clicks on binary-torch
   hardware. When changing the kernel, update `prebuilts/boot/5.4/boot.img`,
   `EXPECTED_SHA` in `stage-boot-image.sh`, and `EXPECTED_BOOT` in
   `verify-image.sh`.

## Input listener regression on 2027010103

On January 1 Android froze the TrebleApp process at 17:25:47.389.
The X5 Lite attached at 17:28:14.956 and detached at 17:28:33.996.
Opening System updates resumed the same process at 17:58:09.181.
At 17:58:09.185 Android recorded a fatal null device in
`Desktop.onInputDeviceAdded` (Desktop.kt line 39). The stack did not
record the input ID, so the GameSir is a plausible trigger. The next
launch showed “Kuu is up to date” and build 2027010103.

`EntryService` registers this listener on the main looper. Its startup
exception handler cannot catch a later callback. Android 17's
`InputManagerGlobal` queues the ID, and `getInputDevice` can return null
if that ID disappears before lookup. Patch 0019 skips stale adds and
removes only tracked port associations. The old map of device objects
served only removal logging and could also fail on a null entry.

For the next build, leave Kuu Settings in the background until the
events log records `am_freeze` for `me.phh.treble.app`. Attach and remove
the controller before opening System updates. Confirm the same process
resumes, the first launch reports the expected build status, and no new
`am_crash` appears. Repeat with the controller left attached, verify D-pad
input and try two unplug/reconnect cycles. With an external display,
verify a mapped input port is released on unplug.
