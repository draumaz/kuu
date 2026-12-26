# Power follow-up for Surface Duo 1

Read PROMPT.md and the current HANDOFF.md snapshot. The December 25 power
image is installed. HISTORY.md records the D0/D2/D3 benchmarks. The old
temporary kernels and benchmark script are unnecessary for this follow-up.

## What remains

1. After waking from sleep, physically tap or swipe on each panel. Check
   again after folding and unfolding. ADB input injection bypasses the
   digitizer.
2. Record battery level, uptime, and sleep counters. Unplug USB, close
   the Duo and leave it idle for at least an hour, ideally overnight.
   Record elapsed time and battery level before reconnecting. Read the
   counters again and compare counts and accumulated seconds for aosd
   and cxsd. USB kept the SoC awake during the bench run.
3. If the device rebooted, a counter comparison across boots is invalid.
   Collect boot reason, crash log and available pstore evidence. A boot
   warning in mem_cgroup_update_lru_size appeared across all test modes.
   No causal link to the reported freezes has been established.

Use these read-only checks before and after the unplugged interval.

```sh
adb -s 900225303067 devices -l
adb -s 900225303067 shell 'uname -v; cat /proc/uptime /sys/class/power_supply/battery/capacity /sys/power/soc_sleep/stats /sys/power/suspend_stats/success'
adb -s 900225303067 shell 'getprop sys.boot.reason; cat /sys/bus/spi/devices/spi1.0/{ready,*error_count,device_initiated_reset_count}'
```

Never read `/sys/kernel/debug/gpio`. Preserve user data and follow the
fastbootd and remote restrictions in PROMPT.md.
