# Power follow-up for Surface Duo 1

Read PROMPT.md and the current HANDOFF.md snapshot. The December 25 kuu-uffd
image (#159) is installed. HISTORY.md records the D0/D2/D3 benchmarks. The old
temporary kernels and benchmark script are unnecessary for this follow-up.

## Checkpoint after the Dec 26 temporary boots

The installed boot remains #159. Check uname for the currently running
kernel. #163 and #165 were temporary. See HISTORY.md for both tests.
The device can wake on unplug even when folded. Confirm it is asleep
before measuring. Keep wireless debugging off during idle measurements.
Avoid Clock tests because an existing timer previously woke the screen.

## Touch recovery takes priority

Hold #167. When the owner resumes after wall charging, use the isolated
touch candidate in scratch/unfold165 before any clock experiment. Verify
boot170.img.sha256 there. Temporary boot only. The installed #159 and
the main kernel tree are unchanged. See HISTORY.md for code and evidence.

Check boot, HID child, ready, errors, real swipes on both panels, then
repeat after folded D2 idle of at least 10 minutes. Capture kernel logs
for RESET_RESP, unsolicited device descriptors and HID registration.
Check touchpen reconnects to the new hidraw instance after any reset.
A normal wake without a reset does not test recovery. If necessary use
a separate throwaway instrumented build for a controlled reset. #170 has
no injection hook. A virtual input node alone survived the failure.

PC USB cannot sustain testing. Check charge trends before boots and
warn the owner by 30% or earlier for long runs so they can wall charge.

## What remains

1. The gauge totals match Android. Absolute drain still needs an independent
   meter. Screen-off #165 estimated 167.5 mA over 623 s. No improvement
   was demonstrated. Compare matched conditions in longer runs.
2. #165 completed GCC sync and requested XO off in 130 of 150 RPMh suspend
   flushes. All three firmware counts remained zero. Check QDSS/AOP clock
   handoff and remaining interconnect and regulator consumers before
   blaming firmware counters. No blanket proxies or manual clock gating.
   The early KGSL proxy is experimental. Physical touch verification
   still requires a person.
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
