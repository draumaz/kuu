# Power follow-up for Surface Duo 1

Read PROMPT.md and the current HANDOFF.md snapshot. The owner recovered
fastboot after #177. A normal reboot returned to #159, then temporary
#178 started successfully with the Duo open. No further boot while
the owner is away. Verify the current state over USB before acting.
Do not retry #173, #175, #177 or the NPU-tag variant of #172.

## Verified state on December 26

- The December 25 kuu-uffd build (#159) remains installed on slot A.
  Android completed startup and the SPI controller reported ready after
  all three recoveries. At 19:09 the Duo was at 99%, SPI ready and
  zero reset or error counts. Confirm the current state separately.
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
  That request is present during normal Android operation. We have
  not established its origin or effect on idle power. The optional
  DDR table was unavailable while wired. The installed image remains
  #159. No ALC write has been attempted.
- Host replay matched the five measured groups in all 15 samples.
  It predicts five sleep peaks will clear with the NPU tag. Both
  firmware record layouts match. The 5.4 reader preserved counts
  for sub-second synthetic sleeps. Firmware behavior remains unproven.

## Next comparison

1. Keep #178 available as a read-only reference. The one-shot query
   already ran and its helper was removed. See `scratch/alc178/query.txt`
   and `scratch/alc`. The original NPU tag 0 is present on all six
   entries. USB returned in 23 seconds. Both the NPU policy and the
   posture differed from #177. This does not isolate the startup cause.
2. Prepare a separate, guarded temporary comparison of the one stock
   ALC handoff. No writes at boot. Confirm the same active value,
   require an explicit test trigger, and check the reply and readback.
   Use only the Apps controller and the stock release. Keep the NPU
   policy unchanged. Test in comparable folded unplugged windows.
   Maintain an accessible USB recovery path. The PC can lose charge
   under load. Warn the owner well before 30% and do not start a
   temporary boot if either pack is below the 48% test threshold.
3. Independently investigate NPU bandwidth when the last power user
   exits. The vendor setup selects bw_hwmon. With the original zero
   OPP, 4.14 releases bandwidth in host replay. Simply adding that
   entry to Kuu would fail devfreq's minimum check. See
   `scratch/npu-off` for an unbooted alternative with the stock tag.
   Keep it separate from the ALC comparison. Avoid live min_freq writes.

## Subsequent unplugged comparison

The prior #177 boot and launch scripts are on hold. Reuse the analysis
tools with a verified new run directory. Match kernel and expected
tag in a logger for the actual image before arming it.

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

Use the short logger format in `scratch/ddr177/README.md` and run
`python3 phases.py ../votes172 .` after validating the logs. The
stable phases on #172 covered 203, 117 and 834 seconds. Exclude the
two mixed intervals when comparing phases. A healthy positive result
can be checked with an hour-long run after adapting the #177 template.

Run `python3 ddr.py .` after validation. Compare low-power mode
and frequency row deltas separately. An unavailable table gives no
evidence for or against sleep. A changing frequency row only establishes
activity in that part of firmware telemetry. Do not add different
modes together without establishing their meaning.

Run `python3 clients.py .` in `scratch/ddr177`. Inspect the two I2C
runtime states and nonzero sleep-capable clients recorded immediately
after resume, before the gauge reads. Compare with a fresh suspend
snapshot. A gauge read can raise its own GENI request for a fraction
of a second. Keep the PM error, device and step histories separate.
See `scratch/npu-requests` for the vote signatures and why a live
minimum-frequency reset can unexpectedly restore a high peak.

If votes clear but residency stays flat, see the unbooted host probe
in `scratch/rpmh-platform`. It narrows the capture to platform suspend
and records the Apps RSC command cache. The active governor floor issue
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
