# Power follow-up for Surface Duo 1

Read PROMPT.md and the current HANDOFF.md snapshot before connecting.
The six-hour #159 control and 45-minute #181 test are complete. Their
loggers were removed. #159 was the installed kernel during those tests.
The December 27 startup work subsequently upgraded the phone to #182
and then #183.
See [the charging investigation](USB_CHARGING.md) and the handoff for
the latest tested build. Verify both the installed and running kernels
before making comparisons. Keep the #181 SPMI change local and leave
wireless debugging enabled at the owner's request.

No boot while the owner is asleep. Keep it quiet and avoid alarms
or screen wakes. No new boot without the owner nearby
to recover a possible logo stall. Always use the open Duo on USB for
a temporary boot. Verify its identity, actual running kernel, charge
on both packs and SPI status first. The PC port can lose charge under
load. Warn the owner well before 30% and skip a temporary boot below
48% on either pack. Do not retry #173, #174, #175, #177, #180 or the
startup NPU-tag variant of #172.

## Earlier tests on December 26

- The December 25 kuu-uffd build (#159) was on slot A during these tests.
  Android completed startup and the SPI controller reported ready after
  all three recoveries. #178 and #179 started successfully with the
  Duo open and the original NPU policy. The stall cause is unresolved.
- Kernel `be5ef98d0` on `duo/duo-5.4` is the touch fix tested on #170.
  It is absent from #159. #171 recovered from controlled resets and
  a lost descriptor. #172 recovered a spontaneous reset during D2 exit
  at unplug in 259 ms. There were transient feature failures and a
  release warning. The same vendor daemon reopened the replacement HID.
  The original reset trigger remains unresolved.
- #172 released the GCC boot holds, then QDSS, then both outstanding
  interconnect providers. All 15 unplugged samples showed MC0 sleep
  (0,16327) and SH0 sleep (0,8560), exactly as predicted from the NPU
  DDR client. All firmware sleep counts stayed zero. Android suspended
  93.70% and APSS slept 95.02%. Nominal charge fell 59 mAh in 1345.25 s
  (157.9 mA). No battery improvement established.
- #173 and the DTB-only NPU variant of #172 stalled before ADB.
  #173 combined TSPP, SPMI and qcrypto changes with the original NPU
  setting. The #172 variant changed the NPU tag. Recovered #159
  after both. No pstore evidence. #177 also failed
  to reappear over USB at 18:48 PST with the unchanged #172 DTB.
  No logger was installed by that attempt. See HISTORY.md.
- #178 confirmed an ALC vote of `0x2000000f` on Apps DRV 2.
  The reply had both completion bits, valid=1, X=0 and Y=15.
  #179 reproduced the same reading twice, once on USB and once
  after a folded, unplugged baseline. A single manual stock active
  release (0x40000000) on #179 produced a zero readback at boot
  second 1877. No hardware ALC command ran at boot. No repeat writes.
  The optional DDR table was unavailable. See `scratch/alc179`.
- #179 baseline samples 05–13 cover 919.49 seconds with QDSS at
  zero, all ten providers synchronized, the same MC0 and SH0 pairs
  as #172 and zero firmware counts. Android suspended 94.05%, APSS
  slept 94.48% and nominal charge fell 41 mAh (160.5 mA). All 14
  samples had USB absent, wireless debugging and TLS off, Wi-Fi on,
  Dozing and SPI ready with no reset or error. See HISTORY.md.
- After the ALC release on #179, the same boot recorded another
  14 samples across 1380.14 seconds with the same five sleep pairs.
  Android suspended 92.76% and APSS slept 93.66%. No entries on any
  SoC counter despite 252 successful suspends. ALC still read zero
  after the test. The estimated current was 166.94 mA. No improvement
  established. The ALC comparison and on-device cleanup are complete.
- #180 confirmed one NPU devfreq suspend reference, zero power users,
  disabled firmware, zero average, peak 7980 MiB/s and all six
  retained interconnect requests. The wired ALC query was completed
  at 188 seconds. Do not repeat it. Both packs were at 94%.
- The 12 samples in #180 A cover 1059.75 s with 223 successful
  suspends and 223 new platform calls, each with XO zero. After the
  two handoffs, samples 06–11 cover 509.42 s. Android suspended 92.36%
  and APSS slept 93.65%. The nominal slope was 162.5 mA. No AOSD, CXSD
  or DDR entries or duration. The latest paired cache occupied 13/48
  slots in each direction, including six individual resources. Both
  firmware and the core reported off for the NPU.
- At boot second 1478 the driver and six clients reported zero peak
  after the single manual release, with the original tag and limits
  intact. No verified later suspend data, hardware acceptance,
  charge or touch result on that boot. No ALC release. On recovery
  the main PMIC reported a cold cable start and PS_HOLD power-off.
  Android reported reboot. Both shutdown and restart paths drop
  PS_HOLD. The trigger and timing of the prior loss remain unknown.
- Host replay matched the five measured groups in all 15 #172 samples.
  It predicts five peaks would clear without an NPU sleep request.
  Both firmware record layouts match. The 5.4 reader preserved counts
  for sub-second synthetic sleeps. Firmware behavior remains unproven.
- `scratch/after180` reproduced all 180 saved BCM address/data pairs
  from #180 A. The final awake read included UFS and serial traffic.
  Never substitute those votes for a suspend snapshot. The available
  inputs do not implicate the batch split or a missing Apps wake
  response request. See HISTORY.md for the limits of the host checks.

## December 26–27 control on installed #159

- `scratch/night159/README.md` has offline verification steps. All
  24 native reads span one boot with Hall closed, USB absent, Wi-Fi
  enabled, wireless debugging and TLS off, and Android Dozing. The
  first and final reads are 22,036.524 seconds apart. Non-waking
  waits and shell checks can run late. Use the native clock brackets.
- Android suspended 94.39%. The independent APSS profile showed
  95.50% asleep. All three firmware records retained zero
  counts and durations through 3,334 successful suspends.
  Whole-chip sleep remains unresolved.
  The gauges lost 420 and 109 nominal mAh, about 86.4 mA total.
  Different charge levels, temperatures, radios, builds and durations
  prevent a controlled comparison to #179 or #180 A.
- Android recorded 3,201 WLAN_CE_2 reasons using elapsed increments
  (3,200 by wall labels) and 233 aborts. Of these, 113 named ICNSS
  returning -11 in suspend_noirq. That code
  covers several paths. See `scratch/night159/icnss`. The later
  #181 logs identify 18 actual wake-flag retries on that boot only.
  Do not bypass the Wi-Fi veto.
  IRQ 29 is the shared SPMI peripheral interrupt. Its 108 records
  cannot be assigned to the RTC or either battery by count alone.
- At 22:19:31 the SPI controller reset while leaving D2. The driver
  recreated HID in 24 ms before USB removal. The reset count stayed
  at one. No sampled SPI errors. No physical swipe check after this
  fold. The bare `wm shell splitscreen` command can crash System UI.
  Use `wm shell help` to list supported operations.
- The prior #180 evidence is in `scratch/idle180/current.md`,
  `A-idle.sha256` and `recovery.sha256`. The phone cold-started on
  cable insertion at 22:03. There is no B result. Keep #180 retired.
  The #159 observations are separate and cannot supply that result.

## Supplier checks on the host

See `scratch/ownership/README.md` for the driver name conflict and
the separate UART, TSPP and KGSL checks. Kconfig, compiled objects,
merged trees and supplier callbacks were checked offline. No vendor
probe or battery improvement is established. `scratch/clocks159`
checks awake reference counts. `scratch/acv180` compares Kuu's ACV
calculation against the Microsoft implementation using #180 inputs.
`scratch/rails180` reproduces the individual RPMh cache commands.
Its regulator wait-flag experiment remains off-device and separate
from #181. No observed sleep or wake command changed in that model.

## December 27 temporary #181

The candidate in `scratch/fused181` starts from the exact #170 control.
On the PC run `bash replay.sh` and `python3 linked.py`. They check
the retained artifacts, replay the SPMI probe and supplier paths and
verify the linked driver against the ARM64 objects. The private build
tree was restored to #170. Do not package its output as #181.

The open Duo completed Android startup about 35 seconds after kernel
start. Both displays passed a physical swipe test. The debug fuse
was set. The driver now completes probe without creating a controller.
Only the normal SPMI bus and its six devices appeared. The debug link
changed from available to active, AOP synchronized and QDSS enable and
prepare counts dropped from 1 to 0. GCC and the aggregation and memory
interconnects were still at 0. The NPU and ALC policies were untouched.

Read the QDSS enable and prepare counts separately from the rate.
On #172, #179 and #180 the two counts fell to zero and the rate
stayed at 1. The driver caches its last enabled level. The mailbox
receipt confirms transport only. The success log was diagnostic
and is absent on #181. See `scratch/qmp-ack`.

The display and Apps controllers use separate voters. On all 40
resumed snapshots in #179 A, #179 B and #180 A, the display RSC,
display processor and rotator had zero requests. The three
critical display branches alone can remain prepared. The independent
awake #159 endpoint matched both predictions. All 44 display client
entries were zero, the three branch counts were 1/2/2, and seven
prepared children accounted for all seven bi_tcxo references.
See `scratch/display159` and `scratch/clocks159`. No live clock
summary provides an in-suspend reading.

### Folded #181 result

The candidate was committed locally as `a9b9964f2` after verification.
The booted image remains private. The regenerated SPMI object, ordinary
arbiter, core and DTB matched the intended artifacts. No packaged
boot image changed. The saved format patch is under `scratch/fused181`.

Seven guarded samples span 2,701.021 seconds with Wi-Fi enabled and
wireless debugging off. Hall stayed closed, both packs cooled, the
SPI reset count stayed zero and no error appeared. Android suspended
92.06% (492 successes, 50 failures). APSS reported 93.97% asleep.
All three firmware records stayed zero. AOP remained synchronized
and QDSS stayed at zero enable count. The combined nominal loss was
88 mAh, about 117.3 mA. This started at 59% and 60% on warmer packs
than #159. No matched battery gain established.

In `scratch/trial181` follow README.md for offline replay. The raw
window and cohorts reports retain the original wall labels. Use
`scratch/retry181/timeline.py` for individual wake times. A 14.425 s
history offset after 10:06 changes the estimate from 478 to 479
WLAN_CE_2 reasons. The final one is 72 ms inside the estimated
window. All 48 aborts survive either method. Eighteen of 21 ICNSS
retries show the actual PMO initial-wake flag. The earliest three are
outside the saved driver tails. The firmware may have been signaling
a real wake. Leave the Wi-Fi veto intact.

After return, the same eight interconnects had synchronized. Both
`1700000.interconnect` and `soc:interconnect@0` still awaited TSPP
and qcrypto. GCC also awaited the KGSL IOMMU and UART as well as
TSPP. The separate qcedev driver had eight idle requests. The six
NPU paths retained tag 0, average zero and peak 8,367,636 kB/s.
A vendor registration change would also change suspend and resume
requests. See `scratch/icc181`. Never combine it with a TSPP change.

## Paired wireless ADB on #181

**Finished at 11:41 PST. The Duo is back in daily use.** Leave
wireless debugging on as requested. Both packs were at 52% or higher
and touch was ready. The optional longer comparison in
`scratch/cadence181` stopped in the first default window. No paired
charge result. No private server, pending logger or physical handoff.
Do not restart these tests. The normal paired connection is active.

In four 135 s screen-off observations, the existing PC server sent
252 idle segments over its two windows. The dedicated server with
a 30 s TCP keepalive sent nine in its two windows. Neither carried
application data during the idle periods. Android suspend was 71.25%
and 95.14% respectively. The independently reported APSS fractions
were 75.00% and 95.83%. WLAN_CE_2 reasons fell from 264 to 41.
See `scratch/interval181/README.md` and HISTORY.md.

The interval belongs to the PC server. For an otherwise stopped
server on a dedicated test host, set `ADB_TCP_KEEPALIVE_INTERVAL=30`
in the environment of the new server. Check the actual idle cadence.
A new client cannot change a live server's environment or an existing
socket. Longer intervals can delay detection of a dead connection.
Keep the shared server running. Do not unpair devices, change adbd,
stop the shared PC server or issue an unqualified disconnect. The
successful comparison used a private UNIX socket, disabled discovery
for that instance and moved just the idle, verified Duo transport.
The default server reconnected directly to the paired TLS address
when the mDNS record expired. Verify the model and serial before
using it. The local checks do this without printing the address.

If the paired name returns while a direct connection exists, check
for two sockets to the same device. That invalidated one observation.
Verify both identities and that no client is using the direct connection
before dropping any duplicate. This was resolved before handoff.

## Where to resume

Review `scratch/history181/README.md` for the PC reproduction of a
history timestamp jump and missing wake reason at fragment rollover.
Use the elapsed increments in existing captures. The candidate is
off-tree and has no hardware validation. `scratch/step181` compares
the high-current intervals in three older trials. The cause is open.
Keep the remaining GCC and interconnect work separate from the
history issue. No further phone access is needed for this checkpoint.

## What each sleep counter measures

- Use the change in BOOTTIME minus the change in MONOTONIC for Android
  suspend duration. Use `/sys/power/suspend_stats/{success,fail}` for
  the kernel results. The second field in `/proc/uptime` sums idle
  time across CPUs.
- In this 5.4 tree, `lpm_stats/suspend` counts platform preparation
  through the wake callback. It excludes a device noirq failure and
  includes later failures, for example pending wake before firmware
  entry. On the #159 control it counted 3,379 returns versus 3,334 OS
  successes. Its wall-clock duration includes overhead.
- `/sys/kernel/debug/lpm_stats/llcc-off` is at the root of that
  directory, without an L3 subdirectory. The count includes runtime
  idle. System suspend passes zero start and end times for this
  statistic. Use the two RSC profile timestamps for APSS duration.
  The three firmware records describe deeper states separately.
  See `scratch/lpm181` for the host replay and its assumptions.

## Reference for a future unplugged comparison

Use the controls for the actual boot and expected request. Each
experiment has its own directory and checksums.

1. Compare folded, unplugged, wireless debugging disabled, same Wi-Fi
   state. Check the Hall sensor at both ends. The committed display
   override can remain OPENED when folded after screen-off. The
   framework base state alone is ambiguous. USB removal can
   wake this device. Allow extra time for non-waking waits. No audible
   tests or Clock app. Keep samples from a single boot with USB absent.
2. Compare actual QDSS references, provider sync flags and next-flush
   BCM snapshots through all three stages. Check MC0 and SH0 sleep
   votes alongside firmware counts and durations. If the votes clear,
   establish whether firmware counters advance before or after each
   handoff. Record Android and APSS residency separately. A single
   short gauge interval cannot establish a sustained battery gain.
3. If the firmware counts still stay zero, inspect remaining sleep
   requests and regulator consumers before blaming firmware. Do not
   apply blanket link exemptions or directly gate hardware clocks.
   Avoid packaging diagnostic probes, injected faults or stale output
   from `scratch/unfold165/kernel/out`. The isolated source was restored
   to the #170 candidate after the last build.

Run the per-image `analyze.sh` after verifying the raw logs. The
stable phases on #172 covered 203, 117 and 834 seconds. Exclude the
two mixed intervals when comparing phases. A healthy positive result
can be checked with an hour-long run after adapting the #177 template.

Run `python3 ddr.py .` after validation. Compare low-power mode
and frequency row deltas separately. An unavailable table gives no
evidence for or against sleep. A changing frequency row only establishes
activity in that part of firmware telemetry. Do not add different
modes together without establishing their meaning.

Run `python3 clients.py .` within the current window directory. Inspect the two I2C
runtime states and nonzero sleep-capable clients recorded immediately
after resume, before the gauge reads. Compare with a fresh suspend
snapshot. A gauge read can raise its own GENI request for a fraction
of a second. Keep the PM error, device and step histories separate.
See `scratch/npu-requests` for the vote signatures and why a live
minimum-frequency reset can unexpectedly restore a high peak.

For the platform suspend capture on #180, run
`python3 ../rpmh-platform/decode.py A/results/NN.raw` from
`scratch/idle180` with a verified sample name. The active governor floor issue
in `scratch/devfreq-floors` is separate from the NPU sleep tag.
The SPMI change tested on #181 is independent of the ALC check.
Never retry #173 or its combination of changes.

Set `run` to the absolute path of the validated result directory. Run these host checks from
`scratch/away159` and review the power event log.

```sh
python3 master-bounds.py "$run"
python3 gauge-windows.py "$run"
```

On #172, Android and all five reporting masters had at least 80.6%
overlapping reported sleep after both handoffs. Firmware counts stayed
zero. Sampled discharge rose in the middle of the run. This also happened
on #165 without either handoff. Compare the complete window and the
portion starting at the first sample at least 600 seconds after sample
00 within a stable phase. See HISTORY.md for the assumptions and the
separate, unbooted BCM batching and ACV experiments.

## Interpreting charge

The deployed driver uses nominal available charge at 0x0c where
Microsoft used remaining charge at 0x10. Report the nominal slope and
the signed AverageCurrent samples separately. The new logger sums both
packs on the host. Run `python3 compare.py "$run"` in
`scratch/gauges177` to compare gauge SOC, aggregate calculation,
MSE telemetry and optional level override. Hardware changes to gauge
reporting are deferred. Never use per-pack `charge_counter` for this
check. That attribute accesses a manufacturer data block.

## Separate wired cooling check

#176 contains the touch commit and a candidate fix for a 65-character
regulator consumer name. Use `scratch/regulator176/README.md` when the
owner can assist with a boot failure. Look for a successful probe,
the full sysfs name, an active link and all four low-temperature
MMCX mappings while retaining the 90 existing zones. Never force
cooling states. Do not attribute an idle current change to this fix
without controlled measurements. Never flash these tests.

## Read-only checks

Set `serial` to the wired Duo serial in PROMPT.md. Never read
`/sys/kernel/debug/gpio`. Preserve user data and follow the remote and
fastbootd restrictions. Never flash a test image or the DTBO.

```sh
adb -s "$serial" devices -l
adb -s "$serial" shell 'uname -v; cat /proc/uptime /sys/class/power_supply/battery/{capacity,current_now}'
adb -s "$serial" shell 'getprop sys.boot.reason; cat /sys/bus/spi/devices/spi1.0/{ready,*error_count,device_initiated_reset_count}'
adb -s "$serial" shell 'cat /sys/power/soc_sleep/stats /sys/power/suspend_stats/{success,fail}'
adb -s "$serial" shell 'grep npu-npu-ddr-bw /sys/kernel/debug/interconnect/interconnect_summary'
```

On another natural reset, capture RESET_RESP, descriptor, HID and
TOUCH-DAEMON logs before they rotate. Correlate a release message with
actual wake-lock ownership and failed suspends. Capture the full kernel
stack for any recurrence of the memory accounting warning fixed in #159.
