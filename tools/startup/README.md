# Capturing a Duo restart

Run this on the Linux host before a planned restart, with the original
Duo on USB. Keep it running through recovery and stop with Ctrl+C.

```bash
umask 077
python3 tools/startup/observe_boot.py "$SERIAL" > usb-timeline.txt
```

The watcher reads Linux USB attributes every 200 ms. It prints UTC,
elapsed time, port, vendor/product IDs and device number for an exact
serial match. A brief connection or a mode without this serial can be
missed. An absent entry alone cannot identify a kernel hang.

In another terminal, capture shutdown before restarting. Use a wired
ADB serial. ADB disconnect can truncate the end of this log.

```bash
umask 077
adb -s "$SERIAL" logcat -b system -b main -T 1 -v monotonic \
  ShutdownThread:I PowerManagerService:I KuuBoot:I '*:S' > shutdown.txt
```

Start the following capture as soon as the USB transport drops. On the
original Duo the main buffer can evict the early records within three
seconds of ADB reconnecting. Run this separately from the USB watcher.
The loop only reads status and exits after startup or 60 attempts.

```bash
umask 077
for attempt in {1..60}; do
    if timeout 3 adb -s "$SERIAL" shell \
        'cat /proc/uptime
         logcat -b all -d -v monotonic KuuBoot:V "*:S"
         test "$(getprop sys.boot_completed)" = 1' >> checkpoints.txt 2>/dev/null; then
        sleep 1
        adb -s "$SERIAL" shell 'logcat -b all -d -v monotonic KuuBoot:V "*:S"' >> checkpoints.txt
        break
    fi
    sleep 1
done
```

After Android returns, collect the following before any further restart.

```bash
adb -s "$SERIAL" shell 'logcat -b all -d -v monotonic KuuBoot:I "*:S"
getprop ro.boot.bootreason
getprop sys.boot.reason
getprop persist.sys.boot.reason.history
ls -l /sys/fs/pstore'
```

Build 2026122901 adds three checkpoints on the original Duo. Each
contains a short random boot ID, stage and whole seconds of uptime.
The stages correspond to entry into rw-system.sh (post-fs),
phh-on-data.sh (early-boot or framework restart), and phh-on-boot.sh
(sys.boot_completed). A stage message reports execution. A saved
message reports a successful file update. A previous message describes
the last recorded stage of the preceding observed boot.

Only two records are kept in /metadata/kuu_boot_progress. Repeated
callbacks cannot move a saved boot backwards. A failure before post-fs,
unavailable storage, denied access or a hard reset can leave no new
record. Compare boot IDs with the previous successful capture. Never
treat an older complete record as proof that a missing attempt completed.
The boot path does not make recovery or kernel decisions from this file.

Run `python3 -B -m unittest discover -s tools/startup` from the Kuu
checkout with the patched Android tree alongside it in ../aosp.
