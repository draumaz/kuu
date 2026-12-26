# Power follow-up for Surface Duo 1

Read PROMPT.md and the current HANDOFF.md snapshot. The December 25 kuu-uffd
image (#159) is installed. HISTORY.md records the D0/D2/D3 benchmarks. The old
temporary kernels and benchmark script are unnecessary for this follow-up.

## Checkpoint after the Dec 26 overnight test

Installed #159 is working. Wi-Fi and wireless debugging are restored.
Both recorders finished and temporary device files were removed. See
HISTORY.md for the measurements. Avoid Clock tests. A prior timer woke
the screen for ten minutes while folded, affecting the first two samples.

## What remains

1. All four paired #159 readings matched the two gauges. Absolute drain
   remains unverified without an independent meter. See HISTORY.md for
   the 10-minute sample, child IRQs and two clock traces. Keep USB and
   wireless debugging disconnected during idle measurements.
2. Test the SM8150 GCC handoff hypothesis. The temporary #163 experiment
   and patch are local only. A wired fastboot connection is required.
   Observe the three GCC links, clk_summary, firmware offset, cached XO
   votes and SoC counters. Allow 180 s of awake time before expecting
   the diagnostic proxy devices. Verify GPU, touch, USB and WLAN after
   handoff. No manual clock gating. Do not reuse the failed #161 image.
   Physical touch verification after folding still requires a person.
3. If the device rebooted, a counter comparison across boots is invalid.
   Collect boot reason, crash log and available pstore evidence. The #157 memory
   warning was addressed in #159. Report any recurrence with the full
   kernel stack. The vendor touch release message alone does not establish
   a leak. Check for an active touchd_wakelock and correlate with suspend
   failures before attributing drain to it.

Use these read-only checks before and after the unplugged interval.

```sh
adb -s 900225303067 devices -l
adb -s 900225303067 shell 'uname -v; cat /proc/uptime /sys/class/power_supply/battery/capacity /sys/power/soc_sleep/stats /sys/power/suspend_stats/success'
adb -s 900225303067 shell 'getprop sys.boot.reason; cat /sys/bus/spi/devices/spi1.0/{ready,*error_count,device_initiated_reset_count}'
```

Never read `/sys/kernel/debug/gpio`. Preserve user data and follow the
fastbootd and remote restrictions in PROMPT.md.
