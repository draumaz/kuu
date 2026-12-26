# Power follow-up for Surface Duo 1

Read PROMPT.md and the current HANDOFF.md snapshot. The two
latest experimental boots stalled before ADB. A physical restart
may be required. Leave installed #159 running while the owner is away.

## Verified state on December 26

- Installed and running the December 25 kuu-uffd build (#159), slot A.
  Android completed startup and the SPI controller reported ready after
  recovery. Verify uname again before further tests.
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
  93.70% and APSS slept 95.02%. The gauges lost 59 mAh in 1345.25 s
  (157.9 mA). No battery improvement established.
- #173 and the DTB-only NPU variant of #172 stalled before ADB.
  Recovered #159. No pstore evidence. See HISTORY.md for the boot
  comparison, measurements and data locations.
- Host replay matched the five measured groups in all 15 samples.
  It predicts five sleep peaks will clear with the NPU tag. Both
  firmware record layouts match. The 5.4 reader preserved counts
  for sub-second synthetic sleeps. Firmware behavior remains unproven.

## Next controlled comparison

1. Once the owner is available for physical recovery, use the verified
   temporary #175 image in `scratch/npu175`. It preserves the working
   #172 DTB and changes only how the NPU DDR client selects the active
   and wake tag. Check the image checksum and `uname -v`. Check for tag 3
   and peak 8367636 on all six NPU DDR entries. The DT property will
   still be absent in this diagnostic.
2. Confirm GCC synchronized, the initial QDSS reference, the two
   interconnect links and the SPI controller. Record the charge trend.
   PC USB may lose charge under load. Warn the owner well before 30%.
   Do not start another boot at low charge.
3. Compare folded, unplugged, wireless debugging disabled, same Wi-Fi
   state. Check the Hall sensor at both ends. The committed display
   override can remain OPENED when folded after screen-off. The
   framework base state alone is ambiguous. USB removal can
   wake this device. Allow extra time for non-waking waits. No audible
   tests or Clock app. Keep samples from a single boot with USB absent.
4. Compare actual QDSS references, provider sync flags and next-flush
   BCM snapshots through all three stages. Check MC0 and SH0 sleep
   votes alongside firmware counts and durations. If the votes clear,
   establish whether firmware counters advance before or after each
   handoff. Record Android and APSS residency separately. A single
   short gauge interval cannot establish a sustained battery gain.
5. If the firmware counts still stay zero, inspect remaining sleep
   requests and regulator consumers before blaming firmware. Do not
   apply blanket link exemptions or directly gate hardware clocks.
   Avoid packaging diagnostic probes, injected faults or stale output
   from `scratch/unfold165/kernel/out`. The isolated source was restored
   to the #170 candidate after the last build.

Use the short logger in `scratch/npu175/README.md` and run
`python3 phases.py ../votes172 .` after validating the logs. The
stable phases on #172 covered 203, 117 and 834 seconds. Exclude the
two mixed intervals when comparing phases. A healthy positive result
can be checked on the same boot with `scratch/hold175` for an hour.
If votes clear but residency stays flat, see the unbooted host probe
in `scratch/rpmh-platform`. It narrows the capture to platform suspend
and records the Apps RSC command cache. The active governor floor issue
in `scratch/devfreq-floors` is separate from the NPU sleep tag.

After validating the raw files, run these host checks from
`scratch/away159` and review the power event log.

```sh
python3 master-bounds.py ../npu175
python3 gauge-windows.py ../npu175
```

On #172, Android and all five reporting masters had at least 80.6%
overlapping reported sleep after both handoffs. Firmware counts stayed
zero. Sampled discharge rose in the middle of the run. This also happened
on #165 without either handoff. Compare the complete window and the
portion starting at the first sample at least 600 seconds after sample
00 within a stable phase. See HISTORY.md for the assumptions and the
separate, unbooted BCM batching and ACV experiments.

## Separate wired cooling check

#176 contains the touch commit and a candidate fix for a 65-character
regulator consumer name. Use `scratch/regulator176/README.md` when the
owner can assist with a boot failure. Look for a successful probe,
the full sysfs name, an active link and all four low-temperature
MMCX mappings while retaining the 90 existing zones. Never force
cooling states. Do not attribute an idle current change to this fix
without controlled measurements. Neither test image is for flashing.

## Read-only checks

Set `serial` to the wired Duo serial in PROMPT.md. Never read
`/sys/kernel/debug/gpio`. Preserve user data and follow the remote and
fastbootd restrictions. Never flash a test image or the DTBO.

```sh
adb -s "$serial" devices -l
adb -s "$serial" shell 'uname -v; cat /proc/uptime /sys/class/power_supply/battery/{capacity,current_now,status,charge_counter}'
adb -s "$serial" shell 'getprop sys.boot.reason; cat /sys/bus/spi/devices/spi1.0/{ready,*error_count,device_initiated_reset_count}'
adb -s "$serial" shell 'cat /sys/power/soc_sleep/stats /sys/power/suspend_stats/{success,fail}'
adb -s "$serial" shell 'grep npu-npu-ddr-bw /sys/kernel/debug/interconnect/interconnect_summary'
```

On another natural reset, capture RESET_RESP, descriptor, HID and
TOUCH-DAEMON logs before they rotate. Correlate a release message with
actual wake-lock ownership and failed suspends. Capture the full kernel
stack for any recurrence of the memory accounting warning fixed in #159.
