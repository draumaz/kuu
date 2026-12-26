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

## Touch recovery checkpoint

Touch-only #170 is the last temporary boot. Verify uname before tests.
The main kernel tree and installed #159 remain unchanged. Candidate
source diff and boot checksum are in scratch/unfold165. The isolated
worktree source matches candidate.patch. Its out directory last built
#171 with fault injection. Never package that output for normal use.
Use the verified #170 image or rebuild from the clean candidate source.

Controlled reset, dropped reply recovery and subsequent physical input
passed on #171. See HISTORY.md. The original reset trigger remains open.
On a natural recurrence capture RESET_RESP, descriptor, HID registration
and TOUCH-DAEMON logs immediately before reboot. Avoid mixing #167
clock changes into validation of the touch fix.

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
