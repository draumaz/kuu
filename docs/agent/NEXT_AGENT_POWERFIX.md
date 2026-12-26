# NEXT AGENT — Power / hard-freeze fix (in progress)

_Written 2026-12-25 ~17:46 PST. Read this, then `PROMPT.md` and the `HANDOFF.md` current snapshot._

## User's problem
1. Overnight (~8 h, from 60%) the Duo died **and was cold**: it was not busy, it was leaking power while idle.
2. Sometimes it hard-freezes instead (no touch, no buttons). Only a `VOL_DOWN+POWER` 10 s, then `POWER` 3 s gets it back.

User-approved plan: (a) benchmark spi-hid **D2 vs D3** live and pick the best trade-off, (b) add a ROM-side **Deep-Doze Wi-Fi multicast policy**, (c) build, flash, verify, write the docs, commit and push.

## Root causes found
- **Hard freeze:** `msm_atomic.c` (commit `4dc4c52fb`) calls `kthread_stop()` on a thread that exits by itself, which is a use-after-free on dual-display wake. `dsi_panel.c` deferred panel-off was never flushed in suspend. On top of that, `download_mode=1`, `panic_on_oops=1` and `panic=-1` turn every oops into Qualcomm DLOAD/ramdump mode: black screen, dead buttons, and a ~300 mA burn until the battery hits 0%.
- **Idle drain (~200 mA):** spi-hid never sleeps (no runtime PM). Permanent multicast locks (adb-wifi, KDE Connect) turn off the `qcacld` multicast filter, which causes ~50k wakeups a day. `hvdcp` and `thermal-engine` run twice each (`CHG_PLCY_MAIN_WL` ~318k events in 12 h). A SIM-less modem keeps searching for a network.

## Work done, **all UNCOMMITTED** in working trees
Backup copies of every diff are in `kuu/docs/agent/wip-powerfix/` (`kernel_sm8150_54.diff`, `packages_modules_Wifi.diff`, `device_phh_treble.diff`). Apply them with `git apply` if a working tree ever gets lost.

Kernel `kernel_sm8150_54/` (base `0367b111e`, branch `duo-5.4`):
1. `techpack/display/msm/msm_atomic.c`: kthread replaced with a `work_struct` on `system_unbound_wq` plus `flush_work()`. Booted, and survived 5× rapid OFF→ON. ✅
2. `dsi_panel.c`, `dsi_display.{c,h}`, `sde/sde_kms.c`: `pm_wakeup_event` added for the deferred off, and `dsi_display_flush_deferred_off()` is called from `sde_kms_pm_suspend()`. ✅
3. `drivers/power/reset/msm-poweroff.c`: `download_mode=0` by default, and `qcom_scm_disable_sdi()` is called when it is off. Verified live. ✅
4. `arch/arm64/configs/vendor/surfaceduo.config`: `CONFIG_PANIC_TIMEOUT=5`. Verified live. ✅
5. `drivers/irqchip/irq-gic-v3.c`: restored `log_irq_wakeup_reason(irq)`. ✅
6. `drivers/hid/spi-hid/spi-hid-core.{c,h}`: parses power capabilities (firmware reports `NO_RESP`, 2 ms delay). Adds the `power_sleep_mode` module param (`0`=D0 IRQ mask, `2`=D2 SET_POWER sleep, `3`=D3 power-down), `spi_hid_enter_sleep()` / `spi_hid_exit_sleep()`, and a `dev_pm_domain` on `hid->dev`.
   - **Key finding:** `vendor.surface.touchpen` toggles only `.../spi1.0/001C:045E:0C01.000X/power/control` (the hid child), never `spi1.0/power/control`.
   - **Last edit (built OK as `#156`, NOT yet validated):** the child runtime suspend/resume callbacks now call `spi_hid_enter_sleep()` / `spi_hid_exit_sleep()` directly. `ll_raw_request` / `ll_output_report` now use `pm_runtime_get_sync(&hid->dev)` / `put_sync`. `spi_hid_resume()` skips the wake if the hid child is runtime-suspended.
   - Watch for: a deadlock if the D3 resume `ready_wait` path re-enters runtime PM on `hid->dev`. Also check that touch still works on both panels after a wake.

ROM:
- `aosp/packages/modules/Wifi/service/java/com/android/server/wifi/WifiMulticastLockManager.java`: an `ACTION_DEVICE_IDLE_MODE_CHANGED` receiver forces multicast filtering on while the device is in deep Doze. Not compiled yet. **Stage ONLY this file.** `tests/` shows as deleted on purpose, so never `git add -A`.
- `aosp/device/phh/treble/vndk.rc`: on `sys.boot_completed=1 && ro.hardware=surfaceduo`, it runs `stop hvdcp` and `stop vendor.thermal-engine` (removes the duplicate daemons). Stage only `vndk.rc`.

