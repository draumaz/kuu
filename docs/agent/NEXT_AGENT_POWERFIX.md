# Power follow-up for Surface Duo 1

Read PROMPT.md and the current HANDOFF.md snapshot. **Back on #159.**
The Duo cold-started when the owner plugged in USB at 22:03 PST.
The #180 test is over. Never repeat the NPU release. At 22:19
the owner folded and unplugged the Duo after a separate six-hour
control was armed on the installed kernel. Both packs were at 93%.
Expect the wireless debugging service to disappear until the logger
finishes. Do not restart a capture on a stale host listing.

No boot while the owner is asleep. Keep it quiet and avoid alarms
or screen wakes. No new boot without the owner nearby
to recover a possible logo stall. Always use the open Duo on USB for
a temporary boot. Verify its identity, actual running kernel, charge
on both packs and SPI status first. The PC port can lose charge under
load. Warn the owner well before 30% and skip a temporary boot below
48% on either pack. Do not retry #173, #174, #175, #177, #180 or the
startup NPU-tag variant of #172.

## Verified state on December 26

- The December 25 kuu-uffd build (#159) remains installed on slot A.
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
  Recovered #159 after both. No pstore evidence. #177 also failed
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

## Overnight control and recovery evidence

1. The evidence in `scratch/idle180/current.md`, `A-idle.sha256` and
   `recovery.sha256` covers the last valid #180 A sample, the one
   withdrawal and the cold return to the installed slot A. No B
   measurement. The remaining inert helper was verified and removed.
   The prior #180 scripts are historical. Do not run them again.
2. Use only `scratch/night159` for the new observation. Poll the
   paired service on the host. After it returns, use
   `bash retrieve.sh` once. Save any early exit and check the boot
   ID and two gauges before continuing. A normal run is 25 readings
   about 900 s apart. The waits do not wake a sleeping device.
   Check the actual duration, Hall state, USB, Wi-Fi, debugging and
   TLS for each sample. The logger stops early if either pack reads
   below 56% or reaches 40 °C. No change to clock or NPU policy.
3. Compare the existing debug clock and supplier state, cumulative
   suspend successes and failures, Android suspend, master residency,
   firmware counts, gauge slope and touch resets. Check the local and
   remote hashes before `bash clean-remote.sh`. No platform cache
   parameters are available on #159. This is a separate control.
4. Keep the device quiet while the owner is asleep. Avoid devfreq
   changes, manual gates, NPU queries and hardware ALC commands.
   For the gallery, use `wm shell help` to list supported operations.
   The bare splitscreen command crashed System UI on this build.

## Supplier checks on the host

See `scratch/ownership/README.md` for the driver name conflict and
the separate UART, TSPP and KGSL checks. Kconfig, compiled objects,
merged trees and supplier callbacks were checked offline. No vendor
probe or battery improvement is established. `scratch/clocks159`
checks awake reference counts. `scratch/acv180` compares Kuu's ACV
calculation against the Microsoft implementation using #180 inputs.

## #181 is ready on the PC only

The isolated SPMI candidate in `scratch/fused181` starts from the
exact #170 control. Run `sha256sum --quiet -c scope.sha256` and
`python3 static-check.py` in that directory. The candidate boot
image is `boot181.img`. The private build tree has been
restored to #170. Do not use its output as the candidate.

With the owner awake and nearby, a temporary boot could check
whether the fused-off debug device binds without a controller
and the AOP clock provider synchronizes. Check Android completion,
both packs, SPI, the two QDSS counts and mailbox errors. Verify
that GCC and the two interconnect providers still have their
ordinary state. Keep the NPU and ALC unchanged. Never flash this
test. No boot or physical power result has been established.

Read the QDSS enable and prepare counts separately from the rate.
On #172, #179 and #180 the two counts fell to zero and the rate
stayed at 1. The driver caches its last enabled level. The mailbox
receipt confirms transport only. The success log was diagnostic
and is absent on #181. See `scratch/qmp-ack`.

The display and Apps controllers use separate voters. On all 40
resumed snapshots in #179 A, #179 B and #180 A, the display RSC,
display processor and rotator had zero requests. The three
critical display branches alone can remain prepared. After the
#159 control, check `scratch/display159/verify.py` against its
awake endpoint, separately from `scratch/clocks159/reference_fit.py`.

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
The narrower SPMI debug probe candidate in `scratch/qdss-fuse`
is a separate option for a later hardware comparison. Keep it out
of the ALC check. Never retry #173 or its combination of changes.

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
