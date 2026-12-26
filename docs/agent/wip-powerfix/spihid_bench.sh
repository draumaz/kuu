#!/bin/bash
# Usage: spihid_bench.sh <mode>   (boots /tmp/boot_test_d<mode>.img and benchmarks)
M=$1
S=900225303067
A="adb -s $S"
F="fastboot -s $S"
log() { echo "[$(date +%T)] $*"; }

log "== mode D$M =="
$A reboot bootloader
for i in $(seq 60); do $F devices 2>/dev/null | grep -q $S && break; sleep 1; done
$F boot /tmp/boot_test_d$M.img || exit 1
$A wait-for-device
for i in $(seq 120); do [ "$($A shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ] && break; sleep 1; done
log "booted: $($A shell 'uname -v; cat /sys/module/spi_hid/parameters/power_sleep_mode' | tr '\r\n' '  ')"
sleep 45
$A shell 'input keyevent KEYCODE_WAKEUP; svc power stayon false; settings put system screen_off_timeout 600000' >/dev/null
$A shell 'dmesg -C' 2>/dev/null; $A shell 'su 0 dmesg -C' 2>/dev/null

sample() {
  $A shell 'for i in $(seq 20); do echo $(cat /sys/class/power_supply/usb/current_now /sys/class/power_supply/usb/voltage_now /sys/class/power_supply/battery/current_now /sys/class/power_supply/battery/voltage_now); sleep 1; done' | tr -d '\r' |
  awk '{ iu=$1/1e6; vu=$2/1e6; ib=$3/1e6; vb=$4/1e6; sys=(iu*vu*0.9 - ib*vb)/vb*1000; s[NR]=sys; t+=sys }
       END { n=asort(s); printf "I_sys est avg=%.0fmA med=%.0fmA p25=%.0fmA min=%.0fmA\n", t/NR, s[int(n/2)+1], s[int(n/4)+1], s[1] }'
}

log "screen ON sample: $(sample)"
$A shell input keyevent KEYCODE_SLEEP
sleep 15
log "spi state off: $($A shell 'cat /sys/bus/spi/devices/spi1.0/power/runtime_status /sys/bus/spi/devices/spi1.0/001C*/power/runtime_status; grep -A0 spi1.0 /sys/kernel/debug/regulator/regulator_summary' | tr '\r\n' '  ')"
log "screen OFF sample: $(sample)"

# 5 normal sleep/wake cycles
for c in 1 2 3 4 5; do
  $A shell input keyevent KEYCODE_WAKEUP; sleep 3
  $A shell input keyevent KEYCODE_SLEEP; sleep 4
done
# 5 rapid OFF -> 300ms -> ON
$A shell input keyevent KEYCODE_WAKEUP; sleep 3
for c in 1 2 3 4 5; do
  $A shell 'input keyevent KEYCODE_SLEEP; sleep 0.3; input keyevent KEYCODE_WAKEUP'; sleep 3
done
sleep 2
log "ready: $($A shell cat /sys/bus/spi/devices/spi1.0/ready | tr -d '\r')"
log "errors: bus=$($A shell cat /sys/bus/spi/devices/spi1.0/bus_error_count | tr -d '\r') logic=$($A shell cat /sys/bus/spi/devices/spi1.0/logic_error_count | tr -d '\r') reg=$($A shell cat /sys/bus/spi/devices/spi1.0/regulator_error_count | tr -d '\r') dir=$($A shell cat /sys/bus/spi/devices/spi1.0/device_initiated_reset_count | tr -d '\r')"
$A shell 'logcat -b kernel -d' | tr -d '\r' > /tmp/bench_d$M.klog
log "transitions:"; grep -E 'spi_hid.*(-> d|ready in|timed out|failed|resetting)' /tmp/bench_d$M.klog | sed 's/.*spi_hid//' | sort | uniq -c | head -20
grep -oE 'd[023] -> d0 ready in [0-9]+ ms' /tmp/bench_d$M.klog | awk '{v=$6; s+=v; n++; if(v>m)m=v} END {if(n) printf "wake latency: n=%d avg=%.1fms max=%dms\n", n, s/n, m}'
log "touch daemon errors: $($A shell 'logcat -d' | grep -ciE 'TOUCH-DAEMON.*(fail|error)')"
log "panic/oops: $(grep -ciE 'oops|BUG:|Unable to handle|watchdog' /tmp/bench_d$M.klog)"