## Where we stopped
- The benchmark script (`wip-powerfix/spihid_bench.sh <mode>`) was running mode **3** (D3) with test kernel `#156` via `fastboot boot`. Results go to `/tmp/bench_d3.txt` and `/tmp/bench_d3.klog`, which may be lost. Re-run it if needed.
- Test images: `/tmp/boot_test_d{0,2,3}.img`. These are a fastboot-boot-only repack of `out/arch/arm64/boot/Image` with the ramdisk/dtb from `/tmp/bt3`. Rebuild them from `kernel_backups/boot_54_live_android.img` via `unpack_bootimg.py --format mkbootimg` if `/tmp` was wiped. They add `spi_hid.power_sleep_mode=N` to the cmdline.
- The flashed `boot_a` / `system` on the device are still the previous release (`kuu-spihid`, `#151`). A reboot returns the device to them.

## Remaining steps
1. Run `spihid_bench.sh 3`, then `2`, then `0` (needs `BypassSandbox` for adb/fastboot). For each mode compare: I_sys estimate with the screen off, the `spi1.0` line in the regulator summary, wake latency (`dN -> d0 ready in X ms`), errors and readiness after 5 normal + 5 rapid cycles, and touch on both panels (tap test by hand).
   - The I_sys number is only an estimate while USB is connected. Ask the user for an unplugged test if it is unclear.
2. Set the default `power_sleep_mode` to the winner (prefer D2 if D3's wake latency is above ~100 ms or causes any errors). Rebuild `Image` + `dtbs` + `wlan.ko` and check `wlan.ko` vermagic. Repack `kernel_backups/boot_54_live_android.img` (no `power_sleep_mode` on the cmdline), copy it to `kuu/prebuilts/boot/5.4/boot.img`, and keep the old image as `.pre_powerfix.img`. Copy `wlan.ko` to the vendor prebuilts.
3. Build `systemimage` in Docker (recipe in `HANDOFF.md` §1). Output goes to `kuu/builds/aosp-arm64-ab-gapps-17.0-<date>-kuu-powerfix.img`.
4. Flash via **fastbootd only** (`adb reboot fastboot`, then flash `system`). `rw-system.sh` auto-installs `boot_a`. Never flash `dtbo`, never `-w`, never flash `boot_a` from the bootloader.
5. Verify:
   - `download_mode=0` and `/proc/sys/kernel/panic=5`.
   - Only one `hvdcp_opti` and one `thermal-engine` running.
   - `dumpsys deviceidle force-idle` → `dumpsys wifi` shows `mIsDeviceIdle true`, then `unforce` restores it.
   - 15× rapid OFF→ON, all `spi1.0` counters at 0, touch works on both panels.
6. Commit the kernel (`duo duo-5.4`), Wifi and treble. Export patches to `kuu/patches/duo/platform_packages_modules_Wifi/0001-*.patch` and `kuu/patches/duo/device_phh_treble/0045-*.patch`. Update `HANDOFF.md` (new snapshot) and `HISTORY.md`. Delete `docs/agent/wip-powerfix/`. Push `kuu` to `origin dev-17`.
7. Ask the user to run an overnight or unplugged sleep test and to check `/sys/power/soc_sleep/stats` (aosd/cxsd counts should grow).

## Rules
- Pass `-s 900225303067` to every adb/fastboot command.
- Never read `/sys/kernel/debug/gpio`.
- Never push to `upstream`.
- Don't leave the device sitting on the boot logo for long (burn-in).

## D3 benchmark result (kernel #156, finished 17:48)
- Screen ON I_sys est ~610 mA med; **screen OFF ~148 mA med** (USB-attached estimate). spi1.0 + hid child both `suspended`.
- 22 sleep/wake cycles, all `d3 -> d0 ready in 124–128 ms`; final `ready=ready`.
- **BUT** `bus_error_count=3 (-22)`, `device_initiated_reset_count=3` ("failed to validate header: -22", likely garbage frames during D3 power-up), 21 TOUCH-DAEMON error lines, and grep matched 9 "oops|BUG|watchdog" lines in `/tmp/bench_d3.klog` (unverified — could be benign `watchdog` strings; CHECK before trusting D3).
- ~125 ms wake latency is above the 100 ms threshold → D2 is the likely winner unless D2 errors too. Run modes 2 and 0 next.
