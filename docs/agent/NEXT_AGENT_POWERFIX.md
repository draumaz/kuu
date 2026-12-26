# Power follow-up for Surface Duo 1

Read PROMPT.md and the current HANDOFF.md snapshot. The December 25 kuu-uffd
image (#159) is installed. HISTORY.md records the D0/D2/D3 benchmarks. The old
temporary kernels and benchmark script are unnecessary for this follow-up.

## Checkpoint after the Dec 25 folded tests

The 91-minute unplugged run is complete. See HISTORY.md for all three
intervals. Installed #159 is working. No overnight run is armed. Wireless
debugging was restored. The Clock app was force-stopped to silence an
expired timer. Leave it closed during quiet work. Tell the owner to check
scheduled alarms when reopening it. Avoid audio, vibration and screen
tests while the owner is asleep.

## What remains

1. A useful next control is matched Wi-Fi on/off intervals with wireless
   debugging disabled throughout. Wait for the owner's next plan. Preserve
   connectivity settings and allow natural wakes. Charge divided by elapsed
   hours measures average current. Use closely timed counter snapshots.
2. APSS hardware sleep is confirmed. Determine whether firmware reports
   whole-chip sleep and whether XO is voted on at suspend. Do not reuse the
   failed #161 diagnostic image. Physical touch verification after folding
   still requires a person tapping both panels when convenient.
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
