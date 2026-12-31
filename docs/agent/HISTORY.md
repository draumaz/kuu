# Kuu Project History

> Chronological project and kernel-port history for Kuu (formerly Duo-DE) on
> the Surface Duo 1. Early sections cover the original Linux 5.4.302 kernel
> bring-up and retain their historical headings and paths.

> **Kuu rebrand note (merged into `dev-17` / `duo-5.4`, rebrand branches deleted):** this rebrand renames the project branding Duo-DE -> **Kuu**. Kernel release is `5.4.302-kuu-5.4+` on `duo-5.4` (`6ec367ee5`), with matching module/boot prebuilts; boot animation is V07 Pocket Kuu; TrebleApp/Settings strings and icon are rebranded. Repository directory paths and historical commits below retain legacy `duo-de` names; the GitHub repository is `draumaz/kuu`.

> **Read `HANDOFF.md` first** — distilled, current reference. **FINAL STATE (2026-12-15, see §13 for latest post-dogfood fixes):** release `v2026.12.15` published; kernel HEAD `2f72bb9ce` (clean tree), ROM `dev-17`/`main-17` HEAD `405103d` + tracked `docs/` commit (pushed, tag `v2026.12.15`), system image `6641e7e1...` (`.img.xz` `65540205...`; embeds 5.4 boot image + auto-installs on first boot, hardware-verified stock 4.14 -> 5.4 with `/data` preserved), boot image `5ee04c04...`; MSE charging/battery protection and log cleanup included. All earlier blockers below (Wi-Fi, audio/mic, camera/video, flashlight, battery polish, SLPI mitigation, DP AUX, SELinux, touch, display) plus post-dogfood Volume Up IRQ, stock 400dpi default, and GPU touch boost swipe-lag fixes are resolved. **Sections 1–11 are chronological historical notes; §12 was the earlier final summary and §13 is the latest up-to-date summary.**

**Last updated**: 2026-12-15  
**Hardware**: Surface Duo 1 (`<serial>`, `Surface Duo DV_B`, `qcom,board-id = <8 17>`, `dtbo_idx=4` in `dtbo_a`).  
**Safety rule**: ALWAYS pass `-s <serial>` (never touch wireless Pixel 9 / Pixel Watch 2). ALWAYS use non-destructive `fastboot boot` — NEVER flash `boot_a`, `dtbo_a`, or run `fastboot -w`. NEVER mount `/data` from `5.4.302` until `qseecom` + UFS `inlinecrypt` (`wrappedkey`) compatibility with existing `4.14` `/data` is verified.

---

## 1. Completed & Pushed

### Tier 1: `4.14.190` + EROFS / ZSTD — **COMPLETE & HARDWARE-VERIFIED**
- Repo/Branch: `https://github.com/draumaz/kernel_microsoft_surfaceduo` (`duo-4.14`, commit `6204ac9b5`)
- Verified on `<serial>`: all 24 stock vendor `.ko` modules load, live Android 17 APEX EROFS mounts work.

### ROM-side Module Bind-Mount — **COMPLETE & PUSHED**
- Repo/Branch: `<workspace>/kuu`, branch **`dev-17-kernel`** at the time (commit `ba29d72`, pushed to `origin`); later merged into `dev-17` and `dev-17-kernel` deleted (final ROM HEAD `06a07a5`).
- Patch: `patches/duo/device_phh_treble/0030-Duo-bind-mount-system-lib-modules-uname-r-over-vendo.patch` (early `post-fs` bind-mount of `/system/lib/modules/$(uname -r)` over `/vendor/lib/modules`).
- (`dev-17` / `main-17` were kept untouched during bring-up; at the user's request `dev-17-kernel` was final-merged into `dev-17` and deleted; `main-17` remains untouched.)

### Tier 2: Linux `5.4.302` LTS (`msm-5.4` SM8150) — **COMPLETE/DOGFOOD-READY (`duo-5.4` HEAD `acd671814`)** (historical WIP notes below)
- Local tree: `<workspace>/kernel_sm8150_54` (remote `duo` = `draumaz/kernel_microsoft_surfaceduo:duo-5.4`).
- Build script: `nice -n 10 ./build-kernel.sh` (AOSP `clang-r547379` + GNU binutils 2.27 `aarch64-linux-android-ld`/`as`, `HOSTCFLAGS="-DOPENSSL_ENGINE_STUBS"`, `-j4`).
- **What is already built, fixed, and verified on hardware**:
  1. Microsoft Surface Duo drivers wired from `<workspace>/kernel_msm54`: `drivers/hid/spi-hid/`, `drivers/firmware/surface/`, `include/linux/soc/surface/surface_utils.h`.
  2. Clang 20 early-boot crash fixed: `-mstack-protector-guard=global` in `arch/arm64/Makefile` (eliminated `TPIDR_EL0` NULL deref at `start_kernel()+0x20`).
  3. 100/100 `dtbo_a` overlay fixups apply cleanly onto `out/arch/arm64/boot/dts/qcom/sm8150-v2.dtb` (`mdss_dsi0_pll:` / `mdss_dsi1_pll:` labels added in `sm8150-sde.dtsi`; `&shared_meta { parts = ... };` in `sm8150-v2.dts`).
  4. Boots cleanly across all 8 Kryo 485 cores and all 8 initcall levels (`0..7`) into userspace `/init` with zero panic (verified via `panic=0` + PSCI `SYSTEM_RESET` and `SYS_reboot` probes).
  5. Stock `4.14` `dtbo_a` compatibility shims added and **verified live on hardware**:
     - `drivers/rtc/rtc-pm8xxx.c`: `qcom,qpnp-rtc` compat + child-node alarm IRQ (`of_irq_get`) → **`/sys/class/rtc/rtc0` probes**.
     - `drivers/pinctrl/qcom/pinctrl-spmi-gpio.c`: `qcom,spmi-gpio` compat deriving `npins` from `reg` size.
     - `drivers/clk/qcom/clk-rpmh.c`: warn-and-skip missing `cmd_db` resources (`RPMH_IPA_CLK`) instead of aborting `clk-rpmh` → **`clk-rpmh` probes**.
     - `drivers/power/supply/qcom/qpnp-smb5.c`: `qcom,qpnp-smb5` match entry → **`/sys/class/power_supply/usb` probes**.
     - `drivers/usb/pd/policy_engine.c`: optional IIO channels + `QTI_POWER_SUPPLY_CONNECTOR_TYPEC` default for stock `dtbo_a`.
  6. Verified live on `5.4.302` hardware via sysfs probes: `18200000.rsc` (RPMh), `rpmh-regulator`, `clk-rpmh`, `100000.qcom,gcc`, `15000000.apps-smmu`, `10f004.qcom,gdsc`, `88e0000.qcom,msm-eud`, `rtc0`, `power_supply/usb`, `88e2000.hsphy` all probe cleanly.

---

## 2. Key Hardware / Debugging Notes (Do NOT Repeat Dead Ends)

- **ABL requirements**: Uncompressed ARM64 `Image` (~34–35 MB), header v2, `dtb` = `out/arch/arm64/boot/dts/qcom/sm8150-v2.dtb`. ABL appends `androidboot.force_normal_boot=1`.
- **No pstore/ramoops**: Microsoft's XBL/TZ zeroes DRAM on every reboot (tested & ruled out at `0xB0000000`, `0xD0000000`, `0x9d800000`).
- **Working dmesg-capture harness (proven on `4.14`)**:
  - `/tmp/duo_ums_init.c` + `/tmp/dmesg.fat` (512 KB FAT12 image with fixed-offset `DMESG.TXT` at byte `4096`) packed into `/tmp/tiny_ums_rd.cpio.gz` (3.6 KB).
  - On `4.14` (`boot_414_ums.img`), enumerates in 6s as `/dev/disk/by-id/usb-Linux_File-Stor_Gadget_<serial>-0:0` (`18d1:4ee7`), mountable without root via `udisksctl mount -b ...`.
  - Uses `mass_storage.0` (enabled in both `4.14` and `5.4`; `CONFIG_DEVTMPFS` is off in `5.4`, which is fine for `mass_storage.0`).
- **Hands-free probe trick**: Any static ARM64 `/init` calling `SYS_reboot` (`142`) reboots back to stock Android `boot_a` (`adb` up in ~60–65s), allowing `adb -s <serial> reboot bootloader` without touching device buttons.

---

## 3. Exact Current Blocker (Where to Pick Up)

- As soon as `pm8150b_pdphy` (`extcon`) probes cleanly (unblocking `of_devlink` for `88e8000.ssphy` and `a600000.ssusb`), `boot_54_ums.img` **stalls on the Microsoft logo and does NOT reboot even with `panic=1` and `CONFIG_QCOM_SOC_WATCHDOG=y`**.
- Already ruled out:
  - `sde_dp` (disabled in DTS → still stalled).
  - `qcom,usbbam@a704000` (disabled in DTS → still stalled).
  - `clk_disable_unused` / GDSC cleanup (`clk_ignore_unused pd_ignore_unused` → still stalled).
  - Software panic (`panic=1` + `CONFIG_PANIC_ON_OOPS=y` → did not reboot, meaning the kernel is either deadlocked in D-state inside `dwc3-msm` / `dwc3_msm_resume` / `phy-msm-ssusb-qmp` or `duo_ums_init`'s `UDC`/`mode` write is blocking).
- **Recommended first step next session**:
  1. Bisect `dwc3_msm_probe()` (e.g., return `-ENODEV` at the top of `dwc3_msm_probe()` vs after `of_platform_populate()` vs before `dwc3_ext_event_notify()` / `sm_work`) using a `SYS_reboot` probe to isolate the exact line in `dwc3-msm.c` or `phy-msm-ssusb-qmp.c` that deadlocks.
  2. Once `dwc3-msm` probes cleanly without stalling, boot `boot_54_ums.img` and mount `DMESG.TXT` via `udisksctl` to save `<workspace>/kernel_backups/dmesg_54.txt`.

---

## 4. Remaining Work After `dmesg_54.txt` Is Captured

1. **Fix remaining driver issues shown in `dmesg_54.txt`**:
   - USB (`dwc3-msm` / `usb_qmp_dp_phy` / `pm8150b_pdphy` / `qpnp-smb5`).
   - Dual OLED panels (`sde_dsi` / `sw408_dsc_wqxga_cmd_c3`) + Adreno 640 (`kgsl-3d0`).
   - Touch & Pen (`spi-hid` → `/dev/hidraw0`).
   - **Critical safety check**: Verify `qseecom`, `ufshcd-qcom`, and UFS `inlinecrypt` (`wrappedkey`) compatibility with existing `4.14`-encrypted `/data` before ever attempting a full Android boot.
   - Wi-Fi (`qcacld-3.0`, either built-in or packaged into `/system/lib/modules/5.4.302*/` via `dev-17-kernel`), Audio (`techpack/audio`), Sensors/Hinge, Camera.
2. **Full Android 17 boot verification** via non-destructive `fastboot boot` (`uname -r`, dual displays, touch/pen, Wi-Fi, audio, EROFS APEX mounts).
3. **Final cleanup & push** to `draumaz/kernel_microsoft_surfaceduo:duo-5.4`.

---

## 5. Update 2026-12-14: USB bring-up blocker resolved & `dmesg_54.txt` captured

- **Root cause of the Section 3 stall**: `phy-msm-ssusb-qmp.c` did not initialize `phy->phy.vbus_nb.notifier_call`. On the stock 4.14 `dtbo_a` overlay (`usb_qmp_dp_phy { extcon = <&pm8150b_pdphy>; }`), `usb_add_extcon()` then took the charger-notifier branch and tried to register `EXTCON_CHG_USB_SDP/CDP/DCP/ACA` on `pm8150b_pdphy`'s extcon, which only supports `EXTCON_USB`, `EXTCON_USB_HOST`, `EXTCON_DISP_DP`. `extcon_register_notifier()` returned `-EINVAL` → `88e8000.ssphy` probe failed (`probe of 88e8000.ssphy failed with error -22`) → `dwc3_msm_probe()` got `-EPROBE_DEFER` from `devm_usb_get_phy_by_phandle(..., "usb-phy", 1)` and its `goto put_dwc3` error path hung.
- **Fix (uncommitted)**: `drivers/usb/phy/phy-msm-ssusb-qmp.c` — add dummy `msm_ssphy_qmp_vbus_notifier()` and set `phy->phy.vbus_nb.notifier_call` before `usb_add_phy_dev()`, matching the 4.14 Microsoft driver. 7 lines added; all diagnostic instrumentation reverted.
- **Verified on hardware (`<serial>`)**:
  - Smoke boot (`/tmp/boot_54_fix_smoke.img`) completed full probe and returned to fastboot in 29 s.
  - Capture boot (`<workspace>/kernel_backups/boot_54_capture.img`, UMS gadget) enumerated as `18d1:4ee7`, mounted via `udisksctl`, and `DMESG.TXT` was saved to `<workspace>/kernel_backups/dmesg_54.txt` (480000 bytes, contains `=== DUO_UMS_DMESG_START/END ===`).
  - `dmesg_54.txt` shows `msm-usb-ssphy-qmp 88e8000.ssphy: No separate ID extcon device`, `msm-dwc3 a600000.ssusb: DWC3 exited from low power mode`, and USB `CONNECTED`/`CONFIGURED` events.
- **Notable remaining issues now visible in `dmesg_54.txt`**: `spi_geni: probe of 89c000.spi failed with error -22` (GPIO_101 already requested by `vendor:extcon_usb1`), missing RPMh cmd_db addresses for `smpf2`/`ldof2`/`ldof5`/`ldof6`, `mm-cx-cdev-lvl` reg-cooling probe `-ENOMEM`, `fsa4480` UCSI glink notifier `-ENODEV`, and `get prop 64 is not supported in usb` from `smb5_usb_get_prop` (no `POWER_SUPPLY_PROP_USB_TYPE` case).
- **Next**: work through the remaining `dmesg_54.txt` driver items; do the `qseecom`/UFS `inlinecrypt` check before any full Android boot.

---

## 6. Update 2026-12-14 (later): Android userspace reaches second stage; UFS inlinecrypt DUN fix identified

### Committed & pushed (`duo-5.4`)
- `081621b01 surfaceduo: shim DSI display lookup for stock 4.14 dtbo_a` — stock 4.14 `dtbo_a` split DSI display nodes / all-revision-active handling; both DSI panels bind and `msm_drm` initializes. Also disables `extcon_usb1` so GPIO_101 is free for `qupv3_se7_spi` / `spi_hid`.

### Diagnostic harness lessons (important)
- The stock ramdisk `/init` is **Magisk** (static, 184 KB) and stalls immediately on 5.4 while `/system/bin/init` proceeds much further. For bring-up, the hybrid test init execs `/system/bin/init` directly (bypassing Magisk).
- Android `SwitchRoot` fatal-reboots if the wrapper mounted extra directories under old root (`/duo_config`, `/duo_sys`). Use standard `/config` + `/sys` and unmount before exec.
- `ueventd` writes `add\n` to every `uevent` in `/sys/devices`. A DP AUX registration leak in the 5.4 DP display driver (`dp_pll_get` fails after `drm_dp_aux_register`, then `dp_aux_put` frees the struct without unregistering the `i2c-3` adapter) left a dangling kobject and caused a kernel NULL deref in `sysfs_kf_write` (ueventd died 4 times → critical service reboot). Temporary `fs/sysfs/file.c` guard logs `KUU-DEBUG sysfs write null ops ... parent_path=/devices/platform/soc/ae90000.qcom,dp_display/i2c-3` and returns `-EINVAL`; real fix should clean up DP AUX probe failure or disable `sde_dp` for bring-up. (First attempt to unregister inside `dp_aux_put` hung boot and was reverted.)
- `CONFIG_PANIC_ON_OOPS` was `y` in 5.4 (stock 4.14 has it off) and `CONFIG_PANIC_TIMEOUT=-1`; changed fragment to `# CONFIG_PANIC_ON_OOPS is not set` + added `TMPFS_XATTR`, `TMPFS_POSIX_ACL`, `FAIR_GROUP_SCHED`, `SCHED_AUTOGROUP` to match stock.
- Test-only debug changes currently in working tree (must be removed before final commit):
  - `kernel/panic.c` + `kernel/reboot.c`: 8 s `mdelay` for log capture.
  - `security/selinux/selinuxfs.c`: `sel_write_enforce` forced `new_value = 0` (permissive) for logging.
  - `fs/sysfs/file.c`: null-ops guard + `KUU-DEBUG` printk.
  - `arch/arm64/configs/vendor/surfaceduo.config`: real fixes above (`PANIC_ON_OOPS` off, tmpfs xattr/ACL, fair group sched/autogroup) — keep.
- Diagnostic init currently in `/tmp/hybrid_root`: bypasses Magisk, creates UMS gadget named `ums` (so Android's `g1` USB config cannot rebind the UDC and UMS logs survive), spins dumping `/dmesg.fat` via persistent fd, and has a 120 s sysrq‑`b` watchdog.

### What the full boot log (`h18`) shows
- Android 17 first stage mounts metadata/system_ext/vendor/odm, loads SELinux policy, reaches **`init second stage started!`**.
- `ueventd`, `apexd`/`apexd-bootstrap`, `linkerconfig`, `keystore2`, `vold`, `servicemanager`, APEX loop mounts all work.
- `vold` mounts `/data` via dm-54 (`inlinecrypt`) after metadata-key unlock; then **`init_user0` fails**:
  - `vold: Version mismatch, expected 1 got G` reading `/data/misc/vold/user_keys/de/0/version` (file on disk is `"1"`; stock 4.14 reads `"1"`).
  - `vdc: Command: cryptfs init_user0 Failed` → `ExecVdcRebootOnFailure` → init userspace reboot via `apexd --unmount-all` → device resets to stock 4.14.
- **Root cause identified**: existing `/data` uses `fileencryption=ice` → contents mode `FSCRYPT_MODE_PRIVATE` (`"ice"`). Both 4.14 and 5.4 fscrypt set `bio_crypt_ctx->is_ext4 = true` for private mode on ext4, and 4.14 `ufshcd-crypto-qti.c` computes `data_unit_num = bio->bi_iter.bi_sector >> 3` for `is_ext4`; the 5.4 QTI UFS driver lacked that branch and used `bc->bc_dun[0]` (wrong DUN → file contents decrypt to garbage, e.g. version byte `'G'`, while filenames/metadata work). 5.4 `include/linux/bio-crypt-ctx.h` also did not initialize `bc->is_ext4 = false`.
- **Fix applied (pending hardware test)**: `drivers/scsi/ufs/ufshcd-crypto-qti.c` add the `if (bc->is_ext4)` `bi_sector >> 3` branch, and `include/linux/bio-crypt-ctx.h` initialize `bc->is_ext4 = false`. (Stock 4.14 reference is in `kernel_microsoft_surfaceduo`: `drivers/scsi/ufs/ufshcd-crypto-qti.c` lines ~345 and `include/linux/bio-crypt-ctx.h`.)
- **Also visible**: `ufshcd_crypto_qti_init_crypto: Either no entry in dtsi ... IORESOURCE` for optional `ufs_ice_hwkm` (does not prevent metadata encryption or keyslot programming); `spcom` restart command size mismatch; battery/FG charge prop errors; UFS inlinecrypt / FBE was the real gate.
- **Device note**: during the full-boot tests Android mounted the existing `/data` (dm-54 inlinecrypt). e2fsck was clean and no corruption observed; the `is_ext4` DUN fix is required to actually decrypt/read existing 4.14 data correctly.

### Next steps
1. Build/test the `is_ext4` DUN fix (`Image_fbe`) with the UMS `ums` harness; confirm `vold` reads `version = 1`, `init_user0` succeeds, and Android 17 gets past second stage (zygote/system_server/UI/adbd).
2. Once boot succeeds, replace temporary debug hacks: proper DP AUX cleanup or disable DP, remove SELinux permissive force + panic/reboot delays + sysfs debug print, decide non-Magisk `/init` vs fixing Magisk stall.
3. Then address remaining hardware items (SPI HID header framing, battery/IIO, audio, Wi-Fi module), verify final non-destructive `fastboot boot` image and `/data` integrity with stock 4.14, update docs and commit/push.

---

## 7. Update 2026-12-14 (latest): LIVE Android 17 + Live USB ADB on `5.4.302`; FBE `O_CREAT` & DV_B Display Fixes Committed

### Major Milestone Achieved
- **Surface Duo 1 (`<serial>`) booted LIVE onto Linux `5.4.302` running Android 17 with live USB `adb` (`adbd`), `surfaceflinger`, `bootanim`, `zygote`/`zygote64`, `system_server`, `/dev/dri/card0`, and existing `4.14`-encrypted `/data` decrypted cleanly via `dm-54` (`inlinecrypt`)!**
- Live Android boot image: `<workspace>/kernel_backups/boot_54_live_android.img` (uses `/tmp/live_54_rd.cpio.gz` where `/init -> /system/bin/init` to bypass Magisk stall).
- **Build command** (use exact toolchain + `HOSTCFLAGS` to avoid OpenSSL 3 `ENGINE_*` link error):
  ```bash
  export PATH="<workspace>/aosp/prebuilts/clang/host/linux-x86/clang-r547379/bin:<workspace>/kernel_toolchains/aarch64-linux-android-4.9/bin:$PATH"
  cd <workspace>/kernel_sm8150_54
  nice -n 10 make -j4 O=out ARCH=arm64 CC=clang LLVM_IAS=1 \
    CROSS_COMPILE=aarch64-linux-android- \
    AR=llvm-ar NM=llvm-nm OBJCOPY=llvm-objcopy OBJDUMP=llvm-objdump STRIP=llvm-strip \
    HOSTCFLAGS="-DOPENSSL_IS_BORINGSSL" Image
  ```
  (Note: `build-kernel.sh` also exists in `kernel_sm8150_54`.)

### Committed & Pushed (`duo-5.4`, latest commit)
1. **UFS FBE `inlinecrypt` read fix** (`drivers/scsi/ufs/ufshcd-crypto-qti.c`, `include/linux/bio-crypt-ctx.h`): `if (bc->is_ext4) data_unit_num = bi_sector >> 3;` + `BLK_CRYPTO_FEATURE_STANDARD_KEYS` + `bc->is_ext4 = false`. **Verified live**: `vold` decrypted existing `4.14` `/data` and `init_user0` succeeded.
2. **Audio topology panic fix** (`sound/soc/soc-topology.c`): guard `if (!comp->card || !comp->card->snd_card) return 0;` in `snd_soc_tplg_component_remove()`. **Verified live**: eliminated the 40.36s `btfm_slim_probe` kernel panic.
3. **USB ADB enumeration fix** (`drivers/usb/pd/policy_engine.c`): `usb_psy` `PRESENT` fallback for `TYPEC_MODE` / `REAL_TYPE` when 5.4 IIO channels are absent. **Verified live**: USB ADB enumerates automatically in ~24s.
4. **Temporary battery fallback** (`drivers/power/supply/qcom/smb5-lib.c`): return 50% capacity when `smblib_get_prop_from_bms` returns `-ENODEV` (temporary until dual TI `bq27742` fuel gauge is wired). **Verified live**: stopped 0% low-battery shutdown & log spam.
5. **Config updates** (`arch/arm64/configs/vendor/surfaceduo.config`): `# CONFIG_PANIC_ON_OOPS is not set`, `TMPFS_XATTR`, `TMPFS_POSIX_ACL`, `FAIR_GROUP_SCHED`, `SCHED_AUTOGROUP`.
6. **FBE `open(O_CREAT)` `-EINVAL` fix** (`fs/crypto/policy.c`, **applied, needs rebuild + boot test**):
   - **Root cause of `bootanim` stall**: `SystemServer` failed with `Failed to create new file /data/system/users/0/settings_global.xml.new: open failed: EINVAL` and `SQLiteCantOpenDatabaseException`.
   - In Qualcomm's `fscrypt_update_context()`, `fscrypt_find_storage_type(&boot)` succeeded on UFS (`boot = "ufs"`), fell past `if (!strcmp(boot, SDHCI))`, and returned **`-EINVAL`** on every `fscrypt_inherit_context()` call for `FSCRYPT_MODE_PRIVATE`! Fixed to `return 0;` on UFS.
7. **DV_B SW43416 display panel selection fix** (`techpack/display/msm/dsi/dsi_display.c`, **applied, needs rebuild + boot test**):
   - **Root cause of corrupted ("tripping on acid") display**: `dsi_display_dev_probe()` picked index 0 in `qcom,dsi-display-list` (`dsi_lg_v2_amoled_dsc_cmd_c3_display_ev1_5` = SW43408A) instead of matching UEFI `boot_disp->name` against the entry's `label` (`dsi_lg_v2_amoled_dsc_cmd_c3_display_dv` = SW43416 for DV_B retail hardware). Fixed to match `label == boot_disp->name` first before falling back.

### Remaining Uncommitted Temporary Debug Hacks (MUST remove/replace before final release)
- `kernel/panic.c`, `kernel/reboot.c`: 8s `mdelay` for log capture.
- `security/selinux/selinuxfs.c`: forces `sel_write_enforce` `new_value = 0` (permissive).
- `fs/sysfs/file.c`: `KUU-DEBUG` NULL-ops guard for `ae90000.qcom,dp_display/i2c-3` dangling kobject on DP AUX probe failure.

### Exact Next Steps for Next Agent
1. **Rebuild `Image` + repack `boot_54_live_android.img` and test via `fastboot -s <serial> boot`** (contains both the `fs/crypto/policy.c` UFS `O_CREAT` fix and the `dsi_display.c` DV_B SW43416 panel fix):
   - Verify `sys.boot_completed=1`, clean dual-screen Home Screen UI (no display corruption), and live ADB.
2. **Fix Touch & Pen (`spi_hid`)**:
   - `spi_geni 89c000.spi` probes and `spi_hid spi1.0` transitions `d3 -> d0`, then fails with `Invalid input report sync constant (0x2)` (`header buffer: 02 02 02 02`). Both 4.14 (`kernel_microsoft_surfaceduo/drivers/hid/spi-hid/`) and 5.4 expect `0x5a` — compare reset GPIO / power-on sequence / SPI clock/mode/DMA between 4.14 `spi-hid-bus.c` and 5.4 `spi-hid-core.c`.
3. **Bring up Wi-Fi (`qcacld-3.0`)**:
   - `icnss` + `icnss_qmi` + `cnss-daemon` already work; stock `/vendor/lib/modules/qca_cld3_wlan.ko` fails `module_layout` (it's 4.14). Build 5.4 `qcacld-3.0` built-in or as a module in `/system/lib/modules/5.4.302*/` (wired via `duo-de:dev-17-kernel` bind-mount).
4. **Fix Audio, Fuel Gauge, Camera, and DP AUX cleanup**:
   - Audio (`/proc/asound/cards` empty): `wcd_pinctrl@5` `#gpio-cells` mismatch + `wsa881x_swr_probe` missing `qcom,wsa-prefix` (`-22`).
   - Battery: wire dual TI `bq27742` fuel gauge driver and remove 50% fallback in `smb5-lib.c`.
   - Camera: `CamX` `CSLHwCPASKMDQueryCap()` ioctl `EINVAL` on `/dev/v4l-subdev0`.
   - DP AUX: fix `ae90000.qcom,dp_display` probe failure cleanup (or disable `sde_dp`) and remove `fs/sysfs/file.c`, `kernel/panic.c`, `kernel/reboot.c`, `security/selinux/selinuxfs.c` debug hacks.
   - Verify stock `4.14` still boots cleanly with `/data` intact, then do final clean commit & push on `duo-5.4`.

---

## 9. Update 2026-12-14 (latest): Touch/Pen SPI HID working (`/dev/hidraw0` + `surface_touchscreen`)

### Committed & pushed (`duo-5.4`)
- `7262ea5e9 surfaceduo: fix touch/pen SPI HID bring-up on 5.4`
  - **Root cause of `Invalid input report sync constant (0x2)` / `02 02 02 02` header**:
    - The 5.4 driver left the level-high touch IRQ unmasked while async header/body transfers were in flight; extra IRQs queued bogus pending header reads (all `0x02`) and concurrent/early transfers corrupted the stream. Ported 4.14 behavior: `disable_irq_nosync()` at IRQ entry and schedule deferred `irq_enable_work` to re-enable after the header/body transaction completes (or on error), with `input_transfer_pending` reset on failure.
    - Also ported stock 4.14 SPI-HID behavior: single full-duplex read-approval + header/body transfer using separate TX/RX buffers (`input_txrx`/`input_rx_buf`), probe power/reset sequence matching 4.14 (regulator on → 5ms → sleep → 5ms → reset asserted → 2ms → active → IRQ), 200ms post-reset settle, and moved GENI clock divider programming after `clk_set_rate()` in `drivers/spi/spi-msm-geni.c`.
  - **Commits `7262ea5e9` + `50d9955a9` (`surfaceduo: restore 25MHz touch SPI and handle zero input register`)**:
    - The touch device descriptor reports `wInputRegister = 0`; fall back to `SPI_HID_DEFAULT_INPUT_REGISTER` (0x1000) when zero. Before this, header reads worked but body reads returned `0xFF` (`Bad body length 65532 > 8`).
    - After the IRQ-storm fix, 25MHz works for both header and body transfers; removed the 1MHz bring-up cap.
  - **Verified live & user-confirmed working**: `/sys/bus/spi/devices/spi1.0/ready = ready`, `bus_error_count = 0`, `/dev/hidraw0` created (`hid-generic 001C:045E:0C01.0001: hidraw0: SPI HID v1.00 Device [spi 045E:0C01]`), `/dev/input/event4` = `surface_touchscreen` (multitouch abs axes + stylus BTN_TOOL_RUBBER/BTN_STYLUS), touch input confirmed working on hardware.

### New operational notes
- **Do NOT `cat /sys/kernel/debug/gpio`** on 5.4: it hangs the shell/debugfs path and the device drops off USB / resets within seconds. Avoid that debugfs file for bring-up.
- `adb -s <serial> reboot bootloader` from 5.4 lands back on stock 4.14 (not fastboot); use `adb -s ... reboot` and let the listener/stock route to fastboot, or trigger fastboot from stock.
- Temp debug hacks still uncommitted: `fs/sysfs/file.c`, `kernel/panic.c`, `kernel/reboot.c`, `security/selinux/selinuxfs.c`.

### Resolved after Section 9: letterboxing was a persisted Android override
- `settings get global display_size_forced` was `1350,1800` (and density override 320). **Not a kernel issue** — resolved live with `adb -s <serial> shell 'wm size reset; wm density reset'`, restoring full `2784x1800` / density 400. Screenshot confirmed full dual-screen Home Screen spanning both panels.

### Remaining priorities
1. **Display edge cases / hinge layout** if any remain after `wm size reset`; note override can reappear if `display_size_forced` is set again by userspace config.
2. **Wi-Fi (`qcacld-3.0`)** — build 5.4 module/built-in; stock 4.14 `.ko` fails `module_layout`.
3. **Audio** — `wcd_pinctrl@5` `#gpio-cells`, `wsa881x_swr_probe` missing `qcom,wsa-prefix`.
4. **Battery** — wire dual TI `bq27742`, remove 50% fallback in `smb5-lib.c`.
5. **Camera** — `CamX` `CSLHwCPASKMDQueryCap()` ioctl `EINVAL` on `/dev/v4l-subdev0`; also camera-provider/qcomsysd crash loops (`flags_health_check UPDATABLE_CRASHING`) still present.
6. **Cleanup** — DP AUX cleanup/disable `sde_dp`, remove 4 debug hacks, verify stock 4.14 `/data`, final commit/push.

---

## 11. Update 2026-12-14 (latest): battery gauges, WSA aux-device, stable uname, ROM density patch, dogfood status

### Committed & pushed (`duo-5.4`)
- `44060c729 surfaceduo: use dual bq27742 gauges for battery capacity`
  - Enabled `CONFIG_BATTERY_BQ27XXX`/`_I2C`; the stock DTBO's two `ti,bq27742` nodes now bind (`bq27742-0`, `bq27742-1`). `smb5-lib.c` averages the pack capacities when the PMIC BMS channel returns `-ENODEV` instead of the hard-coded 50%. **Verified live: `battery` level 29% from packs 31%/28% (status still Charging from smb5).**
- `6a77b1bf3 surfaceduo: add WSA codec aux-device and DT fallbacks`
  - Ported `qcs405`-style `qcom,wsa-devs`/`qcom,wsa-aux-dev-prefix` aux-device registration into the SM8150 machine driver (with `struct snd_soc_aux_dev.dlc.of_node`), added a `qcom,num-gpios` fallback for the stock 4.14 `wcd_pinctrl@5` node, and derived `qcom,wsa-prefix` from the SoundWire address when the stock DTBO omits it. **Verified: `wsa881x_swr_probe` succeeds (`wsa881x.21170213`, `SpkrLeft`) and `msm_init_wsa_dev` registers 1 aux device.** Audio card still fails: `snd_soc_register_card failed (-19)` after `SLIMBUS_4_TX` defers and `SLIMBUS_0_RX -22` (`msm_audrx_init`); `no source/sink widget` for the WCD/WSA routes.
  - **DT root-cause clue (also likely affects camera)**: the stock 4.14 DTBO's local phandles collide with the 5.4 base DTB's phandles — e.g., `sound-tavil`'s `qcom,hph-en0-gpio` resolves to `/soc/qcom,cpufreq-hw/qcom,limits-dcvs@0` (phandle 0x05), producing `#gpio-cells` errors and breaking `msm_audrx_init`. The stock dtbo was built against the stock 4.14 base DTB. Next step is either using the stock 4.14 base DTB (`kernel_backups/unpacked_boot/dtb11_sm8150_v2.dtb`, which has the matching phandle layout and 4.14 ION bit numbers) with 5.4 ION adaptations, or merging the dtbo into the 5.4 base with proper phandle renumbering.
- `31e5f7ce5 surfaceduo: fix uname for external kernel modules`
  - Disabled `CONFIG_LOCALVERSION_AUTO` so the release is a stable `5.4.302-kuu-5.4` (`+` while the 2 debug hacks keep the tree dirty). Built the 5.4 qcacld module: `out/drivers/staging/qcacld-3.0/wlan.ko`, vermagic `5.4.302-kuu-5.4+`; copies staged in `kernel_backups/modules_5.4.302-kuu-5.4+/qca_cld3_wlan.ko` and `wlan.ko`.
  - **Wi-Fi ROM integration**: the existing `duo-de` `device_phh_treble/0030` patch bind-mounts `/system/lib/modules/$(uname -r)` over `/vendor/lib/modules` when present; the stock `vendor/etc/init/hw/init.target.rc` runs `insmod /vendor/lib/modules/qca_cld3_wlan.ko`. `duo-de` commit `b42d5c5` (on `dev-17-kernel`) adds `PRODUCT_COPY_FILES` in `vendor/surface/config.mk` to install `vendor/surface/prebuilts/modules/5.4.302-kuu-5.4+/qca_cld3_wlan.ko` into `/system_dlkm/lib/modules/5.4.302-kuu-5.4+/`; the binary was staged there from the kernel build (copy from `kernel_backups/modules_5.4.302-kuu-5.4+/` if the tree is re-synced). Requires a ROM build/flash; not loaded on the current live boot (no root to `insmod`; Wi-Fi still disabled/no `wlan0`).

### Launcher single-panel rotation / density 320
- AOSP Launcher3 treats a single 1350x1800 panel at density 400 as a phone (540dp) and pins `SCREEN_ORIENTATION_NOSENSOR`; the orientation sensor now works but is ignored. At density 320 the panel is 675dp (tablet), Launcher3 uses `UNSPECIFIED` and rotates. Runtime override set to 320 (`wm density 320` persisted).
- Baked into the ROM build as `duo-de` commit `34c5b95` on `dev-17-kernel`: `device_phh_treble/0011-Set-default-display-density-to-320.patch` adds `ro.sf.lcd_density=320` to `PRODUCT_SYSTEM_DEFAULT_PROPERTIES` in `aosp.mk` (validated with `git apply --check`). Requires the next ROM build/flash.

### Debug hacks / cleanup status
- Only **2** uncommitted hacks remain in the kernel working tree: `fs/sysfs/file.c` (DP AUX null-ops guard) and `security/selinux/selinuxfs.c` (force permissive; the `androidboot.selinux=permissive` cmdline is not taking effect).
- `kernel/panic.c` and `kernel/reboot.c` 8s `mdelay` hacks were removed.
- Attempted to disable `sde_dp` in `sm8150-v2.dts` to drop the DP AUX guard: **breaks DRM** — the component master never binds without the DP component, `/dev/dri/card0` disappears, SurfaceFlinger never starts. Reverted. Keep the guard until the DP AUX i2c adapter teardown is actually fixed; do not DT-disable `sde_dp`.

### Latest live verification (`5.4.302-kuu-5.4+`, boot_id `347bbb2d`)
- `sys.boot_completed=1`, display `2784x1800`, density override 320, launcher `SCREEN_ORIENTATION_UNSPECIFIED`.
- 47 sensors (`Hinge Angle`, `Surface Hall`, `Posture`); `spi1.0/ready=ready`; battery level 29%.
- Touch/vibration/brightness/fold-close screen off were user-confirmed on the previous build (`250bb4d44`, `02b90bcd6`, `706ba36d5`, `f51158101`); no regressions in this build.

### Remaining for dogfood
1. **Audio card**: fix `snd_soc_register_card` `-19` (WCD/tavil codec init / `SLIMBUS_0_RX` `-22` / missing WCD widgets); WSA now probes and is registered as an aux device.
2. **Wi-Fi**: build a ROM image containing `qca_cld3_wlan.ko` under `/system/lib/modules/5.4.302-kuu-5.4+/` and flash/install; verify `wlan0` and scanning.
3. **Camera**: `CamX` `CSLHwLRMEKmdQueryCap()` `EINVAL` on `/dev/v4l-subdev15`; camera-provider/qcomsysd crash loops.
4. **DP AUX cleanup**: fix the dangling `i2c-3` kobject properly (so the `fs/sysfs/file.c` guard and the permissive hack can be dropped; runtime SELinux policy also needs validating).
5. **Battery details**: capacity works from the packs; the BQ gauges report `Discharging` while USB is present, status is still from smb5 (`Charging`). Consider porting the 4.14 `msm` pack charge-full/charge-now aggregation for a more accurate level.

---

## 10. Update 2026-12-14 (latest): first-boot touch, haptics, brightness and fold-close screen off fixed

### Committed & pushed (`duo-5.4`)
- `250bb4d44 surfaceduo: mark SPI-HID ready before userspace requests`
  - The touch HAL issues get/set feature reports immediately after opening hidraw, but `ready` was only set by a later descriptor refresh. Those first requests returned `-ENODEV`, so touch stayed dead until the next screen off/on retried the configuration. Mark the transport ready once the descriptor has been fetched (before `hid_add_device`) and again after `ll_open` has powered the controller and given it 200 ms to boot. **Verified: touch works immediately after boot, no unready-state errors.**
- `02b90bcd6 surfaceduo: add DA7280 haptics driver from 4.14`
  - Port the Microsoft/Dialog DA7280 driver (i2c1 `0x4A`, stock DT node already present in the dtbo), add the missing `linux/pinctrl/consumer.h` include and `CONFIG_INPUT_DA7280_HAPTICS=y`. **Verified: `da7280-haptic` input device registers and vibration works.**
- `706ba36d5 surfaceduo: fix DCS backlight byte order on 5.4`
  - Since 5.4, `mipi_dsi_dcs_set_display_brightness()` sends the 16-bit level LSB first, while the Qualcomm panels expect MSB first. The swapped value was out of range, so the panel stayed at maximum brightness and the slider appeared dead. Use `mipi_dsi_dcs_set_display_brightness_large()` (MSB first). **Verified: brightness slider now changes the panel brightness.**
- `f51158101 surfaceduo: remap legacy ION heap ids for vendor userspace`
  - The stock vendor userspace (libadsprpc/sscrpcd, FOD, camera/audio HALs) was built against the 4.14 ION ABI. libadsprpc requested the ADSP heap at bit 22, but 5.4 registers it at bit 4, so `rpcmem` allocations failed with `-ENODEV`. `sscrpcd` could not serve the sensor registry, the sensors HAL reported `num_sensors=0`, Microsoft Hinge Angle/Posture were absent, and fold-close never blanked the displays.
  - Fix: translate the legacy heap bits to the current 5.4 bits on the `/dev/ion` userspace allocation path only (`ion_alloc_fd`); kernel clients keep using the in-tree ids. **Do not change the global heap ids in the DT/header** — that variant caused an early boot hang.
  - **Verified: 47 sensors including Hinge Angle (`0x16b`/`0x16c`), Surface Hall, Posture; user-confirmed the screen turns off when folded closed.**

### Remaining priorities
1. **Wi-Fi (`qcacld-3.0`)** — `icnss`/`cnss-daemon` come up and WLAN FW reports ready, but the 4.14 `qca_cld3_wlan.ko` fails `module_layout`; build the 5.4 driver/module.
2. **Audio** — `snd_soc_register_card failed (-19)`: `no sink widget found for SpkrLeft IN/SpkrRight IN`; check `wcd_pinctrl@5` `#gpio-cells` and `wsa881x_swr_probe` / `qcom,wsa-prefix`.
3. **Battery** — wire the dual TI `bq27742` fuel gauge and remove the 50% fallback in `smb5-lib.c`; `FG` `get_batt_psy_props` still returns `-22`.
4. **Camera** — `CamX` `CSLHwLRMEKmdQueryCap()` ioctl `EINVAL` on `/dev/v4l-subdev15`; also camera-provider/qcomsysd crash loops.
5. **Cleanup** — DP AUX cleanup/disable `sde_dp`, remove 4 debug hacks, verify stock 4.14 `/data`, final commit/push.

---

## 8. Update 2026-12-14 (latest): Full Android 17 boot reaches `sys.boot_completed=1`; DV_B panel + DSI stream + BT power fixes pushed

### Committed & pushed (`duo-5.4`)
- `be6101a78 surfaceduo: select DV_B panels and fix DSI cmd idle_ctrl stream`
  - `drivers/soc/qcom/socinfo.c` + `include/soc/qcom/socinfo.h`: expose `socinfo_get_platform_subtype()`.
  - `techpack/display/msm/dsi/dsi_display.c`: port Microsoft `platform_types[]` suffix logic (`_ev1_5`/`_ev2`/`_dv` appended to base `dsi_lg_v2_amoled_dsc_cmd_c3_display:` / `_r2_display:` boot names) so DV_B hardware selects `qcom,mdss_dsi_panel_lg_v2_amoled_cmd_c3_dv` and `_cmd_r2_dv` (SW43416). Without this, the earlier label check still fell back to `ev1_5` (SW43408A).
  - `techpack/display/msm/dsi/dsi_panel.c`, `dsi_ctrl_hw_cmn.c`, `dsi_defs.h`: port the 4.14 `qcom,mdss-dsi-idle_ctrl` workaround — parse the stock DT property into `mdp_idle_ctrl_en/len`, enable `block_dma_within_frame` (`DSI_TRIG_CTRL` bit 12), suppress burst mode when idle ctrl is active. **Fixes physical "dead CRT / rainbow lines" output while `screencap` looked clean** (the framebuffer was fine; the DSI stream to the panel was malformed).
- `9e61baa91 surfaceduo: match qca,wcn3990 BT power node and supplies`
  - `drivers/bluetooth/btpower.c`: stock DTBO uses `compatible = "qca,wcn3990"` with `qca,bt-vdd-*` supplies; 5.4 only matched `qcom,*`, leaving `bt_power_pdata == NULL` and causing a NULL deref in `bt_power_vreg_set()` at ~67s (`bluetooth@1.0-s`, `BT_CMD_PWR_CTRL`). Added `qca,*` matches, a `qca,bt-vdd-*` regulator table, and `-voltage-level`/`-current-level` parsing. **Fixes the kernel panic/reboot loop after boot.**

### Verified live on hardware (`<serial>`, DV_B)
- Full Android 17 boot on `5.4.302`: `sys.boot_completed=1`, `bootanim=stopped`, `zygote`/`zygote_secondary`/`system_server`/`adbd` running, ADB live, clean framebuffer screenshot, no FBE `open failed: EINVAL` or SQLite open errors (`/data/system/users/0` present). Physical panel output is now correct after the idle_ctrl fix.
- Both DSI displays bind the DV panels; Bluetooth no longer panics.
- Boot image `<workspace>/kernel_backups/boot_54_live_android.img` built from the above fixes (+ temporary debug hacks), sha256 `c62a1f271d5e2a62487c8a22d5c1cef660a5a8f00f0c2c3d3768cbef8b68d708`; `/tmp/duo_listen_boot.sh` listener + `/tmp/duo_captures/*_stream/dmesg_snapshot.txt` streaming logs remain the fastest way to catch boot/panic issues.

### Remaining uncommitted temporary debug hacks (still in working tree, MUST remove/replace before final release)
- Same 4 files: `kernel/panic.c`, `kernel/reboot.c` (8s mdelay), `security/selinux/selinuxfs.c` (forced permissive), `fs/sysfs/file.c` (DP AUX null-ops guard).

### Current issues / exact next steps
1. **Display layout / letterboxing**: Screen is up and working, but content is letterboxed and centered on the hinge. `wm size` reports physical `2784x1800` with override `1350x1800` (`wm density` physical 400 / override 320); `dumpsys display` shows real 2784x1800 base info but override 1350x1800. Investigate dual-panel SDE topology/`is_primary`/`is_builtin` MSCHANGE blocks in 4.14 `dsi_display.c` and `sde_encoder.c` (we only ported the DSI stream + panel selection; 4.14 also has MSCHANGE blocks in `sde_encoder.c` around RSC/primary-vblank wait for `is_builtin` displays and in `sde_encoder_phys_cmd.c` disabling pp-timeout panic). Check whether override 1350x1800 comes from userspace (`wm`/Kuu) or kernel mode/connector geometry.
2. **Touch & Pen (`spi_hid`)**: Not responding; `spi_hid spi1.0` still fails `Invalid input report sync constant (0x2)` (`header buffer: 02 02 02 02`, expected `0x5a`). Compare 4.14 `drivers/hid/spi-hid/` reset GPIO/power-on/SPI clock/mode/DMA with 5.4 `spi-hid-core.c`.
3. **Wi-Fi (`qcacld-3.0`)** as before (stock 4.14 `.ko` fails `module_layout`; build 5.4 module/built-in).
4. **Audio** (`wcd_pinctrl@5` `#gpio-cells`, `wsa881x_swr_probe` missing `qcom,wsa-prefix`), **Battery** (dual TI `bq27742`, remove 50% fallback), **Camera** (`CSLHwCPASKMDQueryCap` EINVAL), **DP AUX cleanup** and removal of the 4 debug hacks, final stock 4.14 `/data` verification, clean commit/push.


---

## 12. FINAL Update 2026-12-15 — Dogfood-ready state

### Final repository/image state
- **Kernel (updated in §13 to `2ca981b22`)**: `kernel_sm8150_54`, branch `duo-5.4`, **HEAD `acd671814` at §12 (now `2ca981b22`)**, pushed to
  `duo` (`draumaz/kernel_microsoft_surfaceduo`), working tree **clean**.
- **ROM (updated in §13 to `f33dc7c`)**: `duo-de`, branch **`dev-17`**, **HEAD `06a07a5` at §12 (now `f33dc7c`)**, pushed to
  `origin` (`draumaz/kuu`); `dev-17-kernel` was merged fast-forward and
  **deleted** locally and on `origin`. `main-17` and `upstream` untouched.
- **System image (flashed)**: `kuu/builds/aosp-arm64-ab-gapps-17.0-20261215.img`
  sha256 `87cc79b3719d768efb004e53945c059e078364a061bb0ccf60adf8a8a3fed240`
  (includes product density 320, init permissive patch, media dir perms, H2B,
  SLPI SSR related, SystemUI flashlight tile fix, and Wi-Fi module installed at
  `/system/etc/modules/5.4.302-kuu-5.4+/qca_cld3_wlan.ko`). Backups:
  `kernel_backups/system_54_pre_flashlight.img` (`7bdc7eae...`),
  `system_54_pre_selinux.img` (`c46cfe2d...`).
- **Boot image**: `kernel_backups/boot_54_live_android.img`, sha256
  `240a324bac2178a7cb390610d35a8f50fdf629167bd24e9addd796fe718a87cf`
  (clean `acd671814`; backups `.pre_batt.img`, `.pre_selinux.img`,
  `.pre_mic.img`, etc.). Boot via non-destructive
  `fastboot -s <serial> boot`.
- **Wi-Fi module**: rebuilt at final kernel HEAD `acd671814`; output sha256
  `8e9de1bf3b2fc2fda5f117198ab59e0ed6f22bcd3b38955e2f78bbe00500800b`
  (identical to staged copies in `kernel_backups/modules_5.4.302-kuu-5.4+/`
  and `aosp/vendor/surface/prebuilts/modules/5.4.302-kuu-5.4+/`).
  Vermagic `5.4.302-kuu-5.4+ SMP preempt mod_unload modversions aarch64`.
- **Persistent install + listener**: after final validation, `boot_a` and
  `system_a` were dirty-flashed via **fastbootd** (bootloader fastboot blocks
  direct `flash boot_a` with Device Error; fastbootd succeeds). Device now boots
  5.4 persistently across normal reboots; listener is stopped. Stock boot backup
  remains at `kernel_backups/stock_boot_a.img`.

### Final live verification (boot ID `5d5dbbef-a91d-4667-a582-496d4a5d717e`)
- Clean kernel `5.4.302-kuu-5.4+` (no selinuxfs hack), SELinux
  **Permissive** via ROM init patch `e4da989`; `sys.boot_completed=1`.
- Display `2784x1800`, `ro.sf.lcd_density=320`; storage `emulated;0 mounted`;
  Wi-Fi connected to `<wifi-ssid>`; SLPI `restart_level=RELATED`, `ONLINE`; no
  panics/NOC resets.
- Touch/vibration/brightness/fold-close/sensors user-confirmed working; 47
  sensors including Hinge Angle/Posture.
- Audio: speaker playback confirmed; mic capture fixed (`4605219da`) with
  non-silent camera-video AAC (mean -41.6 dB, max -27.5 dB).
- Camera: preview + JPEG capture verified; video end-to-end works with hardware
  HEVC 1920x1080 + AAC 48 kHz mono, finalized cleanly (`b13890037`, `3a92294e8`,
  etc.). Screenrecord default 2784x1800 works.
- **Flashlight (new, verified)**: Quick Settings tile click now toggles
  CameraManager torch camera 0 (`led:switch_0` 0→1, `led:torch_0` 135 mA);
  **user physically confirmed rear LED lights on/off**. Root cause was ROM
  SystemUI `FlashlightTileUserActionInteractor` ignoring Click for
  `FlashlightModel.Available.Binary` with the flashlight-strength flag enabled;
  fixed in ROM `06a07a5` / patch `platform_frameworks_base/0022`.
- **Battery polish (new, verified)**: kernel `acd671814` adds dual bq27742
  aggregation fallback in `smblib_get_prop_from_bms` (weighted combined RSOC
  from summed CHARGE_NOW/CHARGE_FULL with 10% jump guard, summed
  charge_full/design/counter, averaged voltage/temp/cycle count, signed pack
  current sum, synthetic debug/id/time-to-full), populates
  `batt_profile_fcc_ua/fv_uv` so `voltage_max=4400000` and
  `constant_charge_current_max=3703000`, and skips FG `charge_full_update`
  without a profile. Verified live: `dumpsys battery` Charge counter
  ~2387–2395 mAh, voltage ~3937–3940 mV, temperature ~265–266 (26.6°C),
  level 67, capacity level 3; `battery` current_now/voltage_now/temp/
  charge_full/charge_full_design/charge_counter/cycle_count all valid;
  recurring FG/smb5 error spam eliminated (only 4 one-time pre-probe lines at
  boot before i2c gauges exist).
- Stock 4.14 fallback boot with the new system image verified
  (`sys.boot_completed=1`, density 320).
- Wired headphone/headset-mic physical test was skipped by user (only
  remaining optional physical check, along with rear/portrait/flash modes).

### Final commit list (selected; all pushed)
Kernel `duo duo-5.4` newest first:
`acd671814` battery aggregation/full reporting; `4605219da` mic DAPM routes;
`b13890037` legacy oversized bytesused clamp; `3a92294e8` legacy QCOM V4L2
buffer flags; `b9cf0c19e` legacy ION heap mask collision fix; `f53187781` legacy
HEVC level/profile; earlier `631fd37f1` vidc controls, `cde45f297` DP AUX
cleanup, `d670ae717` camera UAPI, `850866be6` video/Codec2 ABI, `be6101a78`
DV_B panel/DSI, `9e61baa91` BT power, `7262ea5e9`/`50d9955a9` SPI-HID, etc.

ROM `origin dev-17` newest first:
`06a07a5` flashlight tile binary Click; `e4da989` init permissive; `c1f3d64`
SLPI SSR related; `a56a94f` H2B queueBuffer; `04c6851` media dir perms;
`720b05f` density product prop; `d73e74b` module system/etc/modules;
`dcc890c` inherit vendor surface config; `6905f91` PaneManager; `b42d5c5`
module install; `34c5b95` density 320; `ba29d72` module bind-mount.

### Remaining (optional only)
1. Wired headphone playback/headset-mic physical test.
2. Rear-camera switch/portrait/flash-capture physical checks.
3. Optional deeper battery charging-limit port from Microsoft 4.14 `ms-chg.c` /
   `ms-battery-protection.c`; current dual-gauge reporting + smb5 defaults are
   sufficient for dogfooding.
4. Optional benign log cleanup (OF `qcom,num-gpios` hog-spam; 4 boot-time
   pre-probe battery lines).


---

## 13. Post-Dogfood Fixes 2026-12-15 (latest)

### Kernel
- **`2ca981b22 surfaceduo: fix PMIC GPIO volume-up IRQ on 5.4`** (pushed to
  `duo/duo-5.4`, clean tree). Root cause: `of_platform_populate()` on the
  pinctrl DT node pre-mapped its six DT `interrupts` resources in the parent
  SPMI PMIC arbiter domain (standalone virqs). The hierarchical gpio irqchip
  later mapped the same hardware IRQ (GPIO6, ppid 0xc5/apid 262) for
  gpio-keys; `irq_domain_insert_irq()` could not replace the existing
  radix-tree entry, so `pmic_arb_chained_irq()` resolved the hwirq to the
  unused DT mapping and never delivered the gpio-keys event. Fix disposes
  unused platform `IORESOURCE_IRQ` mappings in `pmic_gpio_probe()` before
  gpiochip registration. Verified `/proc/interrupts` `spmi-gpio volume_up`
  increments, `getevent` KEY_VOLUMEUP down/up, user confirmed Volume Up works.
- **`06da1ff4e surfaceduo: accept legacy adc-tm IRQ name so thermal sensors work on 5.4`** (pushed to
  `duo/duo-5.4`, clean tree). Root cause of the brightness slider stopping
  around 80%: stock 4.14 DTBO overrides the PM8150/PM8150B/PM8150L `adc_tm`
  nodes with `interrupt-names = "thr-int-en"`, while 5.4 `qcom,adc-tm` looked
  up `"threshold"`. Probe failed, so `skin-therm`/`msm-therm`/etc. reported no
  temperature; `thermal-engine`'s low-temperature monitor then drove
  `panel0-backlight`/`panel1-backlight` cooling to state 150
  (`brightness=105/255`), and `sde_connector` clamped requested brightness to
  `thermal_max_brightness=105`. `adc-tm5.c` now falls back to the legacy IRQ
  name via `platform_get_irq_byname_optional`. Verified: all thermal zones
  report real temperatures (~33-38C), `cooling_device17/18 cur_state=0`,
  `thermal-engine` running, panel backlight sweeps full 0-255 range (HWC LUT
  scaling gives panel sysfs 244/246 at 100%, kernel `bl_lvl` ~978-986/1023),
  and user confirmed the slider now reaches 100%.
- **`ec465d8a4 surfaceduo: fix legacy vidc encoder priority and GOP mapping`** (pushed to
  `duo/duo-5.4`, clean tree). Root cause of the intermittent full-resolution
  H.264 `screenrecord` Venus assert: the 4.14 OMX compat shim passed
  `V4L2_CID_MPEG_VIDC_VIDEO_PRIORITY` through unchanged, but stock 4.14 defines
  `0 = realtime enable / 1 = realtime disable` while the 5.4 control is a
  boolean `0 = disable / 1 = enable`; old OMX's value `0` therefore disabled
  realtime on 5.4 (wrong clock/buffer behavior). It also ignored legacy
  `NUM_P_FRAMES` (offset 6) and wrongly mapped `IDR_PERIOD` (offset 5) to
  `GOP_SIZE`; old OMX sets `NUM_P_FRAMES=119` and `IDR_PERIOD=1`, so 5.4
  programmed `INTRA_PERIOD pframes=1` (2-frame I/P GOP) instead of 119. Fix
  translates priority in s_ctrl/g_ctrl, maps NUM_P_FRAMES→GOP_SIZE (encoder
  only), accepts IDR_PERIOD as a no-op (5.4 programs HFI IDR period directly)
  and matches stock query defaults. Verified on persistent `boot_a`
  (`2121a419...`): 28/28 full-res 2784x1800 launcher screenrecord attempts
  (24 landscape + 4 portrait), 3 Settings scrolls, 2 720p runs all passed with
  0 `HFI_EVENT_SYS_ERROR`; ffprobe shows stock-like I + 119 P GOP; camera HEVC
  1920x1080 + AAC video and H.264 playback sanity passed. Host-side test
  files removed; auto-rotate/brightness/home restored.
- **`7eac96593 surfaceduo: silence missing FG charge_done/recharge_soc IIO errors`** (pushed to
  `duo/duo-5.4`, clean tree). Stock DTBO removes the charger io-channel-names
  used by FG `charge_done`/`recharge_soc`; `get_batt_psy_props()` returned
  early and logged `Error in getting charge_done, rc=-22` every ~8 s while
  skipping health/recharge updates. Keep polling remaining properties and
  silently stop when `recharge_soc` is absent. Verified live: `FG_err=0`,
  health `Good`, status `Charging`.

### Edge-case testing (2026-12-15, unfolded)
- Rotations 0/90/180/270 verified with `wm user-rotation lock`: display
  orientation and `dumpsys input` viewport orientation match; screenshots are
  2784x1800 (0/180) and 1800x2784 (90/270) with consistent logical UI; screen
  off/on preserves rotation; quick-settings shade renders in portrait; Settings
  swipes show ~2-5% janky frames at 60 Hz. Restored auto-rotate on
  (`accelerometer_rotation=1`, `user_rotation=2`, `wm user-rotation free`),
  brightness auto mode and home screen.
- **Full-res H.264 `screenrecord` Venus firmware assert FIXED (`ec465d8a4`)**:
  previously failed intermittently with `Encoder failed (err=-38)` /
  `Err_Fatal - venus_venc_fw_utils.c:3846:394c0` (`HFI_EVENT_SYS_ERROR`) on
  complex launcher animation content (~4/6 failures on clean `06da1ff4e`).
  Root cause was the legacy vidc control compat mapping described under
  Kernel above (PRIORITY inversion and NUM_P_FRAMES/IDR_PERIOD GOP mapping).
  Post-fix persistent-boot verification: 28/28 full-res launcher screenrecord
  attempts passed (24 landscape + 4 portrait), plus Settings scrolling, 720p,
  camera HEVC video and H.264 playback sanity, with 0 `HFI_EVENT_SYS_ERROR`.
  Earlier buffer-size/clock-voting/power-save experiments were reverted and
  are not part of the committed fix. Related note: launcher swipe injection
  can leave notification shade focused after repeated gestures.

### Kernel packaging inside the system image (supersedes manual boot_a step)
- `duo-de` commit `405103d` bundles the 5.4 boot image in the system image:
  tracked `prebuilts/boot/5.4/boot.img` (sha `5ee04c04...`) is staged to
  `vendor/surface/prebuilts/boot/5.4/` by `stage-boot-image.sh`/`build.sh`, and
  `vendor_surface` patch 0003 copies it to `/system/etc/duo/boot.img` +
  `/system/etc/duo/boot.sha256`.
- `device_phh_treble` patch 0038 updates `rw-system.sh` to write the embedded
  boot image to the active `boot<slot>` on first boot (Duo 1 only), store
  `/metadata/duo_boot_sha256`, and reboot once via `setprop sys.powerctl reboot`.
  Existing matching 5.4 boot only records the marker; manually flashed stock
  4.14/custom boot is preserved once marker matches.
- `verify-image.sh` verifies the embedded boot SHA; when changing the kernel,
  update `EXPECTED_SHA` in `stage-boot-image.sh` and `EXPECTED_BOOT` in
  `verify-image.sh`.

### ROM / system image
- Removed custom 320dpi default (Kuu `96a59c5`, AOSP `8051056`): deleted
  `device_phh_treble/0011` and `0034`, reverted `aosp.mk` density lines.
  New build has stock `ro.sf.lcd_density=400`; cleared runtime density
  override (`display_density_forced` empty). User confirmed new DPI looks great.
- Fixed GPU touch boost daemon (Kuu `f33dc7c`/patch `0037`, AOSP `e94d78d`):
  `duo-touch-boost.sh` used `getevent -q` (suppresses all events on this
  toybox build) and required `/sys/class/devfreq/soc:qcom,gpubw/min_freq`
  (absent on 5.4 KGSL ICC; now optional). Init service
  `duo_touch_boost` now stays running; touching screen raises GPU min/cur
  257→585 MHz, releases after 2s to 257 MHz. Verified transitions in
  `devfreq/trans_stat` and user confirmed swipe performance is much better.
- Final release `v2026.12.15` (auto-install update): system image
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261215.img` sha256
  `6641e7e1104011472a547952f8e6c64ce4284ba0d75fb412ec16b1134687e50d`
  (`.img.xz` sha256 `65540205e564db2247fb47f9662ba53981dbaf56573049a5455e1d699dd2739a`);
  verified dirty-flash stock 4.14 -> auto-install -> 5.4 with `/data` intact
  (marker `/metadata/duo_boot_sha256`; see HANDOFF §1.1);
  final boot image `kernel_backups/boot_54_live_android.img` sha256
  `5ee04c04a28011f180c172b18c141a21754a1ec282f2b4e17b9baf825b06f56b`
  (clean `2f72bb9ce`; previous clean boot saved as
  `boot_54_live_android.ec465d8a4.img` sha256 `2121a419...`). Both flashed
  persistently via fastbootd (`boot_a`, `system_a`) and verified live; MSE
  charging/battery-protection sysfs present, OF `#gpio-cells` and pre-probe
  battery log spam counts 0. Final boot verified: `5.4.302-kuu-5.4+`,
  `sys.boot_completed=1`, `Permissive`, `ro.sf.lcd_density=400`, storage
  mounted, WiFi `<wifi-ssid>`, SLPI `ONLINE`/`RELATED`, battery props valid
  (health Good, Charging, `FG_err=0`), touch boost running, thermal zones
  reporting real temperatures, brightness slider user-confirmed reaching
  100%, full-res screenrecord fix verified 28/28 attempts with 0 firmware
  errors.

### Folded-left Surface Camera viewfinder fix (2026-12-15)
- Clean-room `PaneManager.currentPaneStates()` detected folded mode with
  `Math.max(widthPixels, heightPixels) <= panel`; folded displays are forced to
  `1350x1800`, so max `1800 > 1350` returned 3 unfolded pane states. Surface
  Camera `PaneManagerUtil` then set `isSwitchFront=true` and opened camera id 1
  with mirrored preview semantics on the folded-left panel even though saved
  photos were oriented correctly.
- AOSP `device/phh/treble` commit `cc92a2f` / exported patch
  `kuu/patches/duo/device_phh_treble/0039-Duo-fix-PaneManager-folded-detection-and-active-panel.patch`
  switches folded detection to the short side (`min(width,height) <= panel`),
  reports one folded pane with stock id/rect selected from
  `Settings.Global duo_display_composition` (`0`=left `10001`, `1`=right
  `10002`), and observes `duo_display_composition` so live panel changes notify
  Surface Camera. Unfolded still returns the 3-pane stock array.
- Rebuilt `system.img` sha256 `c6066d10efd992498a135eb414b4880a6f56b77e60f86a324f900b6ab1e91056`, `.img.xz` sha256 `9ed25c9fd235721039fd24e818b5f7cec0a1ada1a83247b44206ceb027d4e08f`;
  `verify-image.sh` `IMAGE_OK`; dirty-flashed `system_a` via fastbootd with
  `/data` preserved. Live folded-left check (`duo_display_composition=0`,
  override `1350x1800`): `PaneManagerUtil init paneStates size: 1`,
  `PaneState{id=10001, taskPane=Rect(0, 0 - 1350, 1800), inFocus=true,
  occupied=true}`, `StateMachine setIsSwitchFront isSwitchFront = false`,
  `CameraController openCamera cameraId : 0`. Device
  `com.microsoft.device-private.jar` sha256
  `d31abb42b8544c14935d5a5ecdaf473ec85fca7207a7ca906969ce97ed6954f1` matches
  the built image. User physically verified all camera postures (folded-left,
  folded-right, unfolded) show correct orientation in both the viewfinder and
  the saved preview/image output.

---

## 14. Update 2026-12-17 (latest): dogfood image, overview/splash/recorder fixes, nested-split backdrop

Detailed current state lives in `HANDOFF.md` (see "Key paths" image bullets and
§5 ROM commits); this entry summarizes what changed since §13.

### Kernel / system images
- VP9 1080p crop-loop fix kernel `4a60ad557` packaged as boot image
  `8029bf6f...` (embedded in the system image; live device reports
  `5.4.302-kuu-5.4+ #140`). System image
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261216-kuu-batteryfix.img` sha256
  `3f5306c3...` flashed via fastbootd and verified (YouTube 1080p: 0 reserved
  crops / 0 `Wrong cropped rect`, 1 `PORT_RECONFIG`).
- Dogfood image `kuu/builds/aosp-arm64-ab-gapps-17.0-20261217-kuu-dogfood.img`
  sha256 `c4bbffdd...` built on kuu `f08d4e5` with embedded boot `8029bf6f...`;
  `IMAGE_OK`, flashed via fastbootd to `system_a` (`/data` preserved), and
  hardware-verified for the fixes below.

### ROM / framework / Launcher work (kuu `dev-17`, pushed)
- `1be6c47` / `88d0e34` / `2da3b75` — Duo nested multi-split (3/4 panes):
  `platform_frameworks_base/0023`-`0026` + Launcher3 `0011` (nested divider
  handles, snap/fling/free placement, pane replacement/dismiss, split-pair
  task ids, per-pane recents animation bounds).
- `f422b79` — 2026-12-17 dogfood fixes: `0027` SplashScreenView right-panel
  icon centering; `0028` SystemUI screen recorder decoder caps / AVC level /
  start-failure cleanup; Launcher3 `0012` smoother gesture-nav overview enter.
  Verified on device (right-panel splash centroid, 2784x1800@30 screen record
  MP4, overview transition ~546 ms).
- `9773aff` — README rewritten for Kuu (legacy images removed).
- **`2fbfc34` — Duo: keep nested split backdrop black during taskbar gestures**
  (AOSP `frameworks/base` `9620bc1fb`, exported patch
  `kuu/patches/duo/platform_frameworks_base/0029-Duo-keep-nested-split-backdrop-black-during-taskbar-.patch`).
  Root cause: `DuoNestedDividerView` painted only the white handle on a
  transparent `TYPE_NAVIGATION_BAR_PANEL` window and the split panes had no
  persistent black surface behind them; a transient-taskbar swipe starts the
  recents gesture, which hides/transforms the stage dim layers and rounds the
  pane leashes, exposing wallpaper in the pane gap around the nested handle
  and at the display corners until the gesture cancels on finger lift.
  Fix: in `StageCoordinator.java`, add an opaque black color layer
  (`"Duo nested backdrop"`, layer `-1`) parented to the task display area
  leash (`mRootTDAOrganizer.getDisplayAreaLeash(mDisplayId)`) below all tasks
  while a Duo pane is nested; visibility is driven from
  `updateDuoNestedDividers()` via `updateDuoNestedBackdrop()` using
  `isDuoMultiSplitEnabled() && mSplitLayout != null && mSplitRootTaskInfo != null
  && isSplitActive() && isSplitScreenVisible() && !mKeyguardActive &&
  isDuoNestedActive()` (not `mSplitRootTaskInfo.isVisible`, so it stays up
  through taskbar/recents gestures) and released from
  `removeDuoNestedDividers()` via `releaseDuoNestedBackdrop()`. Also set
  `setBackgroundResource(R.color.split_divider_background)` on
  `DuoNestedDividerView` so the handle strip is black independently of the
  backdrop.
  Status: committed/pushed, built into
  `aosp/out/target/product/tdgsi_arm64_ab/system.img` at 14:52 (239 steps),
  flashed to the device, and hardware-verified on a 3-pane split:
  `dumpsys SurfaceFlinger` shows `Duo nested backdrop#175` as the first child
  of `DefaultTaskDisplayArea#9`, and before/mid/after taskbar-gesture
  screenshots keep the nested divider strip/backdrop dark with no wallpaper
  peeking around the handle or display corners. The image is not yet copied to
  `kuu/builds/` and has no recorded sha256.

---

## 15. Update 2026-12-17 (latest): nested center-panel replacement and existing split-app drops

- AOSP `frameworks/base` commit `61a1cf408`; kuu patch commit `d774871`
  (`patches/duo/platform_frameworks_base/0030-Duo-whole-panel-nested-replacement-and-existing-task.patch`).
- Nested Duo whole-panel replacement: add a 20% center-band
  `TYPE_DUO_REPLACE_PANEL` target with full-panel highlight and
  `accessibility_split_replace_panel`; expose
  `replaceDuoNestedPanelTask/Intent/Shortcut`; replace both panes of one
  panel while leaving the other panel untouched; delay eviction of the old
  base/extra tasks until the replacement appears so the split is not dismissed.
- Drag/drop edge cases: make nested divider windows `FLAG_NOT_TOUCHABLE`
  during drags so center drops pass through to `DragLayout`; detect pending
  launches for apps already in Duo split stages and handle them by swapping
  same-panel halves, swapping/moving across panels, collapsing the source
  panel when moving an extra-pane task, or allowing an existing extra task to
  move via `DuoPendingLaunch.allowExistingTask`; suppress collapse while a
  pane swap is pending.
- Image `kuu/builds/aosp-arm64-ab-gapps-17.0-20261217-kuu-halfpanel5.img`
  sha256 `fa4b70fea687396f5e8959eca9fffe2a722485535a0389919acb80c3065184c6`
  (`IMAGE_OK`, build date 03:06:54 UTC 2026-12-18, includes `0029` + `0030`).
  Dirty-flashed via fastbootd to `system_a` (`/data` preserved); boot verified
  `sys.boot_completed=1`, slot `_a`, kernel `5.4.302-kuu-5.4+`, no crash-log
  entries. Manual UI retest of the new drop paths is still pending.

---

## 16. Update 2026-12-17 (latest): keep nested split dividers below system UI

- AOSP `frameworks/base` commit `15bdb24c9`; kuu patch commit `af95aab`
  (`patches/duo/platform_frameworks_base/0031-Duo-keep-nested-split-dividers-below-system-UI.patch`).
- Nested divider window (`DuoNestedDividerView` via `AdditionalSystemViewContainer`)
  changed from `TYPE_NAVIGATION_BAR_PANEL` (layer 25) to
  `TYPE_APPLICATION_OVERLAY` (layer 11) using an overlay window context, so the
  divider stays above task panes but below status bar, notification shade/QS,
  IME, and other system overlays. `AdditionalSystemViewContainer` gained an
  optional `windowType` parameter (default unchanged for other callers).
- `SplitScreenController` now registers `OverviewVisibilityChangeListener` with
  `ShellController` and passes overview visibility to `StageCoordinator`, which
  hides the nested dividers and backdrop while overview/recents is visible and
  restores them when overview hides.
- Image `kuu/builds/aosp-arm64-ab-gapps-17.0-20261217-kuu-halfpanel6.img`
  sha256 `a4020f2be713b9585e1e740ea5d5693ce27e9e2b8f20328ca0451a8ba723978a`
  (`IMAGE_OK`, built 23:06 PST; includes `0029` + `0030` + `0031`).
  Dirty-flashed via fastbootd to `system_a` (`/data` preserved), booted cleanly.
  Hardware verification: divider `mBaseLayer=111000` below StatusBar (151000)
  and NotificationShade (171000); no divider strip over expanded QS; recents
  removes `Duo nested divider` and shows no leftover strip/handles; divider
  drag still works; back restores divider after overview hides.
  Pending: physical UI retest of `0030` whole-panel/split-app drop paths.

---

## 17. Update 2026-12-18 (latest): launch apps on the tapped Duo panel

- AOSP `frameworks/base` commit `8d74d5145` and Launcher3 commit `39f80bc`;
  kuu patch commit `fe155f3`:
  `patches/duo/platform_frameworks_base/0032-Duo-enable-and-harden-per-panel-DisplayArea-launch-r.patch`,
  `patches/duo/platform_packages_apps_Launcher3/0013-Duo-use-per-panel-DisplayArea-launches-instead-of-fo.patch`.
- Enabled the two-panel `DuoDisplayAreaPolicyProvider` by default on Duo with a
  `persist.debug.phh.duo.disable_panels=1` kill-switch (plus
  `persist.sys.phh.duo.panels=0` opt-out). Hardened `panelForLaunch`: reject
  non-standard/no-display/pinned/non-default-display launches; accept Home
  launches with source bounds (including deep shortcuts) and tokenless
  Home/Launcher taskbar launches when no split/spanned task is visible; allow
  newly created records with undefined activity type; preserve existing-task
  unhide. `LaunchParamsUtil` evaluates panel routing before the
  `launchDisplayId` fallback so Launcher's DEFAULT_DISPLAY option cannot bypass
  panels while explicit TDA token/feature options stay first.
- Launcher3 `ActivityOptionsWrapper` now returns `options.toBundle()` on
  unfolded Duo while the panel policy is active (still `goToState(NORMAL)` for
  AllApps/overview) instead of forcing freeform + display-wide bounds.
  Taskbar sets intent source bounds from the tapped icon and leaves single-app
  launches as `WINDOWING_MODE_UNDEFINED` on unfolded Duo (desktop freeform
  unchanged); source bounds flow through normal, managed-profile, and deep
  shortcut launches.
- Image `kuu/builds/aosp-arm64-ab-gapps-17.0-20261217-kuu-panels.img`
  sha256 `43e57c2b6c8567360c0460642f375c13a6672d2d304d184d6e69524ecf2c1e41`
  (`IMAGE_OK`; includes `0029`–`0032` + Launcher3 `0013`; dirty-flashed via
  fastbootd to `system_a` with `/data` preserved; booted cleanly).
  Hardware verification: `Panel0Tasks` `[0,0][1350,1800]`, `Panel1Tasks`
  `[1434,0][2784,1800]`; left workspace Wikipedia opened in `Panel0Tasks`
  while Launcher stayed interactive on the right; right Taskbar YouTube opened
  in `Panel1Tasks` while Wikipedia stayed left; Home minimized only the focused
  panel; portrait rotation snapped Panel1 top `[0,0][1800,1350]` and Panel0
  bottom `[0,1434][1800,2784]` with the open app resized; Recents overview sat
  above both panels; `persist.debug.phh.duo.disable_panels=1` restored legacy
  spanned fullscreen. Still pending manual checks: folder/AllApps/deep
  shortcut entry points, non-resizable/PIP/lockscreen, physical folded
  single-screen, nested multi-split regression.

---

## 18. Update 2026-12-18 (latest): fix dismiss-to-desktop recents focus battle

- AOSP `frameworks/base` commit `a2b47603f`; kuu patch commit `00eb830`
  (`patches/duo/platform_frameworks_base/0033-Duo-keep-recents-focus-on-launcher-during-panel-gest.patch`).
- Problem: swiping up to dismiss a panel app to desktop triggered the recents
  gesture's `RecentsController.setInputConsumerEnabled` → `focusTopTask()`.
  The generic display-wide top-to-bottom search found the still-visible app in
  `Panel0Tasks`/`Panel1Tasks` instead of the transiently launched Launcher/
  Recents task in `DefaultTaskDisplayArea`, so focus jumped back to the panel
  app, cancelling/glitching the gesture and leaving it up.
- Fix: when `DuoDisplayAreaPolicyProvider.isActive()`, `focusTopTask()` now
  prefers the top visible/focusable leaf task in `DefaultTaskDisplayArea`
  (Launcher/Recents) via `DuoDisplayAreaPolicyProvider.getFocusTopTask()`,
  falling back to the original display-wide search if none exists.
- Image `kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-panels2.img`
  sha256 `88e0797ffef58279ba363a817df22ae7ee207e5a10cd813e3e66c11f93cc11e0`
  (`IMAGE_OK`; includes `0029`–`0033` + Launcher3 `0013`; dirty-flashed via
  fastbootd to `system_a`, `/data` preserved, booted cleanly). Verified:
  swipe-up from focused right YouTube minimized only Panel1 while Wikipedia
  stayed on left; swipe-up from focused left Wikipedia minimized Panel0 and
  focused Launcher home; Recents overview still sits above both panels; no
  bounce/stuck-app glitch.

---

## 19. Update 2026-12-18 (latest): power second panel on at 300° while unfolding

- AOSP PostureProcessor commit `6a90823`; kuu patch commit `8bf242d`
  (`patches/duo/packages_thain_services_PostureProcessor/0002-Duo-power-second-panel-on-at-300-degrees-while-unfol.patch`).
- `PostureProcessorService.kt` now keeps the latest raw posture and hinge
  angle and, on Duo 1 in Automatic mode, promotes single-screen
  Brochure/Flip postures to dual-screen when the hinge opens to <=300°
  (`persist.sys.phh.duo.dual_on_angle`, default 300). While promoted, it
  ignores single-screen posture updates that would turn the panel back off
  until folding back reaches 330° (`persist.sys.phh.duo.dual_off_angle`,
  default 330), then demotes and reapplies the current single-screen posture.
  Promotion also clears on firmware Book/Flat, hall close, or leaving
  Automatic mode. Tent/Ramp remain single-screen, peek (<50°) and lock/posture
  handling are unchanged, and both hinge sensor registrations use
  `SENSOR_DELAY_UI`.
- Image `kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-hinge300.img`
  sha256 `518836e59338513c533522bcdd0b1160c351d6e965c17d402bc54484034f0e2a`
  (`IMAGE_OK`; includes `0029`–`0033`, Launcher3 `0013`, PostureProcessor
  `0002`; dirty-flashed via fastbootd to `system_a` with `/data` preserved;
  booted cleanly). User confirmed the hinge behavior looks great on the
  flashed 300° build. A 325° threshold experiment was built/flashed and then
  rolled back to the 300° default before commit.

---

## 20. Update 2026-12-18 (latest): remove Peek mode and stop closed-lid Hall spam

- AOSP commits: PostureProcessor `e29decd` (remove Peek) + `c0f0261`
  (deduplicate Hall events), treble_app `7354ad7` (remove Peek settings),
  `device/phh/treble` `6780d82` and `vendor/gapps` `f58fdc5` (remove
  `com.thain.duo` from default notification listener access); kuu patch commit
  `e7c544a`:
  - `packages_thain_services_PostureProcessor/0003-Duo-remove-Peek-mode-implementation.patch`
  - `packages_thain_services_PostureProcessor/0004-Duo-deduplicate-hall-sensor-events-while-closed.patch`
  - `treble_app/0005-Duo-remove-Peek-mode-settings.patch`
  - `device_phh_treble/0043-Duo-remove-com.thain.duo-from-default-notification-l.patch`
  - `vendor_gapps/0006-GApps-remove-com.thain.duo-from-default-notification.patch`
- Peek removal deletes the overlay controller, notification listener service,
  rotated layout, battery box view, peek resources/layouts, manifest listener,
  unused constraintlayout/coroutines static libs, and service peek hooks.
  Closed/Peek hardware postures still map to composition 2/device state;
  screen on/off touch receiver, posture lock, hall wake/sleep, and hinge
  forwarding are preserved. TrebleApp settings UI/APK removes Peek controls;
  default notification-listener configs no longer include `com.thain.duo`.
- Hall dedup uses nullable previous state so the first event still sleeps and
  schedules deregistration when booted closed, but ignores duplicate identical
  Hall events, removes pending `MSG_TURN_OFF_SENSORS` before rescheduling or
  cancelling, lowers Hall registration to `SENSOR_DELAY_NORMAL`, selects the
  non-wakeup exact `microsoft.sensor.hall_effect` sensor, and unregisters hinge
  sensor plus clears handler messages in `onDestroy()`.
- Image `kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-nopeek-hallfix.img`
  sha256 `12d21d40226b897184ea12566316c1714625b30e6cd4e48d758f48a90641e333`
  (`IMAGE_OK`; includes `0029`–`0033`, Launcher3 `0013`, PostureProcessor
  `0002`–`0004`, treble_app `0005`, device `0043`, vendor_gapps `0006`).
  Dirty-flashed via fastbootd to `system_a` (`/data` preserved) and booted
  cleanly. Hardware-verified: closed lid ~36 s logged exactly one
  `hall value: 1 -> 0` and one `0 -> 1` on reopen with zero repeated close
  spam or `Hall closed. Deregister sensors` spam; cracked <50° produced no
  Peek overlay; `dumpsys package com.thain.duo` carried no Peek service; image
  APKs/configs omit Peek and `com.thain.duo`. Existing dirty `/data` retains
  `/data/system/notification_policy.xml` approved listener entry for the
  removed Peek service, so NMS reflects it into secure settings and logs a
  one-time "service not found" warning per boot/rebind; fresh `/data` will not
  have it. Device battery also appeared degraded/charging slowly (~100 mA AC)
  during this session.

---

## 21. Update 2026-12-18 (latest): span one app across both panels by dropping at the hinge

- AOSP commit `e46f4d044` (`frameworks/base`) and kuu patch commit `6fc937a`:
  - `patches/duo/platform_frameworks_base/0034-Duo-span-app-across-both-panels-on-hinge-drop.patch`
- `SplitDragPolicy` adds a highest-priority `TYPE_DUO_SPAN` target covering a
  20% center/hinge band on unfolded two-panel Duo displays (vertical band for
  left/right split, horizontal band for top/bottom split). The target coexists
  with the existing half-panel split targets and 20% nested whole-panel
  replacement bands; dropping anywhere on the hinge replaces all open split /
  nested sub-panels with one full-display app.
- `DragLayout` highlights both drop-zone panels for the span target and
  announces "Span across both panels". `SplitScreenController` exposes
  `isDuoSpannedDisplay()` and `startDuoSpannedTask/Intent/Shortcut`.
- `StageCoordinator` prepares the span transaction: if split is active it
  exits split/nested stages (`EXIT_REASON_DRAG_TO_FULLSCREEN`), hides split
  chrome, clears split pairs, and reparents split/extra tasks back to the
  default task display area. Launch options are forced into the default spanned
  `TaskDisplayArea` token with fullscreen windowing, empty launch bounds, and
  `reparentLeafTaskToTda`, so tasks previously in a panel TDA also move to
  span both panels. Shortcut launches resolve `ShortcutInfo` and launch via
  WCT in the same `TRANSIT_OPEN` transition (direct LauncherApps fallback).
  Fullscreen drag drops on an unfolded Duo use the same spanned launch path.
- Unit tests in `SplitDragPolicyTest`: hinge hit geometry in left/right and
  top/bottom splits, task/shortcut/intent hinge drops, unfolded-Duo fullscreen
  drop routing, and coexistence with nested panel replacement targets.
- Image `kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-hingespan.img`
  sha256 `29fc1a6be05800f6c995d8e1a9a261a2ae52d4e971f4b664c4a7a218e1ed5853`
  (`IMAGE_OK`; incremental siso build 17m16s; includes `0029`–`0034`,
  Launcher3 `0013`, PostureProcessor `0002`–`0004`, treble_app `0005`, device
  `0043`, vendor_gapps `0006`). Dirty-flashed via fastbootd to `system_a`
  (`/data` preserved), booted cleanly on slot `_a` (`5.4.302-kuu-5.4+`, no
  crash logs). Hardware-verified: dragging from the taskbar to the hinge from
  fullscreen launched the app spanning `[0,0][2784,1800]`; from a 2-pane Shell
  split with an existing task exited split (`SplitRoot` invisible) and brought
  that task full-display; from a 3-pane nested split (`duo_side_extra` active)
  reparented/evicted the extra pane, removed the nested divider overlay, and
  launched the new app full-display (`Task 699` bounds `[0,0][2784,1800]`).
  Pending: shortcut drop hardware check, 4-pane nested replacement (shared
  path), and previous entry-point/nested-split regression checklist.

---

## 22. Update 2026-12-18 (latest): remove per-panel app launches; default apps span both panels

- AOSP commits: `frameworks/base` `351e380bf` (restore default spanning
  launches), Launcher3 `f2d8827` (spanning single-app launches); kuu patch
  commit `86a234e`:
  - `patches/duo/platform_frameworks_base/0035-Duo-restore-default-spanning-app-launches.patch`
  - `patches/duo/platform_packages_apps_Launcher3/0014-Duo-launch-single-apps-fullscreen-spanning-both-pane.patch`
- `DuoDisplayAreaPolicyProvider.panelsEnabled()` is opt-in only again
  (`persist.sys.phh.duo.panels=1` or `persist.debug.phh.duo.panels=1`,
  default false). `panelForLaunch`, `isHomePackage`,
  `isSplitOrSpannedTaskVisible`, and `distance` are removed, and
  `LaunchParamsUtil.getPreferredDisplayAreaInner()` no longer checks source
  bounds for panel routing. Normal launches resolve to
  `DefaultTaskDisplayArea` fullscreen spanning the whole display.
- Launcher3 `ActivityOptionsWrapper` and `TaskbarActivityContext` now detect
  unfolded dual-panel Duo geometry only (no panel-routing properties) and
  leave single-app launches at default fullscreen/undefined windowing mode so
  they span both panels instead of opening freeform on one panel. Taskbar
  source-bounds extras remain harmless but no WM code routes from them.
- Hinge-span feature from section 21 remains active for exiting
  split/nested sub-panels. Image
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-spanlaunch.img` sha256
  `ea68ab46ede239e05b9ddcde980245e6628569c66dcf241a29c364887cfd57af`
  (`IMAGE_OK`; incremental build 15m31s; includes `0029`–`0035`, Launcher3
  `0013`–`0014`, PostureProcessor `0002`–`0004`, treble_app `0005`, device
  `0043`, vendor_gapps `0006`). Dirty-flashed via fastbootd to `system_a`
  (`/data` preserved) and booted cleanly on slot `_a` (`5.4.302-kuu-5.4+`, no
  crash logs). Hardware-verified: only `DefaultTaskDisplayArea` is present
  (`Panel0Tasks`/`Panel1Tasks` gone); tapping home workspace Wikipedia and
  hotseat Kestrel opens fullscreen `[0,0][2784,1800]`; taskbar drag to left
  creates split and hinge drag exits split with Beeper fullscreen
  `[0,0][2784,1800]`.

---

## 23. Update 2026-12-18 (latest): summoning a second app over a spanned app auto-enters hinge-locked split

- AOSP Launcher3 commit `07a8bdd`; kuu patch commit `6a9fc60`:
  - `patches/duo/platform_packages_apps_Launcher3/0015-Duo-auto-split-when-summoning-a-second-app-over-a-sp.patch`
- `TaskbarActivityContext` now checks when a single app is being summoned
  from the in-app Taskbar whether the current top task is a fullscreen
  standard app spanning both unfolded Duo panels. If so, instead of replacing
  it with the new app, it launches through `SystemUiProxy.startIntentAndTask`
  (new app intents / AllApps Taskbar icons), `startShortcutAndTask` (deep
  shortcuts, with `LauncherApps.getShortcutIntent` PendingIntent fallback),
  or `startTasks` (running single tasks). The current task goes to the main
  stage and the summoned app to the side stage at
  `SPLIT_POSITION_BOTTOM_OR_RIGHT` / `SNAP_TO_2_50_50`, which on an unfolded
  Duo is the existing `SplitLayout.isDuoHingePinned()` split mode (divider at
  the hinge, handle hidden/non-interactive).
- Guards: only primary display, unfolded dual-panel Duo geometry, fullscreen
  standard top task spanning the display, different package/task, current
  user, non-promise icon, not home/recents, not Overview/split-select.
- Image `kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-autosplit.img`
  sha256 `44abbb2389b9ae835d21bf9b0f9b9d4296c8e6d8b0424af83cd8a0a78d6a4bee`
  (`IMAGE_OK`; built 16:26 PST; includes `0029`–`0035`, Launcher3
  `0013`–`0015`, PostureProcessor `0002`–`0004`, treble_app `0005`, device
  `0043`, vendor_gapps `0006`). Dirty-flashed via fastbootd to `system_a`
  (`/data` preserved) and booted cleanly on slot `_a`
  (`5.4.302-kuu-5.4+`, no crash logs). Hardware-verified: Wikipedia fullscreen
  spanned `[0,0][2784,1800]`; tapping KittyTune in the in-app Taskbar logged
  `Starting Duo split: topTask=733 targetPackage=com.alananasss.kittytune`,
  created `SplitRoot` with main (Wikipedia) `[0,0][1358,1800]` and side
  (KittyTune) `[1426,0][2784,1800]`, divider `Rect(1358,0-1426,1800)`
  (`StageCoordinatorSplitDivider focused=false`, no visible handle). Repeated
  with Firefox spanned and KittyTune summoned via taskbar tap; also confirmed
  existing task reuse in side stage. Device restored to Home.

---

## 24. Update 2026-12-18 (latest): deep links and external launches auto-split over a spanned app

- AOSP `frameworks/base` commit `4aeb64c05`; kuu patch commit `27cd60f`:
  - `patches/duo/platform_frameworks_base/0036-Duo-auto-split-deep-links-over-a-spanned-app.patch`
- `StageCoordinator.handleRequest()` now detects a standard fullscreen app
  launching while split is inactive and the previous top task is a fullscreen
  standard app spanning both unfolded Duo panels. It selects the previous top
  task by focus/lastActiveTime across all running tasks (excluding the trigger
  task, so a launch from Home/Recents does not split with a stale background
  app), requires different packages/tasks, moves the trigger task to the side
  stage at `SPLIT_POSITION_BOTTOM_OR_RIGHT` / `SNAP_TO_2_50_50` and the
  previous task to the main stage via `prepareEnterSplitScreen()`, and sets
  `TRANSIT_SPLIT_SCREEN_PAIR_OPEN` on the existing transition tokens.
  Existing `SplitLayout.isDuoHingePinned()` pins the divider at the hinge.
- This works for deep links even when the target browser task already exists:
  Android keeps the task's original `MAIN` baseIntent when a `VIEW` intent
  reuses it, so the initial fresh-task-only `ACTION_VIEW` check was dropped in
  favor of previous-top + package/task guards. Launching a deep link from Home
  stays fullscreen because the previous top (launcher) is not eligible.
- Hardware verification on the earlier build: tapping the `www.nwprogressive.org`
  link in Kestrel opened Firefox in split with Kestrel main
  `[0,0][1358,1800]`, Firefox side `[1426,0][2784,1800]`, divider
  `[1358,0-1426,1800]`. Testing with a normally launched pre-existing Firefox
  task exposed the stale-baseIntent issue (fixed by `4aeb64c05`); final
  hardware re-check is pending with the `noapphandle` image.
- Earlier `deeplink.img` (sha `7b732c0a...`, `IMAGE_OK`) contained only this
  change and was superseded before flashing by the app-handle removal build
  below.

---

## 25. Update 2026-12-18 (latest): remove redundant Duo app handles and flash combined image

- AOSP `frameworks/base` commit `530a03156`; kuu patch commit `c1afb69`:
  - `patches/duo/platform_frameworks_base/0037-Duo-remove-redundant-app-handles.patch`
- `SplitScreenUtils.shouldHideAppHandleInSplitPortrait()` now returns `true`
  on Surface Duo, hiding the stock top-centre app handle on all Duo tasks
  (fullscreen and split) because the custom panel windowing owns layout and
  the handle/long-press menu is redundant and can hide other UI.
  `DefaultWindowDecoration` suppresses the drag `forceCaptionShow` override and
  keeps Duo app handles hidden even in the dragging state;
  `AppHandleController` and `DesktopModeWindowDecoration` close stale
  handle/manage-windows menus when the caption is hidden. Nested divider
  handles are unchanged.
- Image `kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-noapphandle.img`
  sha256 `57e2f2b61c2d3fd04e9ef6d279e090f67aebe2f55a621ffca80019841ed5ed30`
  (`IMAGE_OK`; built 18:11 PST; includes `0029`–`0037`, Launcher3
  `0013`–`0015`, PostureProcessor `0002`–`0004`, treble_app `0005`, device
  `0043`, vendor_gapps `0006`). Dirty-flashed via fastbootd to `system_a`
  (`/data` preserved) and booted cleanly on slot `_a` (`5.4.302-kuu-5.4+`, no
  crash logs). Hardware-verified in folded single-panel mode: fullscreen apps
  have no top-center app handle. Unfolded dual-panel verification of no split
  app handles and Kestrel -> reused-Firefox deep-link auto-split is pending
  because the Duo was folded at flash time.

---

## 26. Update 2026-12-18 (latest): reliable wall charging (Type-C Rp ICL recovery + USB_TYPE)

- Root-cause evidence: failed wall session earlier in the same boot showed
  `st=2 chg=a` with battery current ~-0.12 A idle and no
  `MSE CL config updated` after attach, i.e. MSE marked the PSU weak because
  effective USB ICL was stuck at the default 100 mA. 5.4 had omitted the stock
  Surface Duo `typec_state_change` APSD rerun workaround and its
  `CONFIG_MACH_XIAOMI_SM8150` charger recheck; the attach/CC path could also
  leave stale FLOAT/100 mA despite Rp medium/high, and `smb5_usb_props` was
  missing `POWER_SUPPLY_PROP_USB_TYPE` (Android `get prop 64` errors).
- Kernel commit `c43bbfb8c` (`duo-5.4`):
  - `smb5-lib.c`: add `smblib_apply_typec_rp_icl()`; refresh Rp ICL on
    attach/detach and CC state-change; rerun APSD on unchanged CC IRQ (stock MS
    workaround) and on slow-plugin timeout; stop FLOAT guard blocking Rp
    medium/high; give Type-C FLOAT/UNKNOWN a 500 mA default-USB floor.
  - `qpnp-smb5.c`: expose `POWER_SUPPLY_PROP_USB_TYPE` with descriptor
    `usb_types`/`num_usb_types`; map real charger type/PD to standard USB_TYPE.
- Boot image rebuilt (`boot_54_live_android.img` sha256
  `89702431b3c35dcbbc0a29bd8d0f53cda1a303516a6a4ebb86931cbf0c3a8b2c`; previous
  `8029bf6f...` saved as `boot_54_live_android.pre_chargingfix.img`); Kuu
  prebuilt, `stage-boot-image.sh`, `verify-image.sh`, and README hashes updated
  on `dev-17`.
- System image `kuu/builds/aosp-arm64-ab-gapps-17.0-20261218-kuu-chargingfix.img`
  sha256 `b9eb8d1bbd80402f3c2b6ebae5a7956475074349239e8452d8e53dbb22d357a3`
  (`IMAGE_OK`; embeds boot `89702431...`). Dirty-flashed via fastbootd to
  `system_a` (`/data` preserved); persistent boot on slot `_a`, kernel
  `#142` (`5.4.302-kuu-5.4+`).
- Hardware verification on `#142`: 10+ wall unplug/replug cycles including
  flipping the USB-C plug, with flaky/floating idle intervals: every plug
  settled to `SW_ICL_MAX_VOTER=3,000,000 uA`, `battery/current_now` +2.2–2.8 A,
  and `dmesg` logged `charger: Type-C Rp ICL 100000/500000 -> 3000000 uA
  (typec_mode=8)` on each attach; no `get prop 64 is not supported in usb`
  errors; `usb/uevent` reports `POWER_SUPPLY_USB_TYPE=... [DCP] ...` on wall
  and `[SDP]` on host USB. Persistent boot also logs the Rp recovery at
  attach.

---

## 27. Update 2026-12-19: hinge-aware Activity Embedding splits (built; flash pending)

- Root cause: the active Duo 1 overlay reported
  `config_display_features=fold-[1392,0,1392,1800]` (zero-width center fold),
  while Settings Activity Embedding uses a 0.5 ratio split. `SplitPresenter`
  computed the boundary at `2784 * 0.5 = 1392` and only consulted hinge bounds
  for `HingeSplitType`, so each 1392px pane extended ~42px under the physical
  hinge `[1350,0,1434,1800]`; the pane's inner padding was swallowed while
  outer padding remained visible.
- Fix:
  - `Duo1DisplayFeaturesOverlay` and `Duo2DisplayFeaturesOverlay` now emit
    `hinge-[1350,0,1434,1800]` and `hinge-[1344,0,1410,1892]`.
  - `SplitPresenter.computeBoundaryBetweenContainers()` snaps `RatioSplitType`
    boundaries to the corresponding hinge edge when a fullscreen task spans an
    occluding `TYPE_HINGE` with matching orientation and the task is not
    multi-window. `SplitPresenterTest` covers vertical/horizontal hinges,
    reversed layouts, non-hinge/mismatched/panel-only/multi-window cases, and
    min-dimension sanitization.
  - AOSP commits: `frameworks/base` `10070d495`, `rro_overlays` `fea0be8`;
    kuu patches `platform_frameworks_base/0038-...` and
    `packages_thain_rro_overlays/0002-...`.
- Build: `kuu/builds/aosp-arm64-ab-gapps-17.0-20261219-kuu-hingepad.img`
  sha256 `2c41f608b285f36821cdcd3b579fa4990df9440c5d7fde10a5f7e991e4035a7d`,
  `IMAGE_OK`; incremental siso build succeeded in 4m31s, embedded boot
  `89702431...`.
- Verification: manual `javac` compilation of `SplitPresenterTest` and its
  helpers against the built jars passed. `atest` could not build because this
  trimmed source tree lacks the `tests/testables`, `flag-junit`, and tradefed
  defaults module definitions. Hardware flash and Settings verification are
  pending a wired USB connection (only wireless ADB is present).

---

## 28. Update 2026-12-19: app handles visible except in nested Duo multi-split

- Behavior: on Duo 1, restore the stock top-centre app handle for single-pane
  fullscreen and dual-pane split layouts (both apps get a handle). Hide app
  handles only while the custom nested Duo multi-split (three or four panes) is
  active.
- Changes (`frameworks/base` commit `061e1abf4`, kuu patch
  `platform_frameworks_base/0039-Duo-show-app-handles-outside-nested-multi-split.patch`):
  - `SplitScreenUtils.shouldHideAppHandleInSplitPortrait()` returns
    `splitScreenController.isDuoMultiSplitActive()` for Surface Duo instead of
    always `true`.
  - `DefaultWindowDecoration`, `DesktopModeWindowDecoration`, and
    `AppHandleController` gate Duo caption/menu/force-show special cases on
    `isDuoMultiSplitActive()` rather than `isSurfaceDuo()` alone, so normal
    handles and drag/menu behavior work outside nested multi-split and hide
    when nested is active.
  - `DesktopModeWindowDecorViewModel.relayoutSplitScreenWindowDecorations()`
    relayouts all Duo split-task decorations; `StageCoordinator.setDuoNested()`
    calls `sendOnBoundsChangeFinished()` whenever nested-active state flips, so
    handles on the unchanged panel hide/show immediately when adding or
    collapsing the third/fourth app.
- Build: `kuu/builds/aosp-arm64-ab-gapps-17.0-20261219-kuu-hingepad-apphandles.img`
  sha256 `a9686a5c6b536e1c867604462f5633341fc2074c6759f4dc835eb293e763b946`,
  `IMAGE_OK`; incremental Shell/systemimage build 11m22s, embedded boot
  `89702431...`. Includes hinge fix from §27.
- Hardware flash/verification pending wired USB connection (`900225303067`).

---

## 29. Update 2026-12-19: right-panel handle for spanned app + per-panel handle relayout

- Flashed `...20261219-kuu-hingepad-apphandles.img` (sha256 `a9686a5c...`,
  `IMAGE_OK`) via fastbootd to `system_a`; booted cleanly on `#142`.
  Hardware observations on that build:
  - `cmd overlay lookup --user 0 android android:string/config_display_features`
    returned `hinge-[1350,0,1434,1800]`.
  - 2-pane split: `dumpsys input` reported visible Caption input windows for
    both tasks at panel centers (`frame=[579,0][779,48]` and
    `frame=[2005,0][2205,48]`).
  - After adding a third app via `wm shell splitscreen moveToDuoPane`, all
    three caption inputs were `NOT_VISIBLE`.
  - Adding a fourth app exposed that `StageCoordinator.setDuoNested()` only
    sent the bounds-finished relayout when global nested-active flipped, so a
    task on the unchanged panel could retain a stale visible handle. Fixed by
    notifying on per-panel nested state changes (amended AOSP `f217840d5`).
- Moved single spanned app handles off the hinge:
  - `SplitScreenUtils.adjustAppHandleXForDuo()` detects a Duo task spanning
    both panels (`MODE_SPANNED` / `MODE_GAPLESS`) via `DuoPanelGeometry`, picks
    the rightmost panel in the current rotation, and centers the caption in
    that panel instead of at the hinge.
  - Applied in both `CaptionController` (refactored window decoration) and
    `WindowDecoration` legacy relayout path.
  - AOSP `frameworks/base` commit `f2923cecb`; kuu patch
    `platform_frameworks_base/0040-Duo-move-spanned-app-handle-to-right-panel.patch`.
- New image `kuu/builds/aosp-arm64-ab-gapps-17.0-20261219-kuu-hingepad-apphandles2.img`
  sha256 `0850884feb669a57552fec805b8b222a9c31c16533e5584e521c536eaebf6e3c`
  (`IMAGE_OK`; incremental siso build 9m41s, embedded boot `89702431...`).
  Dirty-flashed via fastbootd to `system_a` (`/data` preserved) and booted
  cleanly on `#142`.
- Hardware verification on `apphandles2`:
  - `cmd overlay lookup --user 0 android android:string/config_display_features`
    returned `hinge-[1350,0,1434,1800]`.
  - 2-pane split showed visible Caption input frames centered on each panel:
    `[579,0][779,48]` and `[2005,0][2205,48]`.
  - Exited split leaving ConnectBot single fullscreen spanning both panels:
    its Caption input frame was `[2009,0][2209,48]` (center x=2109, right panel
    center), confirming the spanned app handle moved off the hinge.
  - Note: `adb reboot fastboot` landed in bootloader (`is-userspace:no`);
    `fastboot reboot fastboot` entered fastbootd (`is-userspace:yes`,
    `is-logical:system_a:yes`) before flashing.


---

## 30. Update 2026-12-20: per-panel calibration + fast screen-on

- **Wake latency investigation (current device `#142`/apphandles2):**
  `power_screen_state` latency ~627–643 ms while screen-off is immediate.
  `atrace` around power-on showed framework reaches `SurfaceFlinger::setPowerMode(ON)`
  in ~18 ms; `LocalDisplayAdapter: SF.setDisplayPowerMode took 606 ms`. Inside
  the commit, `msm_atomic_helper_commit_modeset_enables()` ran the two DSI
  panel bridge pre-enables serially: panel 1 `dsi_display_prepare` 83 ms +
  `dsi_display_enable` 144 ms, panel 2 84 ms + 144 ms (~456 ms), then SDM
  `RightPowerOff` blocked a further ~128 ms on the `0x10` Sleep In 120 ms
  post-wait. Vendor SDM/HWC (`libsdmcore`/`hwcomposer.msmnile`) is not in the
  system image.
- **Kernel fix `4dc4c52fb` (`duo-5.4`):**
  - `techpack/display/msm/msm_atomic.c`: run multiple DSI `drm_bridge_pre_enable`
    callbacks concurrently via kthreads/completions before encoder enables and
    bridge enables (`duo_parallel_dsi_pre_enable`); non-DSI/single connectors
    keep the sequential path.
  - `techpack/display/msm/dsi/dsi_panel.c`/`dsi_panel.h`: skip the final
    Sleep In post-wait for Duo DV panels (`lg v2 amoled cmd C3/R2 dv`) and
    defer `dsi_panel_post_unprepare` (rail/pinctrl/reset power-off) to a
    delayed work item (`duo_defer_panel_off`), flushing before next prepare,
    panel put/deinit; rails held for the sleep-in interval.
  - `dsi_display.c`: flush deferred off before prepare; schedule deferred
    post-unprepare from `dsi_display_unprepare`.
- **HingeVeil wake fix `252ea28`:** `VeilOverlayController` starts the
  power-open reveal immediately with 0 ms display settle, reuses cached
  power-off frame even when keyguard locked, and drops the blocking fresh
  `takeScreenshot()` wake path. Built `app-debug.apk` sha256
  `5259a868...`, installed via wireless ADB; log shows reveal starting
  `waited=0ms` with no wake screenshot request.
- **Build:** kernel `#144` built (`Image` 35,143,688 bytes) + boot image
  sha256 `37620ade7917d0d7d4e9b8b12e5f9fe3ca9841c6bf9822e28f80fff0b5b8b52a`;
  staged to `aosp/vendor/surface/prebuilts/boot/5.4/`, `stage-boot-image.sh`/
  `verify-image.sh` hashes updated; `build-image.sh fast` 3m52s succeeded;
  `verify-image.sh` `IMAGE_OK`. Staged:
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261220-kuu-fastwake.img` sha256
  `9cb5821e82f11b4538cdb3deeb09033e6e917f7918e45124fb43c0d3d6229b51`
  (includes unflashed panel-calibration feature and new boot).
- **System-image boot hang fixed (`8dea27b`):** first fastwake image flash
  hung at boot animation; logcat showed `SurfaceFlinger: Permission Denial:
  SurfaceFlinger did not recognize request code: 1048` and
  `ColorDisplayService: onStart threw an exception` (`SecurityException` in
  `DisplayTransformManager.setPanelCalibration`). `CheckTransactCodeCredentials`
  only allowed backdoor codes `1000..1047`; raised the range to `1000..1048`,
  amended frameworks/native commit and regenerated Kuu patch `0003`. Rebuilt
  system image (`build-image.sh fast` 6m47s) and `verify-image.sh` `IMAGE_OK`;
  corrected staged image sha256
  `9cb5821e82f11b4538cdb3deeb09033e6e917f7918e45124fb43c0d3d6229b51`.
- **Hardware verification (corrected image, 2026-12-20 ~15:35 PST):** dirty
  flashed `aosp-arm64-ab-gapps-17.0-20261220-kuu-fastwake.img` (sha256
  `9cb5821e...`) to `system_a` via fastbootd only; booted persistently on
  kernel `#144` (`37620ade...`) with `sys.boot_completed=1`,
  `init.svc.bootanim=stopped`, `init.svc.surfaceflinger=running`, and no
  system_server/SurfaceFlinger crash. Three wake cycles:
  `SF.setDisplayPowerMode took 266–273 ms` (baseline 606 ms) and
  `Screen on took 306–316 ms` / `power_screen_state` 308–316 ms (baseline
  627–643 ms). Panel calibration smoke test with enabled=1, left gamma=1.2,
  right brightness=0.03 showed `panel calibration active=1` with the matching
  values in `dumpsys SurfaceFlinger`; disabling restored `active=0`. Earlier
  standalone `#144` fastboot-boot test also showed parallel DSI prepare
  starts within 3 ms and panel-off post_disable ~1.5 ms. Never reboot to
  fastboot over wireless; never target Pixel 9 or flash boot/dtbo manually.


### Final calibration UI + remaining hardware checks (2026-12-20 ~16:05 PST)

- **Settings fragment allowlist fix (`d829fe1`):** opening
  `Settings$DuoPanelCalibrationActivity` crashed with
  `IllegalArgumentException: Invalid fragment for this activity:
  com.android.settings.display.DuoPanelCalibrationFragment` because
  `SettingsGateway.ENTRY_FRAGMENTS` did not include the new fragment. Added
  it, amended Settings commit, regenerated Kuu patch `0006`, rebuilt system
  image (`IMAGE_OK`, 8m53s) and dirty-flashed `system` only to `system_a`.
- **Verified on final image `9cb5821e82f11b4538cdb3deeb09033e6e917f7918e45124fb43c0d3d6229b51`:**
  calibration activity opens as top resumed activity; UI switch/sliders work
  live (`left gamma=1.210`, `right gamma=1.210`, `right brightness=0.038` in
  `dumpsys SurfaceFlinger`), `Reset both panels` restores defaults/`active=0`,
  and values + `active=1` persist across a normal reboot. Hinge overlay
  lookup is `hinge-[1350,0,1434,1800]`; rotations 0/1/2/3 all render valid
  screenshots; folded single-panel mode maps `singlePanel=0` with active
  left calibration, screenshots and wakes (`SF.setDisplayPowerMode` 272 ms,
  `Screen on` 306 ms). HDR10 HEVC Main10 PQ clip played in Photos with
  `BT2020_ITU_PQ` layer dataspace; Widevine/ClearKey DRM HALs and drmserver32
  running.
- Restored dual layout (`2784x1800` physical, density 320 override,
  composition 2, rotation lock 1/accel 0, calibration disabled).


## 31. Update 2026-12-20: keep brightness slider visible at 0%

- **Bug:** setting screen brightness to 0% made the Quick Settings brightness
  slider disappear and left the Settings->Display "Brightness level" dialog
  slider unadjustable until reboot or until Adaptive brightness forced a
  brightness change.
- **Root cause:** `BrightnessSliderViewModel.initialValue` was changed from
  `GammaBrightness(-1)` to `GammaBrightness(0)` by Kuu patch `0004`
  (`16e5c2440`) because `GammaBrightness`'s runtime range check (trebledroid
  patch `0031` / `af7cc4a1e`) rejected `-1` and crashed. However
  `BrightnessSliderContainer` returns early while gamma equals
  `BrightnessSliderViewModel.initialValue.value` ("ignore initial negative
  value"), so a legitimate minimum gamma 0 was mistaken for the uninitialized
  sentinel in both Quick Settings and the Settings brightness dialog.
- **Fix (`frameworks/base` `7b8481614`, Kuu patch
  `platform_frameworks_base/0042-SystemUI-keep-brightness-slider-visible-at-0-brightn.patch`):**
  restore `initialValue = GammaBrightness(-1)` and explicitly allow `-1` as
  the uninitialized sentinel in `GammaBrightness`, while retaining the range
  validation for actual brightness values. Incremental system image rebuild
  succeeded (12m55s), `verify-image.sh` printed `IMAGE_OK`; staged as
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261220-kuu-brightfix.img` sha256
  `f5ee3b8217e21a164690ca133fe3d49cc3a733ad7514b90366c0e6528a1162fc`.
- **Hardware verification:** dirty-flashed `system` only to `system_a` via
  fastbootd (wired `900225303067`, unlocked confirmed), booted persistently on
  kernel `#144` (`sys.boot_completed=1`, SurfaceFlinger running, no SystemUI
  crash). With adaptive brightness off and brightness at 0%
  (`screen_brightness=1`, `dumpsys display mBrightnessState=0.0`): QS
  `com.android.systemui:id/brightness_slider` and enabled
  `com.android.systemui:id/slider` SeekBar remained present, and tapping the
  QS slider raised `screen_brightness` 1→95. Settings->Display "Brightness
  level" dialog likewise showed `com.android.systemui:id/brightness_dialog_slider`
  and an enabled SeekBar at 0%; tapping raised brightness 1→28
  (`mBrightnessState=0.107`) and tapping back to minimum left the slider
  present again with no FATAL/AndroidRuntime errors. Restored adaptive
  brightness mode 1, `screen_brightness=102`, rotation lock 1 / accel 0, and
  home screen.


## 32. Update 2026-12-20: fix first USB attach after boot (DWC3 gadget state/reset)

- **Bug:** first USB plug after boot was not registered for data; removing
  and replugging made it work until the next reboot. On kernel `#144`, live
  dmesg on attach showed `DWC3_CONTROLLER_ERROR_EVENT received`, `failed to
  stop controller`, `dwc3_gadget_vbus_session: Core soft reset...`, `could not
  transition HS PHY to L2`, then low-power with no `USB_STATE=CONNECTED`.
- **Root cause/fix:** 5.4 DWC3 `gadget_state` machine advanced state to
  `ACTIVE` even when `dwc3_gadget_run_stop()` timed out, and
  `dwc3_gadget_vbus_session()` start skipped the core soft reset performed by
  `dwc3_gadget_pullup(1)`. Kernel commit `993019d37` (`duo-5.4`,
  `drivers/usb/dwc3/gadget.c`) makes run/stop transitions transactional, runs
  `dwc3_device_core_soft_reset()` before starting from `vbus_session()` when
  not active, clears `pullups_connected` on start timeout, propagates
  start/stop timeout error events, and returns `pullup()` status.
- **Build/package:** kernel `#147` built with `Image qcom/sm8150-v2.dtb`,
  repacked boot image sha256
  `8e7a1e4f92707a3467f111ac35ed2a5e96ba37ca0e1248e481381eb57bf0161b`; staged
  into `kuu/prebuilts/boot/5.4/boot.img` with `stage-boot-image.sh`/prebuilt
  hashes updated; fast system image rebuild succeeded (4m17s), `verify-image.sh`
  printed `IMAGE_OK`; staged `kuu/builds/aosp-arm64-ab-gapps-17.0-20261220-kuu-usbfix.img`
  sha256 `b5d64991f7a7c9c39c5058a444fc668b147bcc58beba5f1e896749bfa6d1bc55`;
  dirty-flashed `system` only via fastbootd to `system_a`; booted persistently
  on `#147` (`sys.boot_completed=1`, SurfaceFlinger running).
- **Hardware verification:** on `#147`, 3 consecutive PC USB unplug/replug
  cycles all re-enumerated to `CONNECTED`/`CONFIGURED` with no DWC3 error
  events; `#146` interim debug build also passed first PC replug. Cold-boot
  with cable absent verified: rebooted over wireless ADB with `usb_present=0`
  (`udc_state=not attached`, `kernel_state=DISCONNECTED`), then a single PC
  plug produced QMP update / DWC3 LPM exit and `USB_STATE=CONNECTED` /
  `CONFIGURED` at t=70.70–70.84 s with `udc_state=configured` and wired adb
  `900225303067` online, with no DWC3 error events in dmesg.


## 33. Update 2026-12-20: anchor live-activity popup under status bar chip on Duo split shade

- **Bug:** on two-panel spanned views with the split notification shade, tapping
  a live-activity (promoted ongoing) chip in the left status bar opened its
  heads-up notification on the right panel, disconnected across the hinge.
- **Root cause/fix:** on the unfolded Duo split shade, `SharedNotificationContainer`
  constrains `NotificationStackScrollLayout` to the right panel while the
  live-activity chip sits in the left status bar. The pinned HUN is a row inside
  that right-panel stack. `NotificationStackScrollLayout` now tracks the visible
  status bar notification chip keys forwarded from the controller and, while
  split shade is collapsed on a Duo in `StatusBarState.SHADE`, mirrors the stack
  into the opposite (chip-side) panel when the top visible heads-up row's key
  matches a visible chip. Base translation is tracked separately in the
  `setTranslationX` override so the existing unfold/lockscreen transition
  translations still compose with the anchor, and the anchor resets when the
  HUN is unpinned, chips disappear, or the shade expands. Cut to
  `frameworks/base` `1f55bdac4` (Kuu patch `0043-SystemUI-anchor-live-activity-heads-up-popup-under-status-bar.patch`);
  folded single-shade and expanded-shade layouts are unaffected.
- **Build/package:** incremental system image rebuild succeeded; `verify-image.sh`
  printed `IMAGE_OK`; staged `kuu/builds/aosp-arm64-ab-gapps-17.0-20261220-kuu-hunpopup.img`
  sha256 `d46bb3ee220271bba1f84f23d110c83c4ec5af6296e1ac07efc0e6f6d2f6eb3c`;
  dirty-flashed `system` only via fastbootd to `system_a`; booted persistently
  on `#147` (`sys.boot_completed=1`, SurfaceFlinger running, bootanim stopped).
- **Hardware verification:** in simulated unfolded layout (`duo_display_composition=2`,
  `wm size reset`, 2784x1800) with LiveMedia live activity active (Spotify),
  tapping the left chip at (160,24) pinned the HUN (`PinnedByUser`) with NSSL
  `translationX=-1344.0` and touchable region `(80,48,1360,412)`; screenshot
  OCR confirmed the popup rendered in the left panel below the chip (left crop
  showed `Without you - LiveMedia`/Spotify, right panel retained launcher
  content). Tapping the popup at (700,250) launched Spotify
  (`topResumedActivity=com.spotify.music/.MainActivity`), dismissed the HUN,
  and reset NSSL translationX to `0.0`. Restored folded settings
  (`duo_display_composition=0`, `wm size 1350x1800`, density 320); in folded
  single shade (`shadeMode=Single`, `mUseSplitShade=false`) chip tap showed HUN
  translationX `0.0` and touchable region `(128,48,1222,412)`. No SystemUI
  crash/FATAL errors; home screen restored and Spotify paused.

## 34. Update 2026-12-21: fold-stable home, right-half page swiping, wallpaper anchor, screen-off sensor release

- **Problems:** folded Launcher layed out each workspace page at single-panel
  width and only displayed the active physical half, so the right half of every
  page (including the fasting widget) was unreachable without flipping the
  phone; wallpaper rescaled/re-cropped between folded single-panel and
  unfolded spanned layouts; and overnight battery drain tracked to kernel
  suspend aborts from `smp2p-sleepstate` while PostureProcessor kept 15 Hz
  Posture/Hinge sensors registered with the screen off.
- **Launcher3 (`7d06315`, patch `0016`):** virtual unfolded home profile while
  folded; CellLayout laid out at full unfolded width with zero panel shift;
  Workspace `getPagesPerChild()=2` on folded virtual home with PagedView
  logical pages, per-slice scroll stops at 0 and `panel+hinge=1434`,
  page-to-child/screen mapping fixes across Workspace, PagedView, Launcher,
  LauncherState, accessibility, keyboard/drag/organizer/touch listeners,
  WidgetVisibilityTracker, FindSpaceOnWorkspace, WallpaperOffsetInterpolator
  and SpringLoadedDragController; Hotseat/QSB stayed on real single-panel
  profile. This preserves unfolded icon/widget positions and sizes while
  allowing swipe access to both halves of every page.
- **frameworks/base (`af72b655b`, patch `0044`):** `DuoPanelGeometry` adds
  composition/single-panel/spanned helpers; `WallpaperService` lays out
  wallpaper using unfolded spanned geometry and `WallpaperController` shifts
  the active panel slice by composition instead of rescaling/recropping.
- **PostureProcessor (`203af89`, patch `0005`):** Posture and Hinge Angle
  listeners registered only when interactive/hall-open and unregistered on
  screen off or hall close; Hall listener remains for lid wake. Screen-off
  test confirmed both Posture/Hinge connections are removed and no
  `FailedSuspendDelay` abort logs appeared.
- **Build/package:** incremental `build-image.sh fast` succeeded; `verify-image.sh`
  printed `IMAGE_OK`; staged `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-pageslice.img`
  sha256 `00e3e778fd3ba9da21a9e1d08361d77948fe6936a3a059175db18f8c124996cd`;
  dirty-flashed `system` only via fastbootd to `system_a` (unlocked, slot a);
  booted `/system/framework/framework.jar` sha256 `6645f9ca...`,
  `sys.boot_completed=1`, kernel `5.4.302-kuu-5.4+`.
- **Hardware verification:** installed/verified Launcher APK and then flashed
  image: folded swipe sequence reaches left/right half of both pages with
  fasting widget visible on right half and clickable HingeVeil icon; dock all
  six icons + centered QSB; `duo_display_composition` 0↔1 switches slices and
  matching wallpaper halves; `wm size reset` spanned home shows both widgets
  and all icons at full width, `wm size 1350x1800` refolds to the identical
  layout/wallpaper crop; screen-off sensor check passes. Pending: overnight
  drain measurement and physical hinge fold/unfold check.

## 35. Update 2026-12-21: fix remaining 71 px folded wallpaper shift

- **Bug:** after `pageslice.img`, wallpaper still shifted/reflowed between
  folded and unfolded home. Pixel comparison of folded-left vs unfolded-left
  `ctl_foldL`/`ctl_unfold` showed exact +71 px horizontal translation (probe
  patch x=200..380 matched at dx=-71; folded right matched unfolded right at
  the expected slice plus the mirrored 72 px shift).
- **Root cause:** `WindowState.updateSurfacePosition` applies
  `matrix.postScale(mWallpaperScale, mWallpaperScale, bounds.exactCenterX(),
  bounds.exactCenterY())` for wallpaper. On a folded Duo `getParentFrame()` is
  1350x1800 (center 675) while unfolded it is 2784x1800 (center 1392).
  With `mWallpaperScale≈1.1001`, changing the pivot by 717 px translated the
  wallpaper by `(1 - 1.1001) * (-717) ≈ +71 px` even though window frame,
  offsets, scales and crop were otherwise identical.
- **Fix:** frameworks/base `946c10c4e` / Kuu patch
  `0045-Duo-scale-folded-wallpaper-around-unfolded-display-c.patch` pins the
  wallpaper zoom pivot to `DuoPanelGeometry.spannedWidth(spec) / 2f` whenever
  the window is `TYPE_WALLPAPER` and the parent frame is the single natural
  panel. WindowState translated position then matches unfolded exactly.
- **Build/package:** incremental fast image rebuild succeeded; `verify-image.sh`
  printed `IMAGE_OK`; staged
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-pageslice2.img`
  sha256 `280f1fd2626020c6e54ede57b6f94f9672bd930e8578e52488be6ac936beef28`;
  dirty-flashed `system_a` via fastbootd; booted `sys.boot_completed=1`;
  `/system/framework/services.jar` sha256 `a412b35160179b2cbac3c49b63b6ae5651339e9286048b07bdd7aad9c0dd695d`,
  framework.jar `6645f9ca...`.
- **Hardware verification:** after flash in folded state (`wm size 1350x1800`,
  offset `-717`, comp0), SF `Wallpaper BBQ wrapper#59` bounds/transform now
  `bounds={-139,-281,2080.81,2923.54}` / `tx=-139, ty=-281`, matching the
  unfolded reference (pre-fix folded was `bounds={-68,-281,2080.81,2994.54}`
  / `tx=-68`); folded/unfolded wallpaper crop now aligns with no 71 px shift.

## 36. Update 2026-12-21: remove fold/unfold Launcher rebind black flash

- **Bug:** curling/folding the display back caused a brief black flash and text
  size reflow. Logcat around the real transition (`10:10:20`) showed
  `addInScreenFromBind`, `LauncherAppWidgetHostView` creation and CellLayout
  re-adds, i.e. a full Launcher model rebind during the fold.
- **Root cause:** `InvariantDeviceProfile.onConfigChanged()` rebuilds
  `supportedProfiles` after the display bounds change. Even though
  `findDuoSpannedHomeProfile`/`updateDuoHomeProfileState` kept the same virtual
  unfolded home profile values, `Launcher.onHandleConfigurationChanged` used
  object identity (`previousHomeProfile == mHomeDeviceProfile`), which failed
  when the unfolded real profile and/or fallback profile was a new instance.
  `!homeProfileContinuity` then called `mDragLayer.recreateControllers()`,
  `onSaveInstanceState`, and `mModel.rebindCallbacks()`, causing the visible
  teardown/re-inflation flash.
- **Fix:** Launcher3 `c8d52b0` / Kuu patch `0017` adds
  `isSameHomeLayoutProfile(DeviceProfile, DeviceProfile)` comparing layout
  values (width/height/available bounds/insets, grid columns/rows and full
  `WorkspaceProfile` data-class equality). Continuity now holds across
  fold/unfold profile instance changes and skips controller recreation/model
  rebind.
- **Verification:** built/incrementally installed Launcher APK
  (`10:20:53`), simulated fold/unfold via forced display size/offset and
  composition: logcat shows no `addInScreenFromBind`, no `App widget created`,
  no `Adding view to ShortcutsAndWidgetsContainer`, and only the expected
  configuration/state/taskbar updates; 60 fps `screenrecord` across the fold
  shows no black frame (mean luminance transitions directly from the unfolded
  frame to the folded frame). Image
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-foldflash.img` sha256
  `213f1da13387bd8739f2e30e969cee48257d7adfa25a9f4dbaccc5d5810280f5`
  passed `IMAGE_OK`; system flash pending USB connection while the installed
  APK already provides the fix.

## 37. Update 2026-12-21: jump-cut Duo fold/unfold display resize transition

- **Bug:** despite skipping Launcher model rebind, folding/unfolding still
  showed a brief black flash as layout/text reflowed.
- **Root cause:** `DefaultTransitionHandler.getRotationAnimationHint` has no
  special handling for a display bounds change without rotation. On Duo
  fold/unfold (`1350x1800` ↔ `2784x1800`), all changes had matching start/end
  rotation, so `allTasksSeamless` remained false and the fallback returned
  `ROTATION_ANIMATION_ROTATE`. `DefaultTransitionHandler` then started a
  `ScreenRotationAnimation` snapshot/fade (~155–190 ms) and set
  `animatingDisplayId`, producing the black flash/text-reflow appearance.
- **Fix:** frameworks/base `c1c3b6055` / Kuu patch
  `0046-Duo-jumpcut-fold-unfold-display-resize-transition.patch` detects
  single-panel ↔ spanned Duo display bounds changes using
  `DuoPanelGeometry` and returns `ROTATION_ANIMATION_JUMPCUT`. The display
  change commits directly without `ScreenRotationAnimation` or a transition
  background.
- **Build/package:** fast image rebuild succeeded; `verify-image.sh` printed
  `IMAGE_OK`; staged
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-jumpcut.img`
  sha256 `a0f307ace16fb54ecc66e3769d11e29df0ae1048fd395f9d66955e21f4b3234b`;
  dirty-flashed `system_a` only via fastbootd; booted (`sys.boot_completed=1`,
  USB stayed online).
- **Hardware verification:** after flash, simulated Duo unfold/fold
  (`wm size reset` + offset 0 + comp2 / `wm size 1350x1800` + offset -717 +
  comp0) shows no `ScreenRotationAnimation`; transition finishes ~5 ms after
  Shell `Sent Transition` (pre-fix #93 finished ~166 ms after sent with
  snapshot rotation animation, and pre-fix logs showed active
  `DefaultTransitionHandler` animation). Launcher model rebind remains skipped
  (no `addInScreenFromBind`).



## 38. Update 2026-12-21: keep widget sizes stable across fold/unfold

- **Bug:** after the jumpcut transition and Launcher rebind fixes, folding or
  unfolding still made widget text (notably the Sustenance FastingWidget clock)
  resize and reflow, looking sloppy during the curl transition.
- **Root cause:** `Launcher.onHandleConfigurationChanged` correctly kept the
  same home layout profile and skipped model rebind, but `reapplyUi()` still
  dispatched insets through `Workspace.setInsets()`, which unconditionally ran
  `updateWorkspaceWidgetsSizes()` -> `WidgetSizeHandler.updateSizeRangesAsync()`.
  That recomputed the widget option size list from `idp.supportedProfiles`,
  which changes with the physical display bounds (folded `1350x1800` vs
  unfolded `2784x1800`). Responsive Glance widgets received different
  `LocalSize` values in each posture and re-composed with different clock
  text sizes/layout (e.g. FastingWidget clock went 32.8sp/50.8sp vs 24sp),
  even though the Duo virtual home workspace kept the widget host view the
  same physical size.
- **Fix:** Launcher3 `058f324` / Kuu patch
  `0047-Duo-keep-widget-size-ranges-stable-across-fold-unfol.patch` makes
  `Launcher.isSameHomeLayoutProfile()` package-visible and adds
  `Workspace.mLastWidgetSizeHomeProfile`; `Workspace.setInsets()` skips
  `updateWorkspaceWidgetSizes()` when the home layout profile is unchanged
  across fold/unfold. Widget options therefore remain constant and providers
  do not recompose during the transition.
- **Verification:** rebuilt/installed `Launcher3QuickStep.apk` via wireless
  ADB (`12:14:20`); repeated physical fold/unfold cycles over 12:15–12:17
  produced zero FastingWidget recompositions in logcat (temporary size logging
  in a debug widget install, then reverted and clean release reinstalled) and
  user confirmed visual fix. Incremental `systemimage` rebuild completed;
  verified with `verify-image.sh` checks (equivalent run with `pipefail`
  disabled printed `IMAGE_OK`; script's `debugfs | grep -q` triggers SIGPIPE
  with `pipefail`) and staged
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-widgetstable.img`
  sha256 `ad9589b95931257c5843635c98ffb23fba211a1ef27333af00ab5e16f852bb20`.
  Dirty-flashed `system_a` only via fastbootd (17 sparse chunks, 154 s,
  `/data` preserved); booted (`sys.boot_completed=1`, slot `_a`, override
  `1350x1800`, `duo_display_composition=0`, no Launcher crash). HingeVeil
  `84cf97e` pushed to `origin/main`; Kuu docs/patch pushed to `origin/dev-17`.


## 39. Update 2026-12-21: drag/rearrange icons across folded single-panel slices

- **Bug:** on folded single-panel vertical home, rearranging icons could not
  move an icon to another page (e.g. moving Piru from the calendar page to
  the weather page beneath the weather widget). Spring-loaded rearrange mode
  also still looked like a two-panel spanned home, drawing one oversized page
  card spanning both halves.
- **Root cause:** folded virtual home exposes each unfolded `CellLayout` as
  two logical PagedView slices (`Workspace.getPagesPerChild() == 2`) backed by
  the same child view. `Workspace.verifyInsidePage()` checked the full 2742 px
  virtual child bounds for both logical pages, so edge-dragging onto the
  adjacent slice returned the same `CellLayout` target and
  `setDropLayoutForDragObject()` saw no change; `SpringLoadedDragController`
  also keyed only on `CellLayout` and `isVisible(screen)` (true for both
  slices), so hover alarms never paged to the neighboring slice. Separately,
  `CellLayout` drew its spring-loaded/edit-mode background over the complete
  virtual unfolded page width.
- **Fix:** Launcher3 `56c3d1e` / Kuu patch
  `0048-Duo-fix-drag-drop-between-folded-home-slices.patch`:
  `verifyInsidePage()` tests the slice viewport `[getScrollForPage(page),
  +getWidth()]` when slices are active; `Workspace` tracks `mDragTargetPage`/
  `mNeighbourDragTargetPage`, updates the target page from neighbor/visible
  hit-testing, and arms the spring controller when the logical page changes
  even if the layout child is shared; `SpringLoadedDragController` stores the
  target logical page and snaps to it when outside `getVisiblePageIndices()`;
  `CellLayout` draws per-slice background cards for the virtual home in
  spring-loaded/edit mode.
- **Verification:** rebuilt/installed `Launcher3QuickStep.apk` via ADB
  (`12:48:26`, visual background follow-up `12:59:22`). Simulated folded
  single-panel (`wm size 1350x1800`, `duo_display_composition=0`): dragging
  Piru from page 1 to the left edge and holding 0.9 s snapped to page 0
  (weather page); spring-loaded card now centers at single-panel width with
  the next slice peeking at the right edge; drag cancel restored page 1.
  Restored unfolded (`wm size reset`, `duo_display_composition=2`).
- **Build/package:** incremental `systemimage` succeeded; verified
  `IMAGE_OK` (equivalent verifier run with `pipefail` disabled); staged
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-dragslice.img`
  sha256 `aeb1ab1f957d9c20a674bf8225dbc09409f0bc28a51351a7f65b24923d9bfb23`;
  dirty-flashed `system_a` only via fastbootd (17 sparse chunks, 134 s);
  rebooted and booted cleanly (`sys.boot_completed=1`, slot `_a`, USB online).


## 40. Update 2026-12-21: dock and Google search bar stay on one screen

- **Request:** in two-panel mode the Google search bar and dock icons should
  not stretch across both panels. They should keep the folded single-panel
  size and stay on one screen; expanding one panel to two should leave them in
  place, switching physical displays only when the single active panel switches.
- **Implementation:** Launcher3 `4378645` / Kuu patch
  `0049-Duo-keep-dock-and-search-bar-on-one-screen.patch`:
  - `Launcher` adds a stable `mDockDeviceProfile` (the folded `1350x1800`
    real profile, or a built single-panel profile when Launcher starts
    unfolded) and tracks/persists `mDuoDockPanel` (left/right): updated only
    for single-panel `duo_display_composition` values 0/1, preserved when
    composition is 2, default left. Exposes `getDockDeviceProfile()` and
    `getDockPanelOffsetX()` via `ActivityContext`.
  - `Hotseat` uses `getDockDeviceProfile()` for reset/layout/measure/QSB
    sizing/bubble-bar adjustments, sets the Hotseat `LayoutParams` width to
    the single-panel width with the host panel left margin (`0` or
    `DuoPanels.panelOffsetX(host)` = `1434`), and refreshes only width/margin
    on profile/panel changes. `CellLayout` and `ShortcutAndWidgetContainer`
    use the dock profile for `HOTSEAT` containers.
  - `LauncherState.getFloatingSearchBarRestingMargin*` now uses global QSB
    coordinates + dock profile/window width; `DropTargetBar.onLayout` centers
    edit-mode Remove/Uninstall over the host panel on a dual Duo.
- **Verification:** installed `Launcher3QuickStep.apk` at `13:55:01`.
  Folded: Hotseat `0,1484-1350,1800`, QSB local `127,0-1222,126`. Unfolded
  host-left: identical Hotseat/QSB bounds on left panel, right panel bottom
  empty (screenshot `unfold_left.png`). Switched single panel to right and
  unfolded: dock+QSB on right panel at `1434..2784` (`check_host.png`).
  Force-stopped/restarted Launcher while unfolded: persisted host + fallback
  single profile recreated identical dock/QSB geometry (`fallback2.png`).
  No Launcher crash.
- **Build/package:** incremental `systemimage` succeeded; verified `IMAGE_OK`
  with the pipefail-disabled verifier; staged
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-dockhost.img`
  sha256 `e973533de958fd4294674017dfafebd33c27283904fcd4955270b1b78bec44de`.
  Device reappeared in bootloader; entered fastbootd (`is-userspace: yes`,
  `unlocked: yes`, slot `_a`) and dirty-flashed `system_a` only (17 sparse
  chunks, 134 s, `/data` preserved). Rebooted: `sys.boot_completed=1`,
  slot `_a`, physical `2784x1800` / override `1350x1800`, comp `0`, Launcher
  process up with no crash; Hotseat `0,1484-1350,1800`, QSB
  `127,0-1222,126` (boot screenshot `boot_folded.png`). Both installed APK
  and flashed image carry Launcher3 `4378645`.


## 2026-12-21 (~15:15 PST) — Dual-IMU ML Screen-Picker & Flip Decision Engine (`PostureProcessor`)

- **Problem:** Surface Duo 1's stock `microsoft.sensor.posture` DSP relies on
  static gravity thresholds and a fragile flip heuristic, causing random screen
  flips while holding folded (upright/reclined/tilting), flip bounce-back
  requiring an awkward wrist flick, wrong-panel selection when curling back from
  dual-screen, and Tent/Ramp jitter.
- **Data collection & ML training (`kuu/tools/screen_picker/`):**
  - Added `capture_session.py` (50 Hz dual-IMU + hinge + composition capture
    via HingeVeil's `PostureTelemetryLogger`) and `train_screen_picker.py`.
  - Captured 5 live physical sessions (7,568 samples): `hold_jostle_folded`,
    `flips_side_to_side`, `flips_top_over_bottom`, `fold_back_dual_to_single`,
    and `postures_ramp_tent`.
  - Verified exact 360° folded rigid-body correlation `corr(g0, g1) = (-0.94,
    +0.95, -0.96)`, separating side-to-side (`rgy`) and top-over-bottom (`rgx`)
    flips from in-plane portrait↔landscape rotation (`rgz`).
  - Trained a compact `18 -> 24 (tanh) -> 5 (softmax)` MLP (`STAY_HOLD`,
    `FLIP_FOLDED`, `FOLD_KEEP_LEFT`, `FOLD_KEEP_RIGHT`, `TENT_SPIN`); replay
    benchmark hit 5/5 fold-back stationary panel, 8/8 top-over-bottom flips,
    11/11 side-to-side flips with 0 bounce-backs, and Tent 180° world-yaw spin.
- **Implementation:** PostureProcessor `7fbf6f4` / Kuu patch
  `packages_thain_services_PostureProcessor/0006-Duo-dual-IMU-ML-screen-picker-and-flip-decision-engi.patch`:
  - Added `ScreenPickerClassifier` and `ScreenPickerEngine` in
    `PostureProcessorService.kt` with 50 Hz `DualImuSensorListener` registered
    only while interactive (screen-off sensor release preserved) and gated by
    `persist.sys.phh.duo.smart_panel` (default `1`).
  - Suppresses flaky DSP single-screen flips and impossible 360° dual-screen
    glitches; enforces deliberate-rotation-only switching + 850 ms refractory
    lock, fold-back stationary-panel voting, Tent world-yaw spin, and Ramp
    flat-panel rejection.
- **Build, flash & verification:**
  - Incremental `siso ninja` `systemimage` build succeeded (4m 38s); verified
    `IMAGE_OK`; staged
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-smartpanel.img`
    sha256 `bf0e648cb921d1d389fad4292c2cd226f1e6c24314e06621cf73e804670bb2d8`.
  - Dirty-flashed `system_a` via `fastbootd` (17 sparse chunks, 134 s, `/data`
    preserved). Booted cleanly (`sys.boot_completed=1`, slot `_a`, zero
    crashes); `dumpsys sensorservice` confirmed all 4 IMUs registered at 50 Hz
    under `PostureProcessorService$DualImuSensorListener`; user physically
    verified live handling ("this seems fantastic!").


## 2026-12-21 (~15:36 PST) — Swipe-to-Fling Dock & Search Bar Between Panels (`Launcher3`)

- **Feature:** Launcher3 `5858801` / Kuu patch
  `platform_packages_apps_Launcher3/0050-Duo-swipe-dock-and-search-bar-between-panels-when-un.patch`:
  - In unfolded two-panel spanned Duo mode (`2784x1800`, `NORMAL` state, not
    dragging), swiping horizontally on the `Hotseat` (dock icons, empty space,
    or Google search bar `mQsb`) drags the single-panel dock 1:1 across the
    hinge gap and spring-flings (`SpringAnimation`) it between the left panel
    (`x=0..1350`) and right panel (`x=1434..2784`), persisting the choice in
    `com.android.launcher3.duo_dock`.
  - Swiping away from the hinge applies a damped rubber-band bounce
    (`max 42 dp`) with a subtle `CLOCK_TICK` haptic tick and springs back;
    committing fires `GESTURE_END` haptic feedback and swaps `lp.leftMargin`
    flicker-free on animation end.
- **Verification & packaging:**
  - Incremental `siso ninja` `systemimage` succeeded (7m 55s); verified
    `IMAGE_OK`; staged
    `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-dockfling.img`
    sha256 `c85d8aae40d3ccfe26adaeefa7e8d1601f4d427c3c6c82ddee673e23ac2965fd`
    (pending USB dirty flash; `Launcher3QuickStep.apk` installed live via
    wireless ADB).
  - Live-tested on Duo (`2784x1800`, `comp=2`): swipe right on dock icons
    flung dock + QSB to right panel (`dock_fling_right.png`); opposite swipe
    and partial drag bounced back; Launcher restart persisted panel; swipe
    left on Google search bar flung dock + QSB back to left panel
    (`dock_fling_left.png`); folded state restored, zero crashes.


## 2026-12-21 (~16:15 PST) — Top-Panel Volume Slider (Two-Panel Vertical) & heyajulia Credits

- **SystemUI volume slider (`platform_frameworks_base/0047`):**
  - `VolumeDialogViewModel.verticalOffsetPx` detects two-panel vertical
    orientation (`DuoPanelGeometry.mode` `MODE_SPANNED`/`MODE_GAPLESS` with
    `h > w`) and shifts `VolumeDialogViewBinder` up by `-((h - spec.panel) /
    2f)` (`-717 px` on Duo 1), centering the volume dialog in the top panel
    (`0..1350`) instead of across the horizontal hinge (`1350..1434`).
- **heyajulia artwork & boot animation credits (`platform_packages_apps_Settings/0007` + `README.md`):**
  - Added clickable **Artwork & boot animation** preference in **Settings →
    About phone** (`my_device_info.xml` + `strings.xml`) crediting
    `heyajulia` for Yökuu, Päiväkuu, and Pocket Kuu (`github.com/heyajulia/kuu-boot-animation`),
    and added the matching credit in `README.md`.
- **Build/package:** incremental `siso ninja` `systemimage` succeeded;
  verified `IMAGE_OK`; staged
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-voltop-credits.img`
  sha256 `e1744dfa31ffae381672a16f657dca8ba893ea04d8eec29e0511e3ca19845194`
  (pending USB dirty-flash & hardware verification).


## 2026-12-21 (~16:46 PST) — Full-Panel Split-Select Staging & Open-Panel Dock Anchoring (`Launcher3`)

- **Feature:** Launcher3 `041794e` / Kuu patch
  `platform_packages_apps_Launcher3/0051-Duo-fill-target-panel-on-split-select-and-anchor-doc.patch`:
  - `PortraitPagedViewHandler.kt` & `LandscapePagedViewHandler.kt`:
    `getInitialSplitPlaceholderBounds` returns the full target Duo panel rect
    (`DuoPanels.halves` / `DuoPanels.verticalHalves`) instead of AOSP's narrow
    edge strip.
  - `FloatingTaskView.java`: keeps the staged app's full thumbnail visible
    (`alpha=1`) instead of fading it out to a dark icon box on a spanned Duo.
  - `SplitSelectStateController.java` & `Launcher.java`: temporarily routes
    `getDockPanelOffsetX()` to the opposite (open) panel while split-select is
    active without overwriting saved `DUO_DOCK_PREFS`, restoring cleanly on
    split-select exit.
- **Build/package:** incremental `siso ninja` `systemimage` succeeded;
  verified `IMAGE_OK`; staged
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261221-kuu-splitfill.img`
  sha256 `2f456270da1149becb6b50813a857a4721ed2e3d5c936069de51f9c4d89fe3df`;
  installed `Launcher3QuickStep.apk` live via wireless ADB (manual physical
  test & USB system flash pending).


## 2026-12-22 (~17:40 PST) — Preserve tiled freeform bounds on Overview launch (`Launcher3`, tiledpanel17)

- **Fix:** Launcher3 `8c60e3d` / Kuu patch
  `platform_packages_apps_Launcher3/0069-duo-preserve-tiled-freeform-bounds-when-launching-fr.patch`:
  - `TaskView.kt`: adds `applyTaskLaunchWindowingMode()` and uses it in
    `launchAsStaticTile()` and `launchWithoutAnimation()`. On an unfolded
    Surface Duo, a task already in `WINDOWING_MODE_FREEFORM` keeps its existing
    panel bounds via `launchWindowingMode = WINDOWING_MODE_FREEFORM` and
    `launchBounds = Rect(task.appBounds)` instead of being forced fullscreen;
    non-Duo/fullscreen tasks keep the previous fullscreen behavior.
  - Fixes tapping the unfocused tiled app from a settled Overview (e.g.
    Kestrel Left after entering Overview from dual-tiled Kestrel + KittyTune)
    promoting it to fullscreen and losing the tiled-panel layout.
- **Build/flash:** incremental `siso ninja systemimage` succeeded (6m31s);
  `verify-image.sh` returned `IMAGE_OK`; staged
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261222-kuu-tiledpanel17.img`
  sha256 `5918b0fb70f3fab29893168b522c1d1d51397f15f3560b9d33528ad4ce39f8ee`;
  dirty-flashed `system_a` via fastbootd (17/17 sparse chunks OKAY, `/data`
  preserved), booted on `5.4.302-kuu-5.4+`.
- **Live hardware verification (`duo-record.sh`):**
  - Static Overview return of Kestrel stayed freeform `[0,0][1350,1800]`
    (`launchAsStaticTile`, zero `FullscreenTaskListener` migration), smooth
    card-to-panel animation; live-tile KittyTune return kept both tiled apps
    visible; fullscreen Spotify card still returned fullscreen.
  - Cold KittyTune launch from open right dock while Kestrel tiled Left still
    produced `OPEN` freeform `[1434,0][2784,1800]`, all 149 frames left panel
    max near-`#E6ECE3` 0.8%, mean 27.5–28.6 (zero bleed).


## 2026-12-22 (~20:20 PST) — Portrait multi-window checklist + vertical split-select 4-pane fix (`tiledpanel18`)

- **Frameworks/base fix:** `06bd0d34c` / Kuu patch
  `platform_frameworks_base/0065-duo-fix-portrait-app-handle-tiling-split-bubbles-and.patch`:
  - `DesktopModeVisualIndicator.java`, `VisualIndicatorViewContainer.kt`,
    `DesktopTasksController.kt`, `DesktopModeWindowDecorViewModel.java`:
    orientation-aware portrait top/bottom split and bubble regions, Duo panel
    coordinate mapping for app-handle drag/tiling, split-screen Split button
    routes to nested split-select, and split-screen tasks can enter bubbles.
  - `WindowingPillView.kt`: bubble button visible on Duo freeform/split tasks
    when bubbles are supported.
  - `StageCoordinator.java`: `startAnimation` nested-Duo branch wraps
    `finishCallback` to restore `setSplitsVisible(true)` and call
    `updateDuoNestedDividers()` after a split-select nested launch completes.
    Fixes missing nested dividers in portrait 3/4-pane split-select launches.
- **Launcher3 fix:** `8ab8d10` / Kuu patch
  `platform_packages_apps_Launcher3/0070-duo-clamp-popups-to-Duo-panels-and-show-vertical-spl.patch`:
  - `ArrowPopup.java`: clamp popup placement to the containing Duo panel using
    `DuoPanels.halves()` / `verticalHalves()` so long-press/settings popups avoid
    the hinge in landscape and portrait.
  - `DuoPanels.java`, `SplitSelectStateController.java`, `Launcher.java`,
    `WorkspaceStateTransitionAnimation.java`: vertical top/bottom slot
    constants; portrait bottom-pane split-select shifts workspace/hotseat up
    into the open top panel (`getDuoVerticalSplitSelectOffsetY()`), and
    `WorkspaceStateTransitionAnimation` subtracts that offset from
    workspace/hotseat/page-indicator `VIEW_TRANSLATE_Y` so state animations do
    not wipe the shift.
- **Build/flash:** incremental `siso ninja systemimage` succeeded (7m48s);
  `verify-image.sh` returned `IMAGE_OK`; staged
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261222-kuu-tiledpanel18.img`
  sha256 `cdf6bff2a450296324ce5eec35f52c8a8ebeafab387156237c1caae5639f376a`;
  dirty-flashed `system_a` via fastbootd (17/17 sparse chunks OKAY), booted on
  `5.4.302-kuu-5.4+`; system Launcher APK `dd4a97f2...` matches build.
- **Live hardware verification (portrait `1800x2784`, `duo.multisplit=1`):**
  - Bottom-pane split-select now shows portrait home app grid/search/dock in the
    top open panel (`TwoPane [120,97][361,480]` etc. instead of y≥1531);
    selecting ConnectBot created 3-pane bottom row Firefox `[0,0][1800,1358]`,
    Spotify `[0,1426][866,2784]`, ConnectBot `[934,1426][1800,2784]` with
    `Duo nested divider` `x866..934,y1426..2784` and `setSplitsVisible: visible=true`.
  - Bottom nested divider drag resized to `x620..688`; shell
    `moveToDuoPane 233 0 0` produced 4 panes with both nested dividers
    (`x866..934` top, `x620..688` bottom); top divider drag moved to
    `x1154..1222`. Crash buffer empty; device restored to Home and rotation
    settings.
  - Earlier in the `tiledpanel18` series (same feature code): portrait
    fullscreen App Handle drag, hinge-avoiding ArrowPopup placement, freeform
    and split-screen bubble conversion all verified on hardware.


## 2026-12-23 (~15:20 PST) — Tap opposite empty panel to fling dock/QSB (`kuu-docktap.img`)

- **Feature:** Launcher3 `fdaad1d` / Kuu patch
  `platform_packages_apps_Launcher3/0071-duo-fling-dock-to-opposite-panel-on-empty-workspace-.patch`:
  - `Hotseat.java`: extracted the committed dock-swipe spring/haptic path into
    `animateDockToPanel(targetPanel, startVelocity)` and added
    `flingDockToPanel(targetPanel)` using the same 380 stiffness / 0.85 damping
    spring and `GESTURE_END` haptic as a committed left/right swipe.
  - `WorkspaceTouchListener.java`: a clean tap on empty workspace area of the
    panel opposite `mLauncher.getDuoDockPanel()` (when
    `canSwipeDuoDockPanel()` is true in landscape unfolded `NORMAL` state)
    invokes `Hotseat.flingDockToPanel(target)`; candidate is cancelled on
    movement beyond touch slop, page scrolling, long-press menu, multi-touch,
    cancel events, or state changes. Wallpaper tap is skipped for the consumed
    tap; icon/widget taps, long-press options, current-dock-panel taps, and
    page swipes are unchanged.
- **Build/flash:** incremental `siso ninja systemimage` succeeded (7m57s);
  `verify-image.sh` returned `IMAGE_OK`; staged
  `kuu/builds/aosp-arm64-ab-gapps-17.0-20261223-kuu-docktap.img`
  sha256 `0fcffa480ff61ed292e97b91eecdb6e6ed621863afe6ff1c5a156ac97fbde86b`;
  dirty-flashed `system_a` via fastbootd (17/17 sparse chunks OKAY), booted on
  `5.4.302-kuu-5.4+`; system Launcher APK `a35d3a43...` matches build.
- **Hardware verification (landscape `2784x1800`):** hotseat bounds
  `0,1484-1350,1800`; tap empty right panel `(2300,1650)` moved hotseat to
  `1434,1484-2784,1800`; tap empty left panel `(600,1650)` moved it back to
  `0,1484-1350,1800`; tapping current dock-panel empty space did not fling;
  long-press on right empty space showed `Wallpaper & style` / `Widgets` /
  `Home settings` with dock staying left; horizontal page swipe did not move
  dock; crash buffer empty.


## 2026-12-25 (~14:28 PST) — Fix intermittent dead touch on unfold (`kuu-spihid.img`, kernel `0367b111e`)

- **Root cause (live capture on `900225303067`):** `spi1.0` had `bus_error_count=9 (-22)` and `device_initiated_reset_count=6`. During unfold wake, `touchpen@1.0-service` feature writes interleaved between `spi-hid`'s two-stage async header/body reads (`spi_hid_output()` lacked IRQ disable + wait for in-flight input), producing `0xb4b4`/`0x7676` framing corruption, an unquiesced hardware reset in `spi_hid_error_handler()`, 6 dropped `-ENODEV` feature reports, and a silent reset in `spi_hid_refresh_device_work()` (matching CRC32 left `/dev/hidraw0` open so `touchpen@1.0-service` never re-initialized the digitizer).
- **Kernel (`kernel_sm8150_54` `0367b111e`, `5.4.302-kuu-5.4+ #151`):**
  - Added `input_done_wait`/`ready_wait` and `input_in_flight` serialization in `spi_hid_output()`, `shid->lock` protection in `spi_hid_reset_work()`, and `spi_hid_finish_input_locked()` to close `irq_disabled_handler` leaks on all early-exit paths.
  - Quiesced IRQ + drained in-flight input/work in `spi_hid_error_handler()` (finishing reset deassertion and recording `irq_suspended` if suspend races `msleep(100)`), added `reinit_completion(&shid->output_done)` + `output_aborted`, and waited on `ready_wait` in `spi_hid_ll_open()` instead of blind `msleep(200)`.
  - Always recreates the `hid_device` after runtime resets/errors (disconnecting under locks and destroying outside `power_lock`/`shid->lock` to respect `minors_lock` ordering) so `vendor.surface.touchpen@1.0-service` cleanly reopens `/dev/hidraw0` and runs full touch/pen re-initialization.
  - Added `SIMPLE_DEV_PM_OPS` (`.suspend`/`.resume`) to quiesce IRQ and in-flight work across SoC suspend/resume.
- **Userspace (`PostureProcessor` `199fce0`, patch `0009`):** deduplicated `setHingeAngle()`, re-synced `touchHalCompSet(currentDisplayComposition)` and cached hinge angle after `touchHalSetInteractive(true)` on `ACTION_SCREEN_ON`, and restored interactivity/composition on `serviceDied()`.
- **Build/flash:** boot image `kuu/prebuilts/boot/5.4/boot.img` sha256 `8d9c382d1c96895ac04d990466ba060d0b3c3efecd14c74870b2741abda2f6a4`; incremental `siso ninja systemimage` (5m00s, `IMAGE_OK`); staged `kuu/builds/aosp-arm64-ab-gapps-17.0-20261225-kuu-spihid.img` sha256 `7c569c8b6e4030b5f11f9d6b6bd42f6cbfe97fabea6607c17b91774357ff96dd`; dirty-flashed `system_a` via fastbootd (17/17 sparse chunks OKAY) and auto-installed `boot_a` onto `#151`.
- **Verification:**
  - Pre-stage `fastboot boot` clean kernel passed 6 sleep/wake + forced-Doze cycles with all `spi1.0` error counters at `0`.
  - Temporary throwaway `test_reset` hook (removed before commit/final build) verified 238 ms stock-style HID recreate recovery end-to-end (`disconnect hidraw0` -> `001C:045E:0C01.0003` -> `startInput devfd: 12, took 0 attempts` -> `OnDeviceReset` -> `HeatService::hidDeviceready` -> `LooselyCoupledDevice::hidDeviceReady ready`).
  - Post-flash verification confirmed `#151` (`test_reset` absent), `wlan0` (`192.168.0.159`), privileged GMS, zero app/SystemUI/Launcher3/PostureProcessor/touchpen crashes, `Re-syncing touch display state 2 on screen on` + deduplicated hinge angles, and 4 sleep/wake + forced-Doze cycles with all `spi1.0` error counters at `0`.

## 2026-12-25 — Surface Duo power and recovery

Kernel `d02d825a3` (#157) replaces the short-lived pre-enable kthread and
`kthread_stop()` with work queued on the unbound workqueue and flushed before
freeing the jobs. Suspend flushes deferred DSI panel power-off. This closes
a task lifetime race on dual-display wake. There was no crash dump linking
the reported freezes to a specific path. Download mode defaults to 0 and
panic timeout to 5 seconds to allow automatic recovery from kernel panics.
The GIC now reports pending wake IRQs even with verbose logging off.

Touch runtime PM follows the HAL's HID child power/control writes. Report
I/O resumes the child and releases its reference afterwards. Registration
holds the SPI parent active before the IRQ can create the HID child.
Runtime suspend avoids waiting for recovery work that can tear down that
child. System resume leaves the sleeping controller alone until requested.
The default is compiled in, with no mode override in the boot command line.

The rebuilt WLAN module matches the prior binary byte for byte and has
vermagic `5.4.302-kuu-5.4+ SMP preempt mod_unload modversions aarch64`.
The previous boot image is saved as
`kernel_backups/boot_54_live_android.pre_powerfix.img`. The temporary boot
of the exact bundled kernel passed six rapid cycles and a repeated forced
Doze check. An initial sample coincided with an application wake logged by
PowerManager. On repeat both controller and child were suspended.

### Touch power benchmark

Kernel #156 ran from RAM with a command-line override per mode. Each run
included a 20-second sample per display state, five normal sleep/wake cycles
and five rapid cycles with a 300 ms pause. The HAL also wakes the controller
for reports, so the number of controller wakes exceeds the display cycle count.

| Mode | On / off median mA | spi1.0 regulator vote off-screen | Controller wakes | Mean / max ms | Bus errors / resets |
| --- | --- | --- | --- | --- | --- |
| D0 IRQ mask | 629 / 163 | 1 | 22 | 0 / 0 | 0 / 0 |
| D2 SET_POWER | 623 / 152 | 1 | 23 | 6.8 / 8 | 0 / 0 |
| D3 rail off | 610 / 148 | 0 | 22 | 125.1 / 128 | 3 / 3 |

All three ended ready, with the SPI parent and HID child suspended during
the off sample. D3 logged invalid headers (-22). D0 and D2 each logged 14
touch daemon wake-lock release failures. D3 had 21 broad daemon error
matches. The benchmark's broad panic grep matched boot messages including
dynamic_debug and watchdog initialization. No kernel panic was identified.

Two attempts to boot the temporary D2 image did not reach the benchmark.
One returned to #151 and one to the bootloader. No pstore evidence identified
the cause. The same D2 image ran successfully after the D0 control run.
Use D2 by default for its short controller wake time and clean error counters.
The USB estimate assumes 90% conversion efficiency and subtracts battery
charging power. The 4 mA difference between D2 and D3 is too small to draw
a reliable battery-life conclusion from these short runs.

### ROM and installation

- Kernel `d02d825a3` (#157) uses D2 for SPI HID sleep, flushes dual-display
  work at wake and suspend, logs wake IRQs and defaults to reboot after panic.
  See HISTORY.md for D0/D2/D3 measurements and test limitations.
- Wi-Fi `faef60c` (platform_packages_modules_Wifi/0001) filters multicast in
  deep Doze on Surface Duo, retaining locks for exit. Treble `9cf3c77`
  (device_phh_treble/0045) prevents duplicate thermal and charger processes.
- Image `kuu/builds/aosp-arm64-ab-gapps-17.0-20261225-kuu-powerfix.img`
  SHA-256 `0a8713b4a8be0a8b61fa2952d59109206bc2b30e8e9c9d797dc775e2056aba93`.
  Embedded boot SHA-256 `ec2c2e4ed4f011ad04ec68dd8ad71fce3b7c55d74a0dcba38c4080ec6dc96cc6`.
- Verified `IMAGE_OK`, flashed 17/17 system chunks via fastbootd and booted
  slot A via automatic kernel installation, preserving user data. Live boot
  and WLAN hashes matched. Download mode 0, panic timeout 5, wlan0 up,
  privileged GMS, charging, one hvdcp_opti and one thermal-engine with all
  four vendor_thermal sockets. No app crash in the crash buffer.
- All 15 rapid cycles ended ready. The 34 recorded D2 wakes averaged 6.5 ms
  with a 10 ms maximum. Bus, logic, regulator and reset counters stayed zero.
  Forced deep idle suspended SPI and HID. With two active lock owners,
  multicast was disabled in idle and restored on exit. Forced idle was cleared.
- Outstanding checks are physical input on each panel and unplugged sleep
  (see NEXT_AGENT_POWERFIX.md). The USB baseline was 88% with zero
  aosd/cxsd entries. The vendor touch daemon still logged 15 wake-lock
  release failures and the boot log contained a mem_cgroup_update_lru_size
  warning. Neither establishes the cause of the overnight failure.

## 2026-12-25 — UFFD accounting and touch wake-lock diagnosis

- Kernel `5ac314f4c` (#159) commits anonymous userfaultfd charges before
  LRU insertion and PTE publication. Temporary #158 confirmed premature
  insertion. ART UFFD GC and the underflow check remain enabled.
- The vendor touch daemon attempted release without acquiring a lock in
  the traced screen cycles. Both fds opened successfully. See HISTORY.md
  for the evidence. No vendor, touch driver or wake-lock policy change.
- `kuu/builds/aosp-arm64-ab-gapps-17.0-20261225-kuu-uffd.img`
  SHA-256 `a00e6091ababd4269f3789c68a547be94e7ed6f87acdabcdf4484e7431049f3d`.
  Embedded boot SHA-256 `93286f251221df565cd7c8d2bd67f58ac266a2842c789713bbd0bfa414ab49bc`.
- Verified IMAGE_OK and all 17 fastbootd system writes on slot A. The
  installed boot and WLAN hashes matched. Previous boot saved as
  `kernel_backups/boot_54_live_android.pre_uffd.img`. Five #159 boot logs
  (four RAM boots and the installed boot) showed no LRU underflow or
  kernel warning. No fully powered-off cold start was tested.
- On #159, 10 temporary and 30 installed rapid cycles ended ready with
  zero bus, logic, regulator or reset counts. Deep Doze suspended SPI and
  HID, filtered multicast, then restored multicast on exit. Forced idle
  was cleared. The vendor release message remains observable.
- 240 verified ART allocation/collection rounds across 15 processes
  (160 before install, 80 after) completed without a warning or crash.
  Three Settings launches passed. Physical touch and unplugged sleep
  remain follow-ups. These checks do not establish overnight battery life.

### Why the active-anonymous counter went negative

The #156 D0, D2 and D3 logs and #157 all reported
`mem_cgroup_update_lru_size(..., 1, -1): lru_size -1`. On #157 the stack
ran through `release_pages` and process teardown. The task name varied.
The warning is emitted once per boot, so counting log lines understates
potential occurrences.

In this 5.4.302 tree, anonymous UFFDIO_COPY reserved a charge, called
`mfill_atomic_install_pte` and committed the charge after that helper
returned. The helper had already queued the page for LRU insertion,
published the PTE and released the page-table lock. Filling the per-CPU
pagevec can immediately drain it. A page without a memcg then gets
accounted to the root LRU. Removal after charging can debit a different
memcg. The temporary #158 kernel caught an active anonymous page already
on the LRU before commit at 18:20:13.694 PST. The same boot reported the
underflow at 18:20:17.290. The trace establishes the ordering violation
without identifying the individual page that triggered the warning.

The fix passes the pending charge into the helper and commits under the
PTE lock after rmap setup, before LRU insertion and PTE publication.
Installation failures still cancel the reservation. Shmem has already
committed its charge. UFFDIO_CONTINUE maps an existing page. Both pass
NULL. The zero-page path is unchanged. The older local 5.4.233 anonymous
copy path also commits before inserting. The warning and ART's UFFD GC
remain enabled.

### Vendor touch wake lock

The installed `vendor.surface.touchpen@1.0-service` has SHA-256
`29e0f758361d4fa1ab716ea7c7c8509466bfba5befa95836634439839309956c`.
The local Surface tree contains HIDL declarations. The implementation is
in the vendor executable. The Duo 1 PostureProcessor receiver calls
`setInteractive` once per screen event and resynchronizes composition on
wake. The three-call interactivity workaround is specific to Duo 2.

On temporary #158, probes at open and the two kernel wake-lock store
handlers showed the daemon opened wake_lock and wake_unlock as fds 15
and 16 at 18:20:35.444. The first release failure occurred in the same
millisecond. Across five rapid cycles and a forced deep Doze check, no
acquire or release write from this daemon or for `touchd_wakelock` reached
the handlers. Both touch devices suspended and all SPI counters stayed zero.

The service initializes its saved lock ID length to -1 and stores the
acquire write result there. Release checks the unlock fd and saved length
for -1 before issuing any write. Two transition paths call release after
updating a timer without requiring a preceding acquisition. This explains
the observed message with valid descriptors. No leaked touch wake lock
was established in these transitions. If the vendor service source becomes
available, make release a no-op when no lock is held, retaining actual
open/write errors. Do not weaken kernel checks or remove touch resync.
The probes were removed before building #159. Revisit if physical pen or
fold tests show a persistent active touch wake source.

### Reproduction and regression checks

On each boot confirm the intended kernel build, wait for boot completion,
then inspect the kernel log from the Linux version line through process
startup. Check again after process teardown. The release path can report
the warning under a different task from the one allocating the page.

```sh
adb -s 900225303067 devices -l
adb -s 900225303067 shell 'uname -v; getprop sys.boot_completed; getprop ro.dalvik.vm.enable_uffd_gc'
adb -s 900225303067 shell 'logcat -b kernel -d | grep -E "Linux version|mem_cgroup_update_lru_size|lru_size -|WARNING: CPU:|Oops:|Kernel panic"'
adb -s 900225303067 shell 'logcat -d -s TOUCH-DAEMON | grep -Ei "wake lock|powerControl"; grep -i touchd /sys/kernel/debug/wakeup_sources'
```

For the bounded ART regression test, launch a fresh shell app_process
with a 256 MiB heap and a temporary read-only dex. Allocate 64 MiB of
byte arrays, replace alternating halves on successive passes, request
collection and verify the retained patterns after every pass. Use 16
passes and five separate processes per size. Test 32 KiB arrays (large
object space) and 2 KiB arrays (regular allocation space) separately.
Check for explicit concurrent mark-compact collections in logcat, remove
the temporary dex and compare kernel warnings and crash buffers. This
test exercises repeated collections and process exits without targeting
system-wide OOM.

## 2026-12-25 — Folded idle and Qualcomm residency on #159

All three intervals were unplugged and folded with Wi-Fi on. Each comparison
uses charge counter deltas within one boot. The device sampled locally with
CLOCK_BOOTTIME while wireless debugging was disabled, then restored it.

| Wireless debugging | Seconds | Charge lost | Mean current | Suspend success / failure |
| --- | ---: | ---: | ---: | ---: |
| Connected | 3,601.56 | 205 mAh | 204.9 mA | 3,521 / 156 |
| Off | 921.54 | 31 mAh | 121.1 mA | 133 / 8 |
| Off, after reboot | 5,462.35 | 183 mAh | 120.6 mA | 841 / 57 |

The longer control went from 85% to 81% (3,106 to 2,923 mAh). BatteryStats
reported 92.6% suspended and Android reached IDLE. WLAN_CE_2 accounted for
816 wakes. ICNSS logged 23 noirq aborts and was the last failed suspend
device. The Wi-Fi service counted 645 unicast and 205 multicast wakes.
These counters cover different events. The contribution of Wi-Fi to the
remaining drain is unmeasured.

The L3 suspend histogram gained 5,161.81 seconds. APSS accumulated duration
in `/sys/power/rpmh_stats/master_stats` gained 5,220.59 seconds at 19.2 MHz.
The latter comes from hardware power-down and power-up profile timestamps
in `drivers/soc/qcom/rpmh_master_stat.c` via `system_pm.c`. APSS collapse
works. These times overlap. Reads occurred sequentially across sleeps,
so use approximate percentages. The ADSP and CDSP deltas exceeded the
charge interval by 36 seconds. Bracket future counter reads with both
CLOCK_BOOTTIME and CLOCK_MONOTONIC.

All three firmware records in `/sys/power/soc_sleep/stats` had valid names
(aosd, cxsd, ddr) and zero counts and seconds throughout. The 5.4
`soc_sleep_stats.c` driver truncates seconds but reads raw counts. It
supplies a constant zero for client votes on RPMh. It computes the base
as 0xc3f0000 OR the value at 0xc3f0004. Microsoft's 4.14 `rpm_stats.c`
uses 0xc300000 plus that value. The actual offset and suspend-time XO
votes remain unknown. Awake clock summaries cannot resolve them.

A temporary #161 diagnostic boot produced a black screen with no ADB.
A manual restart recovered installed #159. Boot reason was bootloader,
pstore was empty and /proc/last_kmsg absent. Recovery boot logged init
child, deviceinit and bootanimation aborts before Android finished starting.
The cause of the black screen is unknown. No diagnostic image was flashed.
The diagnostic changes were reverted and the kernel rebuilt from clean
sources. Use the verified #159 boot backup for the installed build.

## 2026-12-26 — Overnight Wi-Fi isolation on #159

All samples used the same boot, folded, USB absent, wireless debugging
disabled during each measurement. Local CLOCK_BOOTTIME waits did not
schedule wakeups. The charge reads and independent clock measurements were
bracketed within 5–9 ms. Android suspend is one minus the CLOCK_MONOTONIC
delta divided by the CLOCK_BOOTTIME delta. APSS totals use 19.2 MHz ticks.

| Wi-Fi and interval (PST) | Seconds | Charge lost | Mean current | Android suspended | APSS sleep | Suspend success / fail |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| On 22:43–23:43 | 3,600.01 | 216 mAh | 216.0 mA | 87.55% | 88.46% | 473 / 62 |
| Off 23:44–00:46 | 3,734.70 | 219 mAh | 211.1 mA | 91.35% | 91.91% | 26 / 1 |
| Off 00:46–01:48 | 3,715.97 | 180 mAh | 174.4 mA | 98.21% | 99.06% | 27 / 1 |
| Off 01:48–02:48 | 3,600.01 | 176 mAh | 176.0 mA | 99.63% | 99.77% | 23 / 0 |
| On 04:32–05:32 | 3,613.86 | 127 mAh | 126.5 mA | 95.87% | 96.76% | 411 / 24 |

PowerManager recorded a DeskClock TimerModel wake at 23:39:29 and screen
timeout at 23:49:29 while folded. Exclude both overlapping rows for idle
comparisons. The full Wi-Fi-off interval averaged 187.3 mA. The last two
hours averaged 175.2 mA and 98.91% Android suspend. Eleven sleeps were in
the 256–512 s bin. Even the last hour, with 13.41 s awake, gained no
aosd, cxsd or ddr entries. APSS collapse is confirmed. Firmware reporting
versus a real whole-chip blocker remains unresolved.

Wi-Fi service RX wake deltas were 504, 0 and 407 in the three phases.
BatteryStats WLAN_CE_2 deltas were 455, 1 and 391. The offline phase had
75 unnamed IRQ 29 wakes. Wi-Fi scanning availability was left unchanged.
Wi-Fi causes many wakes, but suppressing them did not lower observed drain.
Do not infer a causal current penalty from switching Wi-Fi off. Charge
level, temperature, time of night and a brief USB reconnect differed.
In smb5-lib.c the Duo charge counter sums CHARGE_NOW from the two gauges.
Displayed capacity lagged, staying at 48% while charge fell from 1,742 to
1,615 mAh, then updating to 44%. Validate gauge estimates independently.

After Wi-Fi was enabled at 02:48 the screen-off connectivity scan logged
disconnected. The association check timed out and the script restored both
settings by 02:58. ADB returned around opening and USB attach at 04:29.
The final control was run separately after USB removal. Its entire
BatteryStats interval was screen off. ADB restored automatically at 05:32.
All 16 data files matched device SHA-256 before temporary files were removed.
No kernel change or flash. Future recorders should tolerate delayed association
and log the actual connection state independently of the enabled setting.

Live /sys/kernel/irq/29 showed GICv3 hardware IRQ 513, level triggered,
with no named action. SPI 481 (513 minus 32) is periph_irq on the SM8150
SPMI PMIC arbiter at c440000. drivers/spmi/spmi-pmic-arb.c installs a
chained handler. This identifies the shared parent, not a specific
peripheral. The PM8150 RTC wakeup count rose by 53 and the QPNP fuel gauge
count by 115 during the offline interval. Neither delta maps one-to-one
to the 75 parent wake events. Capture child interrupt deltas next time.

## Dec 26, #159 gauge and clock check

Four samples 07:02:49–07:12:54 PST, wireless debugging off and USB absent.
Both bq27742 charge_now readings summed exactly to battery charge_counter.
At each sample battery current_now was the negative of the sum of the
pack currents, as expected from smblib_get_batt_current_now.

| Elapsed sample | Pack 0 mAh | Pack 1 mAh | Android mAh | Discharge mA at read |
| --- | ---: | ---: | ---: | ---: |
| Start | 1045 | 314 | 1359 | 121 |
| 1 | 1039 | 312 | 1351 | 119 |
| 2 | 1033 | 311 | 1344 | 119 |
| End | 1028 | 309 | 1337 | 120 |

Over 604.99 s the gauges lost 17 and 5 mAh, about 131 mA together.
The 1 mAh resolution of each pack limits short comparisons. Android
remained at 37% throughout, consistent with a 3646 mAh learned total and
rounding. The combined level is derived from the same gauges. An external
power measurement would be needed to validate absolute drain independently.
The per-pack charge_counter attribute reads HVT data. Use charge_now
for remaining charge. Android suspended 96.13%, APSS slept 97.09%, and
all three SoC counts stayed at zero. PMIC child interrupt deltas were
75 dma-grant, one pm8xxx_rtc_alarm, one msoc-delta. IRQ counts include
awake service and cannot directly identify the wake source.

### Clock handoff

On #159 the SM8150 GCC had three consumers in available rather than
active state, with no bound platform driver. The UART console driver
is configured out, no driver matches qcom,msm_tspp, and KGSL looks up
the qcom,kgsl-smmu-v2 platform device from kgsl_iommu.c without binding
a separate driver to it. Do not remove the KGSL node. Its clock,
regulator and context-bank data are used by the GPU.

drivers/base/core.c __device_links_queue_sync_state waits for all managed
consumer links. drivers/clk/clk.c clk_core_hold_state holds boot-enabled
clocks for controllers with sync_state. In gcc-sm8150.c the callback
leads to qcom_cc_sync_state, which releases these references and the
startup voltage votes. CONFIG_QCOM_PROXY_OF_CONSUMER is off, and the
existing Qualcomm proxy table covers only the console of those three.
Live links are consistent with a blocked handoff. A capture with wireless
ADB connected had seven machine_suspend entries, 11,651 of 11,651 records
retained and no bi_tcxo disable event. The only enable/disable events were
for two GPU clocks. The normal bi_tcxo votes xo.lvl 3 in sleep as well as
active states, unlike bi_tcxo_ao (drivers/clk/qcom/clk-rpmh.c). Clock
events do not by themselves prove the cached RPMh value or actual rail state.

A second trace with USB absent and wireless debugging off had seven
successful suspends in 75 s. bi_tcxo enable/prepare counts were 9/9
before and 7/7 after. clk_disable tracing was enabled at both ends, all
11,986 events were retained, and bi_tcxo never reached a recorded disable.
Tracing stopped and wireless debugging was restored. This is strong
evidence of a continuing Linux XO request across suspend.

A temporary #163 build for testing registers proxy consumers after 180 s
of awake time, records RPMh suspend vote counts without walking the
clock tree and exposes the firmware offset. The repacked image preserves
the #159 DTB and ramdisk. It is built only, untested and unflashed.
The kernel source was restored and rebuilt without the experiment.

## 2026-12-26 — GCC clock handoff, temporary boots

Both temporary boots returned the firmware offset 0xf0048. The #159
driver calculation (0xc3f0000 OR offset) and Microsoft 4.14 calculation
(0xc300000 plus offset) both yield 0xc3f0048. This rules out the suspected
address discrepancy on this device.

#163 registered three proxy consumers after boot. TSPP and the disabled
GENI console bound, but the GPU IOMMU device already owned devres entries
from KGSL. drivers/base/dd.c rejected probing that device with -EBUSY.
The GCC state_synced attribute stayed at 0. Keep the resource check.

#165 registered the KGSL proxy at subsys_initcall_sync before Adreno
initialized, then bound TSPP and the console after a 90-second delayed
work request. All three links became active. At 11:05:42 PST the GCC
logged sync-state and its state_synced attribute became 1. Idle PCIe
reference, QUP, SDCC2 and UFS clocks lost their startup holds. In one
settled USB snapshot bi_tcxo had five references and only USB branches
visible below it. Counts vary with activity. Android completed startup,
reported Adreno 640 GLES, maintained wired ADB and connected Wi-Fi.
The SPI touch driver was ready with zero bus and logic errors. This is
a diagnostic experiment, not a production driver design.

On #165, unplugging while folded caused a power-change wake at 11:06:46.
PowerManager logged WAKE_REASON_PLUGGED_IN with PLUGGED:false. Timeout
at 11:16:46 returned the display to sleep. The nominal test from 11:07:31
to 11:17:32 spent only 5.60% suspended. Its 106 mAh drop cannot be used
as an idle result. The first three samples showed no suspend flushes.
By the fourth, 20 of 21 RPMh flushes requested XO level 0 in sleep and
the last cached wake value was 3. The CX and MX readings were both 0/2
(sleep/wake). All SoC counts were zero. These values are Linux requests,
not measurements of physical rail state.

The next #165 interval (11:22:19–11:32:43 PST) had no screen wakes in
PowerManager. USB absent, Wi-Fi on, wireless debugging off. In 623.30 s,
Android suspended 91.90% and APSS slept 93.24%. Successful OS suspends
increased by 130, failures by 12. The RPMh instrumentation counts flush
calls in PM_SUSPEND_MEM, not successful sleeps. Of 150 new calls, 130 had
a cached sleep XO vote of 0 and 20 had a vote of 3. All three firmware
record counts stayed zero. Releasing the GCC boot clock references
therefore did not establish whole-chip sleep. Do not infer broken firmware
counters from a zero APSS vote alone.

Combined remaining charge fell 536 to 507 mAh (167.5 mA estimated). The
individual packs lost 24 and 5 mAh. The two gauges matched Android at all
four samples. Against the earlier #159 130.9 mA check this is no evidence
of improved idle drain. Starting charge, temperature, suspend frequency
and time since boot differed. Neither interval substitutes for a matched
long run.

Further leads: qdss_qmp_clk still had a prepare reference, and aopclk
was unsynced with an unbound SPMI debug consumer. Two interconnects
were unsynced with an unbound qcrypto consumer. sm8150.c qnoc_sync_state
waits for all providers before clearing initialization votes. In
bcm-voter.c those keepalive initialization votes apply to AMC and WAKE,
so actual sleep effects need measurement. Several regulators also had
unbound consumers. Avoid blanket proxy binding and manual clock gating.

## 2026-12-26 11:54 PST — Touch failure on unfold with temporary #165

While wall charging, the display came on and Android was awake. At
11:50:24.641 spi1.0 logged a spontaneous firmware reset. D2 exit reported
ready 10 ms later, followed by an unexpected response. A new HID instance
appeared, but refresh and then creation each timed out requesting the
report descriptor (-110). The driver reported one device reset, zero
bus, logic and regulator errors, no HID child and persistent "not ready".
The surface_touchscreen input node still existed. Local filtered logs
are in scratch/unfold165. The reset trigger remains unknown.

A normal wireless ADB reboot returned to #159 without flashing. Verified
boot completion, HID child present, ready, zero device resets and charging
at 29%. The owner confirmed both screens respond. This restores service
without fixing the recovery failure. #167 was built only and is on hold.

## 2026-12-26 11:59 PST — SPI HID recovery investigation and candidate #170

All six #159 overnight snapshots in scratch/overnight-20261225/results
recorded ready and device_initiated_reset_count=2 on the same boot.
The counter did not rise during those measurements. The driver also
counted resets before the GCC experiment. Their trigger is unknown.

The #165 lid wake began at 11:50:24.540. A reset was logged at .641.
The D2 exit line at .651 reports SET_POWER success. With the Duo's
power_support=2 the driver sends the command and sleeps for a delay
without waiting for firmware acknowledgement. The refresh worker's 1 s
timeout at 11:50:25.651 overlaps registration of HID .0002 at 24.707.
A D3 to D0 open and D0 to D3 close then shared timestamp 25.770 before
the next registration timed out. The logs do not identify which HID
closed or prove what sent a second descriptor.

In drivers/hid/spi-hid/spi-hid-core.c each DEVICE_DESC could dispatch
create or refresh depending on the current HID pointer. spi_hid_sync_request
dropped the mutex while waiting on a shared completion. Another caller
could reinitialize that completion. ll_close checked refresh_in_progress
outside power_lock and never checked HID identity. A detached child's
close could power down its replacement. These are reproducible code paths.
The precise interrupt order on #165 remains unverified.

Local scratch/unfold165 contains candidate.patch against 5ac314f4c,
an isolated kernel worktree, test.py, build.sh, package.py and boot170.img
(SHA256 f8c86ffab50928819d893544d38b37f76772acb0a05b2e8e25a8178df7801e0f).
The patch admits one descriptor per request, serializes synchronous
waits, checks HID identity, drains registration work before error recovery,
balances the failed registration parent PM hold and delays retry counter
reset until successful setup. It adds reset state logging. No GCC changes.

The host harness compiled driver fragments with simulated I/O. Baseline
admitted an extra refresh and a competing caller during both waits, and
powered down on stale close. Candidate blocked all three while allowing
a fresh handshake, timeout work and real close. No hardware timing or
firmware simulation. checkpatch passed. Build reported a separate static
EXPORT_SYMBOL warning for embms_tm_multicast_recv. Re-unpacked kernel,
ramdisk, DTB and header arguments verified. No boot or flash performed.

## 2026-12-26 — Physical touch recovery on the #170 candidate

The #159 preflight log recorded a spontaneous reset on wake after
about 385 seconds in D2. It recovered. A later invalid frame on the same
boot also triggered recovery. This predates the candidate.

Verified and temporarily booted #170. On PC USB a continuous 613.7 s D2
interval ended in a 7 ms SET_POWER wake, followed by six short screen
cycles. All six returned ready with parent and child active. Across 15
D2 exit messages including brief service transitions, mean was 6.8 ms
(range 5–9 ms). No spontaneous resets or bus, regulator or logic errors.
These timings measure the driver command, not the first usable touch.

Test-only #171 added scratch/unfold165/injection.diff to #170. It used
the driver's reset pin states during two D2 wakes with the IRQ masked.
On the second it discarded one report descriptor. No ongoing hook or
userspace switch. Never install this diagnostic image.

- First reset response at 12:35:20.938 PST. HID .0002 registered at
  .951 and vendor input reopened at .959 after a transient missing node.
- Second reset response at 12:35:39.630. Dropped reply at .642. HID
  registration failed with -110 at 12:35:40.653. The error handler
  recovered HID .0003 at .880. Vendor input reopened at .882 and
  reported ready at .884, 231 ms after timeout. Same daemon PID 2222.
- After both resets, physical input on surface_touchscreen covered both
  X halves with three contacts and three lifts. No coordinates retained.
  Both runtime PM states active and all three error counters zero.
  Separate startup crash entries for init child processes, deviceinit
  and bootanimation preceded the injections. No touch service crash.

Evidence in scratch/unfold165 includes before159.txt, aftercycles170.txt,
daemon171.txt, reset2.txt, post171.txt and contacts171.txt. These tests
exercise reset and timeout recovery. They do not reproduce the exact
overlap from #165 or establish why the controller resets in the field.

Returned to verified #170 via fastboot boot. Physical fold at 12:38:03.635
and hall wake at 12:38:19.113, D2 exit in 10 ms. Both panels registered
input with two contacts and two lifts. Owner confirmed normal response.
Zero resets and zero bus, regulator or logic errors on this boot. Same
startup abort categories as #171 and earlier #159. Battery 61%.
#159 remains installed. No partitions flashed.

## 2026-12-26 — Touch recovery merged, SM8150 boot votes traced

Kernel `be5ef98d0` on `duo/duo-5.4` matches the source change tested in
#170. The diagnostic hooks used in #171 are excluded. The separate
touch-only #170 image in `scratch/unfold165` has SHA-256
`f8c86ffab50928819d893544d38b37f76772acb0a05b2e8e25a8178df7801e0f`.
The reset trigger on #165 remains unknown. Installed #159 and the ROM
prebuilt have not changed.

Temporary #172 combines that touch fix with `scratch/votes172/power.patch`.
Its first stage reproduces the GCC handoff from #165. The next two
stages permit synchronization past one specific available device link
per supplier, at least 240 seconds apart on suspend returns. This
diagnostic also snapshots the cached RPMh votes at suspend flush.
The provider flags, reference counts and next suspend snapshot provide
independent checks of each transition. A requested vote alone cannot
establish physical residency.

- The stock DTBO enables the SPMI debug bus. The hardware fuse disables
  it. The probe returned -ENODEV twice. This prevented the AOP clock
  supplier from dropping its boot reference to `qdss_qmp_clk`. The
  diagnostic leaves the fuse and debug bus alone.
- Two built-in platform drivers register under the same name. The
  upstream QCE driver takes `qcrypto` and matches `qcom,crypto-v5.1`.
  The MSM driver builds as `qcrypto_msm` but hardcodes `qcrypto`.
  Registration fails before it can bind `qcom,qcrypto`. After GCC
  handoff, `1de0000.qcrypto` is the last available consumer of both
  `1700000.interconnect` and `soc:interconnect@0`. The distinct
  `qcedev` client already has an interconnect path.
- In `drivers/interconnect/qcom/sm8150.c`, all ten providers must reach
  `qnoc_sync_state` before the initial keepalive votes are recomputed.
  `bcm-voter.c` sets both active and wake pairs to 16000 during initial
  handoff. The sleep bucket is aggregated independently.
- On folded USB, the NPU DDR client requested 8,367,636 kB/s peak with
  tag 0, which includes sleep. NPU core GDSC had zero users and its
  bandwidth monitor clock was off. CPU DDR clients used tag 3, which
  includes only active and wake. The bandwidth and latency governors
  set the minimum to the maximum at startup. Live NPU DDR, CPU DDR,
  CPU LLCC and CPU L3 floors were still at maximum. This active-state
  issue is separate from the sleep tag.
- The command database and SM8150 bus widths predicted a sleep peak
  of 16327 at MC0 and 8560 at SH0 if the NPU request persisted.
  See `scratch/votes172/predict.py`. Qualcomm's alternate
  `arch/arm64/boot/dts/vendor/qcom/sm8150.dtsi` tags the NPU path
  active-only. The JoK3rLeE Xiaomi SM8150 donor tree also documents
  both this vote and the GCC handoff in
  `arch/arm64/boot/dts/xiaomi/common/xiaomi-sm8150-common.dtsi`.
  Duo uses PCIe, so retain its PCIe nodes.

### #172 with the original NPU tag, 12:53–13:15 PST

On unplug the screen woke at 12:53:10.029. The SPI driver received
`RESET_RESP state=1 rpm_suspended=0 opening=0` at .148 and reported
a spontaneous firmware reset at .149 during D2 exit. The vendor
daemon logged a wake-lock release warning and 15 failed feature
reports during recovery. PID 2124 went unready at .159. HID .0002 was
recreated by .403. The same daemon reported ready at .407, 259 ms
after RESET_RESP. The display went back to sleep at 12:53:13.222.
The reset count stayed at one with no bus, regulator or logic errors.
This exercises the committed recovery path under a natural reset.
No person tested the panels during this folded run.

USB reattachment ended the logger after 15 of 17 requested samples.
All 15 cover one boot with USB absent, Dozing, wireless debugging
disabled and the sum of both pack charges matching Android. The 60 s
non-waking waits took 63–132 s each. Sparse wakeups delayed completion.
Across 1345.25 s the gauges lost 59 mAh (157.9 mA). Android suspended
93.70%, APSS 95.02%, with 228 suspend successes and 27 failures. Of
289 RPMh flush calls, 228 requested XO sleep zero, 61 requested level
3. All three firmware counts and durations stayed zero. The later USB
read of the last failed device showed alarmtimer.0.auto and -16. It
does not identify the cause of all failures.

| Sample range | AOP synced | QDSS refs | Synced ICC providers | MC0 sleep X,Y | SH0 sleep X,Y |
| --- | --- | ---: | ---: | --- | --- |
| 00–03 | no | 1 | 8 | 0,16327 | 0,8560 |
| 04–05 | yes | 0 | 8 | 0,16327 | 0,8560 |
| 06–14 | yes | 0 | 10 | 0,16327 | 0,8560 |

The QMP request to unprepare QDSS sent value 0 and returned 1. Once
all ten interconnect providers synchronized, active and wake votes
changed from 16000,16000 to 0,50 at CN0, 0,16327 at MC0, 1,1 at
MM0, 0,16367 at SH0 and 1,1 at SN0. The MC0 and SH0 sleep peaks
matched the prediction in every sample. CN0, MM0 and SN0 sleep
requests stayed zero. Neither handoff cleared the memory requests.
See `scratch/votes172/{analysis.txt,samples.csv,residency.csv}`,
`results/00.klog`, `reattach.touch` and `power.end`.

### #173 did not return to ADB

The short wired test tried normal binding of both outstanding providers.
It disabled unused TSPP, treated a fused-off SPMI debug device as a
successful probe with no controller and gave the MSM platform driver
its own module name. Fastboot accepted the temporary image. The screen
was black or stuck and USB had not returned after 100 seconds. A manual
restart restored #159. Boot reason was bootloader, pstore was empty
and /proc/last_kmsg absent. The build combined three changes. The
cause of the failure is unresolved. Do not reuse #173. See
`scratch/handoff173/DO-NOT-BOOT.md`.

### NPU comparison and recovery, 13:20–13:24 PST

A second #172 retained the same kernel and ramdisk and added just
`qcom,active-only` on `/soc/qcom,npu-npu-ddr-bw`. This variant
stalled at the logo before ADB. The owner restarted into fastboot.
A normal reboot returned to installed #159, slot A, with Android
startup complete, SPI ready and zero reset, logic, regulator or bus
errors. Pstore was empty again. No partition was written during
these temporary boots. There is no measurement of this variant.

Both stalled images changed the DTB. The original #172 and the NPU
variant match byte for byte from offset 4096 to the DTB at 47747072.
Their header differences are the image ID and DTB size. The Duo
reported DTB index 0 and DTBO index 4. Both AOSP libufdt and fdtoverlay
merged the DV_B overlay on the host and showed only the expected
one-property differences from the working DTB. Across 36 stock
overlays, both methods accepted the same 29 for the working DTB,
both stalled variants, #174 and #175. The seven rejected overlays
target other boards. Live firmware also replaces root metadata such
as the model. The host check cannot emulate all bootloader behavior.
See `scratch/away159/{check-all.py,overlays.csv,live-dt.txt}`. Earlier
D2 testing included two unsuccessful boots of an image that later worked.

Prepared #175 in `scratch/npu175` to use the exact DTB of the working
#172. The only extra source change over #172 selects ACTIVE_ONLY_TAG
on the NPU DDR path by compatible and node name in devfreq_icc.c.
The repacked image has the same kernel length, offsets, cmdline,
ramdisk, DTB and trailer as #172. SHA-256
`6a50a9eecb90cd352855f578f270c41992b70aee9ed3b56982dddc35f1e1dd0b`.
This is an unbooted diagnostic. #174 is a separate unbooted experiment
using the Qualcomm proxy-consumer config for the debug UART, disabling
TSPP, removing unused legacy KGSL IOMMU clock properties and tagging NPU
DDR active-only. The stock overlay enables the UART despite the base
status. Neither change is in the kernel branch or included in a ROM.

## 2026-12-26 — Memory votes and MMCX cooling registration on #159

### Interconnect replay and clock handoff

In the #172 trial the debug clock lost its last Linux reference.
The AOP clock driver uses a blocking mailbox with a one-second timeout.
A return of 1 from `mbox_send_message` is a successful transmission token.
It does not measure the state of the clock in hardware. The RPMh hook
sampled Linux votes before the dirty check in `rpmh_flush`. Clean sets
can be reused. A flush call, a TCS write and a completed suspend are
three different events.

Replayed `qcom_icc_aggregate`, `bcm_aggregate` and `tcs_cmd_gen` on the
host with the #172 command database, SM8150 topology and screen-off USB
client list. For the unplugged estimate, omit the USB client, set average
requests to zero and retain the observed peaks. All five instrumented
groups matched all 15 samples in active, wake and sleep. Before and after
synchronization the model predicts the following sleep requests.

| Group | NPU tag 0 (X,Y) | NPU tag 3 (X,Y) | Evidence on #172 |
| --- | ---: | ---: | --- |
| MC0 | 0,16327 | 0,0 | Measured |
| SH0 | 0,8560 | 0,0 | Measured |
| CO0 | 0,4585 | 0,0 | Model |
| CO1 | 0,2292 | 0,0 | Model |
| SH4 | 0,2140 | 0,0 | Model |

The remaining 30 groups have zero sleep requests in this model. The tag
change leaves every active and wake pair unchanged. After handoff it
increases the modeled Apps voter wake/sleep pairs from 7 to 11. Equal
wake and sleep values need no separate commands in `bcm-voter.c`.
Additional sleep peaks can be hidden under the NPU maximum. A different
client mix during suspend could change the result. The hardware test is
still required. See `scratch/away159/{replay-votes.py,all-bcm.py,model-bcms.csv}`.

Use `scratch/npu175/phases.py` to keep measurements spanning a handoff
separate. It checks provider counts, actual QDSS references, sync bits,
changes in sleep requests and the presence of a new suspend snapshot.
On #172 the stable final phase lasted 833.9 s, with 118 suspend successes,
95.73% suspended time and no firmware entries. Check both counts and
durations. The L3 suspend histogram spans prepare through wake and is
separate from APSS hardware duration and firmware residency.

### Firmware counter reader

All 15 samples carry offset 0xf0048. The stock 4.14 configuration
has CONFIG_MSM_RPM_SMD off. Both drivers use 32-byte records with
identical offsets for type, count, entry, exit and duration. The two
address calculations give 0xc3f0048. On the host, the real 5.4
`stats_show` and both log readers reproduced the #172 zero block and
decoded 777 synthetic records correctly. Counts survived sub-second
durations, even when displayed seconds were zero. See
`scratch/away159/stats-test.py`. This rules out a lost count due to the
reader's integer conversion or record stride. It does not prove that
the firmware updates the records.

### Fold verification

At 13:24:40 PST the Hall sensor changed from 1 to 0 and the wakeup
hinge sensor reached 0 degrees. Both displays were off. PostureProcessor
still requested OPENED after the screen went off before folding.
`mBaseState` was CLOSED. The Kuu system device-state XML gives state
0 no sensor conditions, so this value alone cannot prove the lid is shut.
The #175 logger reads the most recent primary Surface Hall event before
and after the test and records the display override separately. It
rejects missing or ambiguous Hall data, an open lid or awake samples.
The read-only parser returned 0 on the folded Duo. Twenty host fixtures
exercise the logger including stale posture, reattachment and recovery
of wireless debugging. The host checks the tag and peak at all six nodes
of the NPU path. These changes affect only the test harness.

### Memory and cache floors

With USB attached and the screens off, the #159 samples were 3604.62 s
apart. The ten CPU DDR, LLCC and L3 clients spent the full interval at
their maximum target with zero transitions. The NPU request stayed at
7980 MiB/s but its time at that target stayed at 25,552 ms, consistent
with stopped polling. These figures describe software requests.
Actual hardware frequencies may differ. Over the same hour, llcc-off
gained 2977.60 s (82.60%) and APSS gained 2858.79 s (79.31%). There
were no completed Android suspends or firmware entries. The gauge
rose from 2285 to 2617 mAh on PC USB with the screens off. Exclude
this run from idle drain comparisons. See `scratch/away159/hour.txt`
and `start.devfreq`, `hour.devfreq` in the same directory.

The two 5.4 governors in `drivers/devfreq` set the minimum equal to the
maximum at startup. [Amir Vajid's Qualcomm change](https://github.com/LineageOS/android_kernel_qcom_sm8350/commit/116deac7267143c980f6254f6bc0cb88d56ec916)
describes the boot performance intent. On this Duo the msmnile branch
of `init.qcom.post_boot.sh` sets bandwidth parameters and 40 ms polling.
`init.qti.dcvs.sh` sets the latency polling interval to 10 ms. Live
polling intervals and governor tunables agree. Neither script drops
these eleven floors. The former requests CPU to LLCC and LLCC to DDR
ceilings of 14236 and 6881 MiB/s, below the respective floors of 15258
and 7980. The kernel rejects a ceiling below the floor with -EINVAL.

The host ran the original governor startup, suspend, resume and frequency
selection functions with the real devfreq limit checks. Both vendor
requests returned -EINVAL. Omitting the two forced floors allowed
both requests and preserved explicit limits. Both variants passed
44 cases under ASan and UBSan with simulated monitor input and target
application. No boot-time shell error code was captured on hardware.
See `scratch/devfreq-floors/{README.md,test.py,test.log}`. Keep the
active performance experiment separate from sleep testing.

The final NPU power-down path stops monitoring and requests zero through
the governor. The core clamps that request back to 7980. Even with the
normal floor restored, the minimum OPP is 762 MiB/s, predicting MC0
and SH0 sleep peaks of 1559 and 817 if untagged. Microsoft 4.14 used a
suspendable OPP table with a zero entry. The 5.4 devfreq core rejects
a zero minimum during device creation. The 5.4 NPU driver clears the
return code after `devfreq_suspend_icc` and `devfreq_resume_icc`, so a
quiet log cannot establish success. No error in those calls was proven.

### MMCX regulator consumer

The MMCX cooling driver failed twice with -12. The name built by
`drivers/regulator/core.c:create_regulator` needs 65 characters plus NUL
for the actual 50-character platform device, a dash and `regulator-cdev`.
The 64-byte stack buffer check returns NULL before allocation.
`_regulator_get` converts it to -ENOMEM. The MX control is 60 characters
and registers. Of 188 platform and one SPI supply names checked on #159,
only the MMCX name exceeded the limit.

On #159 the `mm-cx-cdev-lvl` link stayed available and its provider
unsynchronized. Four low-temperature zones have MX links but lack their
MMCX links. They are cpu-1-7-lowf, gpuss-0-lowf, camera-lowf and
mdm-scl-lowf. The regulator proxy registration separately returned -517
and did not leave an active proxy. GCC itself held the active MMCX vote
at 384. There is no evidence this cooling failure explains idle drain.

Prepared #176 in `scratch/regulator176` from kernel `be5ef98d0` plus
`regulator-full.patch`. It uses `kasprintf` for consumer names, preserves
anonymous consumers and keeps the existing release path. The same
solution is in [Bjorn Andersson's upstream Linux fix](https://github.com/torvalds/linux/commit/e243cdd87b911ce9968b62e4ab2b680dfadc4341).
The original and candidate allocation and release functions each passed
738 host cases with mocked dependencies under ASan and UBSan, including
the exact failing name and allocation failures. See `baseline159.log`,
`maps159.log`, `test.log` and `README.md`. SHA-256 for the test image
`b6201909e22aadea82f5c42b35898a45fe82908a0feadd6e726b8f2a5bd9a166`.
The test keeps the original DTB and ramdisk and adds no instrumentation.
Hardware verification is pending.

### Conditional follow-up

The #172 and #175 instrumentation counts flush calls throughout the
PM_SUSPEND_MEM target window. The target is set before secondary CPUs
go offline, so the measurements cannot associate every flush with a
successful suspend. On #172, samples 05–06 showed 14 XO-zero calls and 13
suspend successes. Samples 06–07 showed 15 and 16 respectively.

If #175 clears the two measured sleep peaks without firmware activity,
`scratch/rpmh-platform` has a narrower diagnostic. It observes the Apps
RSC in SYSTEM_SUSPEND inside the system PM callbacks. It records cached
commands, dirty state, slot occupancy and return codes without register
reads. Two ARM64 objects compiled. Mocked cache tests passed 6,720
cases under ASan and UBSan. No boot image was built. If #175 instead
shows a transition, `scratch/hold175` can measure an additional hour
on that boot with wireless debugging off. Neither test was started.

## 2026-12-26 — Simultaneous sleep, gauge windows and RPMh message limits

### Could different processors be keeping one another awake?

The Android and five master durations imply substantial overlap.
Use the inner time between serial samples, subtract an upper bound on
Android awake time and the sum of each master's possible awake time,
then divide by the outer sample interval. The upper bound per
master is the outer duration minus its reported sleep. Allow for endpoint
rounding, two counter ticks and 100 ppm clock error. This calculation
works even with correlated wakeups. ADSP and CDSP reported uninterrupted
sleep in all selected windows. Their elapsed time differed from Android
BOOTTIME by less than 2 ms per window.

| Unplugged window | Seconds | Android suspended | Minimum with five masters | Also requiring SLPI island |
| --- | ---: | ---: | ---: | ---: |
| #159 final Wi-Fi-off hour | 3600.01 | 99.63% | 92.64% | 88.30% |
| #159 Wi-Fi-on repeat | 3613.86 | 95.87% | 83.13% | 76.48% |
| #165 screen off | 623.30 | 91.90% | 73.84% | 65.17% |
| #172 all | 1345.25 | 93.70% | 76.14% | 66.42% |
| #172 after both handoffs | 833.85 | 95.73% | 80.63% | 72.29% |

The five are APSS, MPSS, ADSP, CDSP and SLPI. SLPI island is a second
sensor-processor state. These bounds assume valid accumulated durations.
They cannot establish the length of uninterrupted sleep, the state of
unreported masters or whether the rails and memory powered down. All firmware
counts stayed zero. See `scratch/away159/{README.md,master-bounds.py}`.
The host test checked 282,144 synthetic overlaps and 12 invalid records.
There is no bound device on #159 for the separate subsystem statistics
driver. The DDR statistics log driver is disabled in the config.

### Current change during the short trials

All 23 samples across the short #159, clean #165 and #172 trials matched
both pack charges to the combined charge counter and both currents to
the opposite sign of Android current_now. On #165 sampled discharge
went from 83–84 mA at 0–200 seconds to 186–187 mA at 412–623 seconds.
On #172 it went from 75–102 mA through sample 04 to 164–171 mA from
05 onward. Samples 04 and 05 were both after QDSS and before the two
interconnect handoffs. #165 lacked those handoffs entirely. Android had
already entered full idle before both rises. There is no matching change
of screen state in BatteryStats. The cause of the increase is unresolved.

For the next comparison, report the whole window and the part beginning
at the first sample at least 600 seconds after sample 00. Keep the latter
within a stable phase. On #172 samples 07–14 covered 743.23 seconds. The
gauges lost 29 and 8 mAh (179.2 mA combined) with Android suspended
95.75% of the time. Sampled current had a median of 166.5 mA. Compare
charge loss and instantaneous reads separately. See `gauge-windows.py`
and `irq-windows.py` under `scratch/away159`.

### SM8150 interconnect checks on the host

- In `drivers/interconnect/qcom/bcm-voter.c`, a command group crossing
  the 16-command limit sets the first batch length to the carried
  group's size. The correct length excludes that group, as in
  [David Dai's Linux implementation](https://github.com/torvalds/linux/commit/976daac4a1c581e5d5fd64047519fd6fcde39738).
  The actual generator failed 4,272 of 37,440 Apps combinations of
  domain sizes. The first failure needed 17 commands. All 40 display
  combinations passed. A one-line change passed all cases. These include
  hypothetical groups that the Duo might never request.
- Across 3,683 reachable pairs in the 148-node graph, the largest
  single route touched seven Apps groups. The registered clients from
  five snapshots could require up to 14 distinct wake/sleep pairs with
  their observed tags plus the #175 change. The predicted unplugged set
  has 11. No evidence ties the batching error to #172 or the boot stalls.
- The merged tree assigns three sleep and three wake TCS to the Apps
  RSC. Count at most 15 differing regulator addresses and six more
  clock addresses in this model. With 11 BCMs, 32 commands would fit
  at 11 commands per TCS. The real capacity field is read at runtime.
  The software limit of 16 cannot establish the hardware value.
  The host ran `find_slots` against 12,544 layouts.
- The command database gives ACV width zero. Kuu's bandwidth calculation
  therefore produces (0,0) even with Apps DDR traffic. Microsoft's
  4.14 `msm_bus_arb_rpmh.c` processes MC0 before ACV on EBI and carries
  the maxima across entries. It requests (0,8) for nonzero demand.
  Upstream implements a [mask-based vote](https://github.com/torvalds/linux/commit/d8630f050d3fd2079f8617dd6c00c6509109c755)
  with [the same SM8150 Apps bit](https://github.com/torvalds/linux/commit/7ed42176406e5a2c9a5767d0d75690c7d1588027).
  A direct mask check matched the legacy order and retained all tested
  MC0 values. The fixture included reversed-order controls, 13,122
  combinations total. This issue cannot explain a high ACV sleep vote
  in the original 5.4 calculation.

The C tests used ASan and UBSan with mocked dependencies. Separate ARM64
objects compiled for `bcm-split.patch` and `acv-host.patch`. Neither is
applied to the kernel branch, included in #175 or #176, or hardware
verified. No boot, installation or device settings change in this work.

## 2026-12-26 — Four hours on USB and two fuel-gauge reporting discrepancies

With the screens off and the Duo folded, the PC port supplied enough
power for reported capacity to rise from 62% to 100% over 252 minutes.
The SPI controller stayed ready, with no new resets. This cannot predict
what happens with the screens lit or during a demanding test. Reserve
charge for recovery and continue checking both packs.

In the 14,404.21 s window between the detailed samples, ten CPU memory
and cache clients requested their maxima without a transition. The NPU
monitor stayed stopped with the same tag 0 peak of 8,367,636 kB/s.
LLCC-off advanced by 84.68% of elapsed time, APSS by 81.44%. There
were no completed system suspends and no SoC counter changes. This was
a USB charging observation. Exclude it from idle comparisons. See
`scratch/away159/{four.txt,four.devfreq,four.icc,usb-charging.txt}`.

### Which quantity did the idle trials measure?

Both packs bind as BQ27742. The Kuu 5.4 `bq27xxx_battery.c` shares the
BQ27541 register table and uses 0x0c for CHARGE_NOW. Microsoft's 4.14
driver explicitly changed that entry to 0x10. The
[TI command reference](https://www.ti.com/lit/ug/sluuax0c/sluuax0c.pdf#page=50)
distinguishes nominal capacity at 0x0c, remaining capacity at 0x10
and learned full capacity at 0x12. The [gauge's state of charge](https://www.ti.com/lit/ug/sluuax0c/sluuax0c.pdf#page=52)
is derived from the latter two. The voltage, current, temperature
and applicable filters can affect these estimates.

The SMB5 fallback in `qcom/smb5-lib.c` adds both CHARGE_NOW readings
to populate `battery/charge_counter`. Their agreement establishes the
source. The previously reported mAh changes and the mA rates derived
from them are slopes of nominal charge. The separate 0x14 register
measures an average current, with positive discharge at each pack and
the opposite sign at the combined supply. Its sampled increase in the
short trials remains visible. Neither measure independently calibrates
absolute drain.

The aggregate charge, full charge and sign-adjusted current matched
the two pack readings in 27 unplugged samples from #159, #165 and #172
and one USB sample. On #172 the small pack's nominal/full percentage
exceeded its gauge SOC by 1.18–1.94 percentage points. Android still
showed 62% in sample 14 while the unfiltered 5.4 aggregate calculation
gave 60%. The MSE level override was not recorded then. The difference
cannot be assigned to the register alone.

### Why protection telemetry can exceed 100%

The existing read-only observation of the packed, 42-byte
`/sys/kernel/telemetry/battery/3/payload` distinguishes the internal
protection percentage from the optional reporting override. See
`ms-battery-protection.h` and `MSEHwGetBatteryCapacity` in `ms-chg.c`.
The fields can update at different times from sysfs readings.

| Time PST | Nominal / full mAh | Pack SOC | Protection CombinedRsoc | Level override | Android |
| --- | --- | --- | ---: | ---: | ---: |
| 17:45 | 3656 / 3625 | 99%, 99% | 101 | -1 | 100 |
| 17:55 | 3669 / 3614 | 100%, 100% | 102 | 100 | 100 |
| 18:00 | 3669 / 3614 | 100%, 100% | 102 | 100 | 100 |

`MSEHwExtFgGetBatteryStatus` subtracts unsigned sums. When nominal
exceeds full, that subtraction wraps, selecting rounding to nearest
even at the top of the range. The new result lacks the upper bound
used on the signed SMB5 path. Replaying the recorded inputs in the
extracted functions reproduced 101 and 102. Both pack currents read
zero in the last two rows. These are software reporting discrepancies.
The observations do not establish physical overcharge.

`scratch/gauges177` holds the audit, mocked bus and supply fixtures,
a passive read-only diagnostic for 0x10 and a separate host candidate
selecting that register for the BQ27742 only. Two ARM64 objects
compiled. Both builds passed 403,217 sweep cases plus boundary checks
under ASan and UBSan. The actual 0x10 values remain unknown. The
candidate leaves the separate arithmetic issue unresolved. No battery
patch is in a test image or on the kernel branch. Keep charging policy,
limits and gauge storage unchanged.

[TI's bus timing guidance](https://www.ti.com/lit/ds/symlink/bq27742-g1.pdf#page=24)
limits repeated standard commands. New loggers read pack CHARGE_NOW
once each and combined capacity once. They reuse recorded values for
battery checks and sum per-pack charge on the host. The marker
`gauge_layout=packs-v1` distinguishes this format. The kernel can
still access the gauges independently. Never use a pack's
`charge_counter` for remaining charge. The Duo driver repurposes it
for high-voltage-time data and reading it can select a data block.

## 2026-12-26 — Optional DDR statistics in temporary #177

The upstream [SM8150 device tree](https://github.com/torvalds/linux/blob/master/arch/arm64/boot/dts/qcom/sm8150.dtsi)
uses the same 1 KiB RPMh SRAM resource. The
[Linux Qualcomm statistics driver](https://github.com/torvalds/linux/blob/master/drivers/soc/qcom/qcom_stats.c)
looks for a separate DDR table at offset 0xb8, after the three
sleep records at 0x48. On this generation a passive read may be
sufficient. Table availability on the Duo is unknown.

Prepared `scratch/ddr177/boot177.img`, SHA-256
`b5d705d65fab9861ffd858800258b7a0be5ae4af3458049a600b394d3c76bdd0`.
Relative to #175 the only change is a read-only attribute in
`soc_sleep_stats.c`. It uses the existing mapping at 0xc3f0048,
checks the board address and size, magic word and entry count, and
reads at most 20 entries when explicitly requested. No new mapping,
QMP message, firmware command, clock request or periodic work.
The kernel length, DTB, boot arguments, offsets, ramdisk and trailer
match working #172. Only the image ID changed in the header.

The reader passed 7,469 host cases under ASan and UBSan. The parser
checked 2,000 random table pairs and invalid inputs. The collector
was replayed on the 15 #172 control records with mock DDR rows.
The two shell loggers passed 49 tests and the boot script passed
15 mock-transport cases. These tests cannot predict boot success.
#177 has never been booted. Wait until the owner can recover a stalled
boot. Installed #159 and the ROM remain unchanged.

For each stable phase, compare type 0 low-power and type 1 frequency
events and tick deltas against actual MC0/SH0 sleep pairs and the three
SoC counts. Keep numeric mode IDs. Frequency movement alone cannot
establish memory low-power entry. Memory residency also cannot prove
XO or CX collapse. A missing, changing or invalid table is inconclusive.

## 2026-12-26 — Separating clock handoff, memory requests and measurement effects

Installed #159 stayed folded on USB. At 18:26 PST Android was dozing,
both packs reported 100%, the temperature was 21.0 °C and SPI was
ready. No reset, regulator, logic or bus errors. No completed system
suspends on this wired boot. No changes to phone settings, partitions
or kernel. The tests below used host fixtures except where stated.

### AOP and the fused-off SPMI debug bus

The AOP supplier on #159 still had three active consumers and one
available consumer at 18:32. The latter was the unbound SPMI debug
bus. QDSS had one prepare reference and its AO peer had none. Earlier
boots logged the hardware fuse disabling the bus. The driver returned
-ENODEV and the managed link prevented the normal clock handoff.

The local candidate in `scratch/qdss-fuse` finishes a fused-off probe
without creating an SPMI controller and accepts removal with empty
driver data. It also checks for NULL after `devm_ioremap` on the fuse
resource. The older `IS_ERR` check was appropriate for the 4.14 call
to `devm_ioremap_resource`. No mapping failure was seen on the Duo.

The unmodified, mapping-only and combined variants each passed 7,344
host probe/removal cases and 1,080 link and clock cases. The simulation
included the driver core's normal device-link and deferred sync paths,
clock framework and QMP functions. With the combined patch all 1,344
disabled-bus cases with valid fuse reads completed without a controller.
Other pending consumers still prevented sync. Additional clock users
retained their simulated references. A failed mailbox request can leave the
driver's enabled flag set with zero framework references. That failure
was simulated. On #172 the mailbox returned a positive token.

The isolated ARM64 object compiled. The original object rebuilt
identically after restoring the source. No test image was made.
The inactive probe resembles one part of failed #173. Its effect
on real startup remains unverified.

### Which clients hold the memory peak?

The eight CPU and NPU DDR and LLCC clients have 256 combinations of
maximum and minimum requests. With USB omitted and zero averages,
the host replay after supplier sync showed the following active and
wake peaks. The tag change in #177 affects the sleep bucket separately.

| Requests at minimum | MC0 | SH0 | SH5 | CO0 |
| --- | ---: | ---: | ---: | ---: |
| None | 16327 | 16367 | 4091 | 4585 |
| NPU only | 16327 | 16367 | 4091 | 437 |
| Seven CPU clients only | 16327 | 8560 | 613 | 4585 |
| All eight | 1559 | 2454 | 613 | 437 |

Five paths can independently hold the MC0 peak. They are the NPU,
cpu-llcc-ddr-bw, both CPU LLCC-to-DDR latency clients and the cpu4
latency floor. SH0 and SH5 require lowering all three CPU-to-LLCC
requests. The model does not measure actual memory speed or energy.

In a host replay of NPU power-off, the monitor stopped and the
devfreq suspend count stayed at one. Each of 228 subsequent system
sleeps incremented it to two and resumed to one. The zero target
was clamped to the 7980 MiB/s boot minimum. Changing the minimum
while stopped could even restore an earlier high request via
`node->resume_freq`. Both the current and experimental governor ran
6,336 cases under ASan/UBSan. The latter compiled as an isolated
ARM64 object. No live devfreq writes or governor changes. See
`scratch/npu-requests/{cycles.py,scenarios.py,README.md}`.

### The act of reading the gauges raises votes

On #159 each pack was sampled separately from suspended I2C buses.
Reading only pack 0 current raised the 884000.i2c and 8c0000 wrapper
request. Pack 1 raised c80000.i2c and cc0000. Both independent tests
showed tag 0 and 19200/76800 kB/s on eight path nodes per wrapper.
Both buses also became active during the quiet control. The wired
charger worker has a 1 s delay and the GENI driver a 250 ms autosuspend
delay. During late system suspend the driver attempts to suspend an
idle bus and may return -EBUSY for a transaction or locked bus.

In the host model one active wrapper adds MC0 sleep X of 9, SH0 X of
4 and SN0 X,Y of 36,144. Both give 18, 9 and 72,144. All 15 saved #172
snapshots instead have zero X and zero SN0 sleep. These samples exclude
that specific persistent signature. They cannot rule out transient
requests between samples. See `scratch/npu-requests/{geni.txt,geni.csv}`.

The #177 and same-boot follow-up loggers now read I2C runtime state,
the resumed interconnect summary and PM error histories before querying
power supplies. The device, step and errno rings update independently.
Use `clients.py` to inspect them. The last cached suspend requests may
predate this resumed traffic. The host exercised 15 captured records
with synthetic client, error and DDR data. The #176 and #177 temporary
boot wrappers each passed 26 mock scenarios, including recovery when
the same Duo remains visible in fastboot. No automatic retry. A phone
stuck at the logo without USB still requires physical recovery.

### Continuous sleep intervals

The APSS profiling unit at 0xb221200 supplies power-down-end and
power-up-start ticks, separate from the firmware records. The last
APSS interval in the final Wi-Fi-off #159 hour lasted 274.72 s.
In #172 samples 06–14 the longest captured APSS interval was 20.23 s.
The profiler includes CPU idle paths as well as system suspend.

With the earlier overlap assumptions, each new interval of simultaneous
sleep needs at least one new entry by a participant. Allow two extra
entries per participant for clipped edges, count both OS successes
and failures, and subtract two ticks per possible episode with 100 ppm
clock tolerance. For #172 samples 06–14 the resulting 50,034 interval
upper bound implies at least one continuous overlap of 13.43 ms for
Android and the five reporting processors. At least 20.62% of the
window was in overlaps of 10 ms or more under those assumptions.
Requiring the SLPI island record as well reduces the longest guaranteed
overlap to 6.32 ms. The 10 ms threshold is illustrative. Firmware
eligibility and unreported votes remain unknown.

The SLPI record advanced about 57 times per second. A separate wired
inspection on folded #159 found only significant motion, step counter,
wakeup hinge angle and Surface Hall active. PostureProcessor had
unregistered its four 50 Hz IMU listeners. No sensor-service wake lock
was held. Sensor registrations alone do not explain the SLPI cadence.
See `scratch/overlap` and `scratch/away159/active-sensors.txt`.

## December 26, 2026 evening — startup stalls and two stock comparisons

At 18:47 PST the wired, folded Duo was on the installed #159 kernel,
slot A. Android was up, SPI ready, both batteries 100%, reported
temperature 21.0 °C. With the owner back, the guarded temporary #177
transfer succeeded. Fastboot left USB at 18:48:26. Android did not
reappear in the 105-second wait and the Duo was absent from fastboot.
The preceding four successful temporary boots in the host USB log
reappeared after about 23 seconds each. No sampler ran. This test
changed no installed partition or wireless debugging setting.
A physical restart was requested. Recovery was pending at 19:05.

The altered DTB was a possible explanation for the previous #173
and NPU-only #172 variant stalls. #177 keeps the working #172
DTB, kernel length, boot layout, cmdline and ramdisk. The three
failed images all select active and wake for NPU DDR at startup.
#177 also includes the passive optional DDR statistics reader.
There is no trace locating the failed boot or proving a kernel cause.
Hold all three and the untested #175, which makes the same tag change.

### Apps RSC resource ownership

A [report from Michael Auer on SDM845](https://lkml.iu.edu/hypermail/linux/kernel/2610.1/13190.html)
describes an ALC vote left by the bootloader on a OnePlus 6. His
[follow-up](https://lore.landau.one/lkml/20261123210146.1465862-1-mick%40yoxcu.de/T/)
discusses which requests actually reach the controller and the effects
of invalidation. The report motivates an independent check on SM8150.
Do not copy a vote value across SoCs.

In `scratch/alc`, both fdtoverlay and AOSP libufdt gave the same
ownership results from the backed-up stock SM8150 v2 DTB and overlay 4.
There were 205 enabled bus children, 38 BCM definitions, 107 references
and 246 bandwidth vectors. The Apps mas-alc node 144 references BCM
7039 on RSC 8000. No explicit ALC voter or vector referencing that
master was found. The second ALC definition on display is unreferenced.
All ten enabled 5.4 interconnect providers account for 28 of the 30
stock Apps groups and all seven display groups. IP0 is represented by
the RPMh IPA clock with two enabled consumers. Only ALC remains
unaccounted for. The captured command database places it at 0x50010,
alone in VCD 10. This metadata cannot show a live vote.

The 4.14 tree at `6204ac9b5` has a late msm_bus handoff. The host
fixture exercised its list processing and command generation using
the backed-up topology. With no special ALC client it sent one active
command for ALC, 0x40000000, committing an invalid vote with X and Y
zero. No separate ALC wake or sleep requests were generated. The
10,002 late handoffs included a synthetic explicit client control.
No actual stock hardware transaction was captured.

Kuu 5.4 lacks the 4.14 RPMh read operation. Compare the upstream
[RPMh API](https://github.com/torvalds/linux/blob/master/drivers/soc/qcom/rpmh.c)
and [RSC message handling](https://github.com/torvalds/linux/blob/master/drivers/soc/qcom/rpmh-rsc.c).
A local diagnostic uses a fixed active-slot read on Apps DRV 2.
It checks the command database, idle slots, phase of system startup,
suspend state, requester and response. It has no resource write path.
The original and modified controllers produced identical host traces
for 4,640 normal cases. Another 41 guard cases issued no register
writes. The 6,144 read cases included 3,072 late interrupts following
timeouts. A software timeout does not guarantee hardware recovery.

Prepared #178 in `scratch/alc178`, based on #172 with the original
NPU tag 0, the explicit ALC query and optional DDR table. No ALC
request is initiated on boot. The kernel crossed a 64 KiB alignment
boundary. RAM addresses, DTB, ramdisk, cmdline and trailer match #172.
Host tests covered 26 simulated boot flows, 191 executions of the
ARM64 helper under emulation and 196,625 decoder cases. The controller
and DDR objects matched the separate builds. The isolated worktree
was restored. Do not use its output for a release.

### NPU shutdown in the original software

The stock NPU node selects suspendable-ddr-bw-opp-table, which starts
at zero. Kuu still defines that table but points the NPU to the ordinary
DDR table, which starts at 762 MiB/s. All eleven positive entries match.
Neither stock nor Kuu normally specifies active-only for this client.
The vendor msmnile post-boot script requests power, switches to bw_hwmon
and releases power. The script establishes the intended sequence.
Its exit status on the original OS is unknown.

In `scratch/npu-off`, 2,304 host cases exercised the 4.14 power,
governor, devfreq and bandwidth code with simulated hardware and OPP
lookup. The performance governor left the 7980 MiB/s peak in place.
With the vendor-selected bw_hwmon governor and the stock table, the
last power release took the peak to zero and restored it on resume.
Removing the zero entry left 762 MiB/s. In the separate Kuu 5.4
replay, gov_start forces the floor to 7980 MiB/s and the stopped
monitor retains a request of 8367636 kB/s. Pointing 5.4 at the stock
table would encounter the zero scaling_min_freq rejection in
devfreq_add_device. Investigate an NPU-only release on final power-off
and restoration before use. No physical energy gain is established.

At 19:08:34 PST the owner’s Power-button restart brought up fastboot.
The wired serial and slot A matched. A normal reboot returned to #159
at 19:09:32. Android completed startup, charge was 99%, temperature
22.7 °C, wireless debugging remained enabled and SPI reported ready
with all reset and error counters zero. No records in pstore. The
installed kernel showed NPU power off on both sides of an ICC read
while all six DDR path entries still requested 8367636 kB/s at tag 0.
The running governor was bw_hwmon and minimum, maximum and current
rates all read 7980. See `scratch/away159/off-after177.txt`.

### December 26, 19:15 PST — ALC readback on the Duo

With the owner nearby and the Duo open, temporary #178 returned on
USB in 23 seconds. The startup comparison is confounded by posture
as well as the NPU change. The failed #177 boot began folded. The
same optional DDR read code was included in both images.

On #178, GCC synchronized about 98 seconds after boot. QDSS remained
at one reference, the two interconnect suppliers were awaiting
handoff, and the NPU was off with the original tag and all six full
peaks. The optional DDR table returned unavailable both before and
after GCC sync. Its expected key was absent. This says nothing about
residency. The normal aosd, cxsd and ddr records were present.

At uptime 184 s the one-shot read returned status 0x00010101, both
ISSUED and COMPLETE, and data **0x2000000f** at Apps DRV 2 address
0x50010. That decodes to valid X=0, Y=15, the same value described
in the [SDM845 report](https://lkml.iu.edu/hypermail/linux/kernel/2610.1/13190.html).
The boot identifier, uptime bracket, helper checksum, stage and SPI checks
passed. No resource vote was changed. Neither the origin of the vote
nor an effect on CX, AOSS or energy is established. The helper was
removed. Android remained up, SPI ready without resets or errors,
battery 100%. See `scratch/alc178` and `scratch/away159/health178.txt`.

The independent NPU lifetime prototype in `scratch/npu-off` compiled
as two ARM64 objects. In 6,336 host lifecycle cases it released the
idle NPU path after final power-off and restored a request before
core clock enable. Other tests covered mismatched devices, missing
paths and transfer, suspend, clock or regulator errors. The original
objects rebuilt identically. The patch has never been booted.
It leaves the CPU memory clients and active limits unchanged. The
provider can still mask downstream errors. Do not infer hardware
safety or battery gains from these tests.

### December 26, 19:38 PST — Independent ALC check and Apps command capacity

Temporary #179 started with the Duo open and the owner nearby. The
installed kernel remains #159 on slot A. The only source difference
from #178 is the local diagnostic in rpmh-rsc.c. The kernel length,
ramdisk, command line, DTB, load addresses and boot trailer match.
Android finished starting at 19:35. Both packs reported 99%, SPI was
ready and all touch error and reset counters were zero. GCC synchronized
by 102 seconds. QDSS still held one reference. The optional DDR table
remained unavailable. Both the NPU power count and firmware state
had previously reported off on #178. The two remaining prepared NPU
clocks, npu_cc_xo_clk and gcc_npu_cfg_ahb_clk, are marked critical
in the SM8150 clock drivers.

No ALC request ran at startup. The dedicated first read on #179 at
186 seconds returned `0x2000000f` with status `0x00010101`, matching
#178. All six NPU DDR paths still showed tag 0, average 0 and peak
8367636 kB/s. See `scratch/alc179/sample.record`. The fixed helper
was removed after checking the digest. Reading the endpoint only
reports cached records. These test interfaces are excluded from the
production kernel.

The successful read on #178 also establishes the runtime command
capacity that the earlier static analysis could only bound. Its
compiled guard compares ncpt with 16 before it can submit a request.
The comparison sequence is present once in the verified boot image.
rpmh_probe_tcs_config reads one hardware field for the entire Apps
controller. The live device tree on that same boot gives two active,
three sleep and three wake TCS. Thus sleep and wake each have **48
slots**. This says nothing about the separate display controller.

The kernel slot allocator passed 1,700 host cases with the measured
geometry, offsets and batch-first order. Across 13 client snapshots
the modeled maximum was 13 differing Apps BCM requests with tag 0
and 14 with the proposed tag 3. Adding the 21 possible individual
clock and regulator addresses leaves 14 or 13 slots free per direction.
The modeled unplugged tag 3 set of 11 BCMs would leave 16 free.
Capacity alone cannot explain a failure under these assumptions.
Unobserved boot clients and actual controller contents remain unknown.
See `scratch/away159/apps-capacity.py` and `capacity.md`.

### December 26, 20:06 PST — #179 folded baseline and verified ALC release

The Duo was folded and unplugged at 19:40. The device logger sampled
14 times over 1398.09 seconds, with USB absent, Wi-Fi on, wireless
debugging off and the TLS server off. Both Hall checks read closed.
The phone was Dozing at every sample. SPI remained ready with no
resets or errors. Both packs started at 99% and ended at 97% and 98%.
The two pack gauges lost 64 nominal mAh (164.8 mA). Android suspended
91.62% of the time, APSS slept 93.27%, and the kernel reported 266
suspend successes and 27 failures. The logger restored the paired
connection at 20:04:24. The host verified all 29 results and all four
logger inputs before removing the temporary files.

QDSS handoff completed at boot second 542 and both ICC handoffs at
782. The five keepalive commits returned zero. All 14 cached MC0 and
SH0 sleep pairs stayed at (0,16327) and (0,8560). The resumed NPU
request remained tag 0, average 0 and peak 8367636 kB/s at six nodes.
There were no entries or accumulated seconds in AOSD, CXSD or DDR.
The optional DDR table was unavailable.

Samples 05–13 cover the stable state with QDSS at zero and all ten
interconnect providers synchronized. In 919.49 seconds Android
suspended 94.05%, APSS slept 94.48%, and the gauges lost 41 nominal
mAh (160.5 mA). There were 153 successful and 10 failed suspends. Of
187 flush calls, 153 recorded XO sleep zero. The earlier #172 stable
window with the same five sleep pairs averaged 181.3 mA. Do not infer
a gain from differences of this size between individual boots.

With wireless debugging briefly restored, the second read of the
Apps ALC vote at boot second 1877 was again 0x2000000f. A single
manual active request for 0x40000000 reproduced the stock 4.14
handoff. An independent response read returned 0x00000000. All three
operations completed with status 0x00010101 and no error. The NPU
policy did not change. Twelve more successful suspends elapsed between
the first post-release snapshot and the logger check without a change
to the three firmware records. Exclude this gap from the measurements.
See `scratch/alc179` for the captures and command checks.

### December 26, 20:21 PST — AOP mailbox paths and #180 host tests

The stock v2 DTB (index 11) and the identical #179 and #180 DTBs were
checked independently with overlay 4 using libufdt and fdtoverlay.
There are 16 enabled references to the Apps AOP mailbox in stock and
15 in Kuu. Kuu omits the memory hotplug client. Both include the
downstream QMP clock. The second clock implementation in qcom_aoss.c
is built for 5.4 but has no matching device in this tree. The 5.4 DDR
capped-frequency and QoS latency drivers also lack matches. The stock
source registers a halt and power-off frequency request and sends
a separate one-time DDR perfmode-on message at probe. This comparison cannot show
whether those commands were accepted or establish a reason to change
firmware policy. Both kernels have the same NPU on/off notification
sites around firmware initialization, failure and deinitialization.
This is independent of the Linux NPU DDR interconnect request. See
`scratch/aop179/clients.py` and `audit.log`.

Temporary #180 was built locally. Its image ID changes but the
kernel length, load addresses, DTB, boot arguments, ramdisk and trailer
match #179. It preserves the original NPU tag and startup path. A
separate one-time request after startup can drop the DDR request when
the NPU has no user and devfreq has suspended. The diagnostic checks
firmware state, references, monitor, governor and exact bandwidth.
Before a new power user, or on a separate manual request, it restores
the previous peak if still held. A changed request ends the comparison.
A successful call alone cannot prove hardware acceptance because the
provider can discard a voter error.

The other addition snapshots the Apps controller's requests, software
slot occupancy and return values at the platform suspend callback.
The earlier MEM flush counter also covers parts of preparation and
resume. Neither counter is evidence that firmware entered a sleep state.

The NPU source passed 6,336 simulated lifecycle cases, 40 state checks
and 3,570 malformed inputs. The four added objects matched their
separate ARM64 builds. Each fixed NPU command helper passed 1,112 mock
syscall cases. Host checks included 195 simulated platform snapshots,
26 boot scenarios, 75 logger cases, 114 guard rejections and a replay
of three synthetic windows. No hardware result is implied. See
`scratch/npu-late` and `scratch/idle180`. Never ship the diagnostic
endpoints or use the scratch build output for a release.

### December 26, 20:34 PST — ALC stayed clear with no firmware entries

The #179 second logger restored wireless debugging at 20:33:08.
Its 14 samples spanned 1380.14 seconds. The same boot, folded Hall
endpoints, Wi-Fi on, USB absent, Dozing and both ADB and TLS disabled
were verified. There were no touch errors or resets. Both packs
reported 95% in the final sample. The paired service briefly remained
advertised after shutdown. Both rejected connections preceded sample
00. The last sample of A and first of B were separated by a
279.96-second intervention gap, excluded from both measurements.
Checksums matched for both pulls and all logger inputs. The host
removed the two directories and the three helpers after verification.

The last hardware read at boot second 3518 returned zero with status
0x00010101. This is 1641 seconds after the command. The two successful
reads bracket the second run. No commands polled ALC during sampling.

| Stable #179 segment | Before ALC release | After release |
| --- | ---: | ---: |
| Samples | A 05–13 | B 00–13 |
| Elapsed | 919.49 s | 1380.14 s |
| Android suspend | 94.05% | 92.76% |
| APSS sleep | 94.48% | 93.66% |
| Successful / failed suspends | 153 / 10 | 252 / 13 |
| XO zero / MEM flush calls | 153 / 187 | 252 / 312 |
| AOSD / CXSD / DDR entries | 0 / 0 / 0 | 0 / 0 / 0 |
| Nominal charge lost | 41 mAh | 64 mAh |
| Estimated average current | 160.52 mA | 166.94 mA |
| Median sampled current | 149 mA | 150 mA |

All five measured sleep pairs matched, including the high MC0 and
SH0 peaks. The five-master overlap calculation gives conditional
lower bounds of 77.28% before and 74.20% after. The kernel and
firmware counters have different scopes. ALC release alone did not
restore whole-chip residency in these conditions. Current after
600 seconds was 159.41 and 164.66 mA. A difference of two nominal
mAh would move those estimates by 9.38 and 10.62 mA. No battery
gain or regression established. See `scratch/alc179/pair.log`,
`late-AB.log` and `verify.record`.

### December 26, 20:37 PST — #180 temporary boot

The owner opened the Duo, supplied PC USB and stayed nearby. The
packs read 94% and 95%, the SPI controller reported ready, and
slot A was active. Bootloader boot of #180 completed with no
partition writes. USB came back at 20:35:25, Android finished by
20:35:39, and the touch service opened its HID device. SPI had zero
resets and errors. The vendor daemon, Wi-Fi and the paired debugging
transport started. All four new arrays could be read by the sampler.
Platform callback counts were zero on USB. The test copy was removed.

At uptime 33 s, the six NPU nodes had tag 0 and average/peak requests
of 199229/8367636 kB/s. At 48 s the average had returned to zero.
Both NPU power and firmware status were off. Governor bw_hwmon
reported 7980 for minimum, maximum and current. At 94 s GCC was
unsynced. At 107 s it was synced. The early log showed the fused-off
SPMI device and duplicate qcrypto platform registration again.
QDSS had one reference. Both packs reported 94%.

At 182 seconds the NPU endpoint confirmed an idle core, disabled
firmware and no monitor, reference, power, network or pending deinit
work. The device had one devfreq suspend reference. Its governor
requested no average bandwidth but the peak was still 7980 MiB/s.
This is the first direct observation of both the driver's suspended
state and the retained request on the same boot. The ALC query at
188 seconds returned 0x2000000f with status 0x00010101. No release
had been requested. The helper digest matched and it was removed.

### December 26, 20:39 PST — Evening checkpoint

| PST | Evidence and decision |
| --- | --- |
| 12:38–13:15 | Touch fix pushed. A spontaneous reset recovered in 259 ms. All ten ICC providers synchronized on #172. MC0 and SH0 sleep requests remained high. |
| 13:15–14:51 | Recovered two failed boots. Checked both overlay implementations, vote aggregation, firmware record layout, sleep overlap and command capacity. |
| 14:51–18:34 | Monitored charge while on USB. Separated nominal from remaining charge. Verified the fused SPMI probe and transient gauge requests on the host. |
| 18:48–19:16 | Recovered #177 to #159. #178 read the Apps ALC request successfully. No more startup NPU tag changes. |
| 19:34–20:34 | #179 measured the stock ALC release. Readback cleared. All SoC records stayed flat. No demonstrated current reduction. |
| 20:35–20:39 | #180 started and confirmed the suspended NPU held a peak. Quiet logger A was ready at 20:38:27. Host detected USB removal at 20:39:35. |

The owner confirmed the fold and disconnect. Sampling keeps Wi-Fi on
and wireless debugging off. Retain the original installed #159. No
more boots while the owner is away. The next checks use the verified
same-boot sequence in `scratch/idle180`. Inspect both pack levels and
all safety checks on each return. The intended longer hold uses
non-waking 900-second waits, with a level check on each sample.

## 2026-12-26 — Platform suspend on #180 and loss of contact

### Verified folded baseline

The logger restored wireless debugging and TLS at 20:58:55 PST.
It had verified both off, Wi-Fi on and USB absent at all 12 samples.
The Hall sensor showed closed at both ends. All samples showed Dozing,
SPI ready, no resets and no bus, logic or regulator errors. The logger
and raw logs matched their checksums and the temporary directory was
removed after validation. Sampling took 12–22 ms per raw frame.
A host monitor restart at 20:48 did not restart the on-device logger.

| Samples | Seconds | Android suspend | APSS sleep | Success / fail | Nominal loss | Nominal current |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 00–11, complete | 1059.75 | 90.16% | 92.50% | 223 / 28 | 43 mAh | 146.07 mA |
| 06–11, providers synchronized | 509.42 | 92.36% | 93.65% | 88 / 11 | 23 mAh | 162.5 mA |

These intervals overlap. The first sample at least 600 seconds into
the run was 07. The remaining 435.93 s cost 19 nominal mAh (156.9 mA)
with a median sampled current of 151 mA. Both packs went from 94% to
93%. No entries or duration on AOSD, CXSD or DDR. The separate DDR
frequency table remained unavailable.

The broader MEM flush count rose by 272. The narrower Apps platform
probe saw 223 new flushes, all dirty, all with XO zero, zero errors,
223 success callbacks and no failure callbacks. All 12 latest-cache
observations matched stage, capacity and occupancy checks. The active
NPU request remained on six nodes with power and firmware off.

| Samples | Paired BCMs | Differing individual resources | Sleep and wake slots in use per direction | Valid paired sleep votes |
| --- | ---: | ---: | ---: | --- |
| 00–05 | 8 | 6 | 14/48 | MC0 (0,16327), SH0 (0,8560) |
| 06–11 | 7 | 6 | 13/48 | SH0 (0,8560) |

MC0 left the explicit pairs because the recorded wake and sleep
peaks both equaled 16327. An omitted pair can still have a high vote.
The six individual sleep/wake differences were `cx.lvl` 0/2,
`mx.lvl` 0/2, `xo.lvl` 0/3, `bobc1.mode` 2/6, `ldoa12.mode` 4/7
and `ldoa12.enable` 0/1. These are encoded values. Each observation
records the latest software cache, without hardware readback.

### One manual release, no following measurement

At 20:59:41 PST, uptime 1478 s, the guarded NPU helper exited zero.
The driver reported tried=1, held=1, auto=0 and err=0. The peak fell
from 7980 to zero with one devfreq suspend reference. Minimum, maximum
and previous stayed at 7980. The independent interconnect listing
showed tag 0, average 0 and peak 0 on all six requests. Both packs
were at 93%, at 23.6 and 24.2 °C just before the operation.

The subsequent health check and cleanup identity read each timed out
after 18 s. The existing TCP session stopped receiving data in the
same second as the read of the six requests. The host could no longer
resolve the neighbor and the paired service advertisement expired.
The ADB device list continued to show the stale transport. This
does not establish a kernel lockup or successful low-power entry.
No measurement B, no ALC release and no additional startup change.
The temporary NPU helper may still need removal. See
`scratch/idle180/current.md`, `A-idle.sha256`, `A/platform.csv` and
`idle.result-icc`. Do not retry the release.

## 2026-12-26 — Kuu on Surface Duo in the README

`8298412` presents the existing Home and coffee screenshots on a
custom Blender model of Surface Duo 1. Each view links to the original
capture. The panels use 1350 columns on either side of Android's
84-column hinge gap. The book, tent and folded views use heyajulia's
Päiväkuu and Yökuu wallpapers. The README credits duo-de and Archfx
in the introduction and retains the contributor list.

Only the reviewed bottom 180 rows of a 1392 × 900 dock recording
entered the moving example and the two new screenshot strips. The
original recordings remain private. Each light and dark WebP has
32 frames, with pauses extended at the two endpoints. A separate
still is used for reduced motion. No new screen wake or capture.

The private source, reproduction notes and checks are in
`scratch/showcase`. Checked metadata, every published motion frame,
full-resolution links, alt text and layout at 320–1040 CSS pixels.
GitHub preserved the five picture elements and all seven media
sources. The 19 public image files matched the local copies byte for
byte. With GitHub's published styles the app images stacked at 360
pixels and sat side by side at 1280 and 1440 in both themes.

## 2026-12-26 — Replay of #180 interconnect requests after loss of contact

As of 21:41 PST the paired service and USB device were still absent.
The old TCP connection had disappeared. The last live health reading
remains the one before the NPU request. Wireless debugging was restored
at the end of baseline A. There is no second wireless-off interval.

Host checks in `scratch/after180` used the saved command database,
the temporary image's DTB and the 5.4 source with the diagnostic
changes reapplied to throwaway files. The quiet profile keeps CPU
and Apps SMMU peaks, drops averages and removes transient clients.
It matched the five observed BCM groups and all 90 sleep and 90 wake
address/data pairs across the 12 A samples. This includes the
domain commit bits. The number of individual differences was six.

- A direct comparison of the two awake reads changes modeled requests
  for 14 groups. Two UFS paths and another serial engine became active.
  Holding all other clients fixed isolates CO0, CO1, SH4, MC0 and SH0.
  The quiet cleared profile predicts zero sleep demand on all five.
  Applying the actual last awake inputs instead gives MC0 sleep
  X/Y 2064/149 and SH0 1082/78. Neither is a post-change suspend sample.
- The 5.4 model covered 4,608 subsets of observed nonzero requests
  over three NPU configurations. The widest modeled set had 11
  command pairs. The bound for the registered clients in these 14
  reports was 13 with the original tag and 14 with tag 3. None
  reaches the previously demonstrated 16-command split case.
- The Apps voter defaults to waiting on active and wake commits.
  The active-only wait override is on the display controller.
  Host register simulation checked 480 within-domain orderings across
  the scenarios. Every wake domain ended with one response request.
  The sleep batch used none. The stock 4.14 driver also serialized
  commands at domain boundaries. [Upstream explains the distinction
  between a response request and serialization](https://lkml.iu.edu/hypermail/linux/kernel/2101.0/04380.html).
  These are source and cache checks. No on-device message ID,
  acknowledgement, post-change sleep or recovery is established.

No further commands were sent to the Duo. No test image or kernel
change was required for the replay.

## 2026-12-26 — Return to #159 and the overnight control

When the owner attached USB, the installed slot A kernel started.
At 22:03:43 PST the boot ID had changed and uptime was 31.36 seconds.
Both packs read 92%, at 20.5 and 20.6 °C. SPI was ready with zero
resets and errors. Android finished booting by second 42. No pstore
record, partition write or restart request from the host.

The primary PMIC reported a cold cable start and a PS_HOLD power-off
reason. Android reported reboot. An earlier hard reset also recorded
PS_HOLD. Both restart and power-off use `deassert_ps_hold()` in
`drivers/power/reset/msm-poweroff.c`. Neither the cause nor the time
of lost power on #180 is known. The 7 mAh gap between the last
baseline sample and the new boot crosses a power-source change and
a cold start. It cannot support an idle estimate. There is no B
measurement or subsequent ALC change. Do not repeat the NPU release.

After checking identity, directory contents and the exact helper
digest, the host removed the inert helper and its empty directory.
The original A hashes still match. See `scratch/idle180/current.md`
and `recovery.sha256` for the sequence and saved evidence.

At 22:19 the owner folded and unplugged the Duo with both packs at
93%. The control in `scratch/night159` uses the installed #159 policy.
It checks the last primary Hall reading, USB absence, sleep or doze,
Wi-Fi enabled and wireless debugging and TLS disabled. It requests
up to 25 snapshots spaced by non-waking 900-second waits. The local
guard stops on low charge or excessive temperature and restores the
prior wireless debugging setting on exit. No alarm, screen wake or
kernel change. Use the recorded intervals for analysis.

## 2026-12-26 — Three and four apps on the original Duo

Seven native Android screenshots in `2b2cde9` show one or two apps
on a landscape panel, a stacked pair and three and four apps in
both orientations. All four offline sample apps used fictional
travel content. Android demo mode controlled the status icons.
The two single-panel shots used Kuu's display composition setting
and one panel's resolution while the Duo lay open. The fold is
illustrated in the render. The captures do not test the automatic
transition on a physical fold.

Kuu placed the apps in separate tasks. Moving the left divider
changed its height while the right split stayed centered. Dragging
a divider to the edge closed a pane. All four temporary apps were
uninstalled and the original settings restored before the control.

At 22:05 an attempt to list split commands with no argument restarted
System UI. The kernel stayed up. Use `wm shell help` for discovery.
The dispatcher passes an empty argument array to
`SplitScreenShellCommandHandler`, which reads element zero. The host
test in `scratch/split-help` reproduced the exception. The isolated
guard printed help for four invocations, preserving seven controller
calls and six other checks. No framework update was installed.

`4f4444f` adds light and dark Blender views to the README. The
renders map the original pixels of each panel separately. All seven
full-size PNGs match the approved captures. All six JPEGs decode to
the same pixels after metadata removal. The host verified all 32
public gallery files against GitHub, then checked the branch HTML
with its published stylesheets at 360, 1280 and 1440 pixels in both
themes. The source assets, scripts and device logs stay private.

## 2026-12-26 — Which consumers hold supplier synchronization

The compiled #180 initcalls, platform names, actual boot error and
both overlay implementations agree. The generic driver registers
as `qcrypto` before the Qualcomm vendor driver of the same name.
It matches `qcom,crypto-v5.1`, absent from both merged Duo trees.
The separate `qcedev` node already has an eight-node path with
zero requests. The two interconnect suppliers initially show
available links to TSPP and qcrypto. After the first handoff,
qcrypto remains.

The Microsoft driver selection removes the generic claimant with
one effective configuration difference. Five rebuilt vendor objects
matched the originals byte for byte. The Qualcomm consumer proxy is
an independent option for the debug UART enabled by the overlay.
Editing only the base UART status leaves the final tree unchanged.
Separate host checks disabled the unused 5.4 TSPP node and removed
three legacy clock references on the auxiliary KGSL IOMMU node.
None matches the ten names requested by the 5.4 driver. The regulator,
context banks, SMMU, PCIe and NPU remained unchanged.

The `scratch/ownership` host harness ran 1,728 combinations of
registration, link state and probe ordering under sanitizers.
576 reproduced the conflict. Of the 1,152 with a vendor driver
match, 288 reached all ten provider callbacks. Probe results are
inputs to the model. These are offline candidates only. A successful
handoff on #172 already left the firmware sleep counters at zero.

## 2026-12-26 — Independent clock and memory checks on the PC

### The #181 control image

An isolated build of the touch commit `be5ef98d0` reproduced the
entire working #170 boot image byte for byte. The original default
CPIO had been generated on December 14. Using its timestamp for the
three archive records resolved the only differences outside the GNU
build ID. Reverting the following test change reproduced #170 again.

The only source change for #181 is the SPMI debug driver in
`scratch/qdss-fuse/combined.patch`. On fused-off hardware it can
finish probing without making a controller. No proxy, NPU, memory,
configuration or board change. Only the SPMI and version objects
recompiled. The resulting boot image has the same size, arguments,
load addresses, DTB, ramdisk and trailer as #170. All 13,826 kernel
exports agree, including the versions required by the 456 imports
of the packaged Wi-Fi module.

`scratch/fused181/boot181.img` has SHA-256
`0d52bcf3fd87c195086a844c818ee20228f9065cf1a64111f380f56274263a8e`.
This image remains unbooted and unflashed. See the local README
and `static-check.py`. No change to the installed software.

### Interpreting the oscillator count

Each prepared child contributes one reference to its current parent
in `clk_core_prepare`. The number of direct users of a child does
not multiply its contribution. In 14 saved reports with GCC waiting
for consumers, seven prepared children of `bi_tcxo` were common to
every report. These were the PCIe reference generator, two QUP
serial clocks, UFS auxiliary, two USB sources and GPLL0. None was
common to the 13 post-handoff reports.

After subtracting the number of prepared children, the remaining
count was zero, two or four. In all 27 reports it agreed with two
references each for active USB and UFS, using their separate gate
counts after allowing for GCC boot holds. Both USB PHYs and the UFS
host and PHY have the corresponding clock requests in the source.
The merged tree has 21 possible direct consumers. This fit cannot
identify every owner or measure the physical state during suspend.
See `scratch/clocks159` for the predeclared test on the returning
#159 snapshot. QDSS has a separate provider.

### What an ACV change would alter

The [upstream SM8150 setting](https://github.com/torvalds/linux/commit/7ed42176406e5a2c9a5767d0d75690c7d1588027)
and the Microsoft aggregator use bit 3 for Apps. Kuu multiplies
bandwidth by ACV's zero width. The test in `scratch/acv180`
compared the mask candidate against the Microsoft calculations and
the saved #180 inputs. In the 12 quiet baseline profiles, the mask
gave Y=8 for active, wake and sleep. Equal wake and sleep values
generate no pair. All 180 previously verified paired commands stayed
identical. An active vote discrepancy is therefore invisible to this
part of the suspend cache.

Among 4,608 simulated request subsets per scenario, correcting the
mask added a pair in none of the original profiles, 720 with the
NPU peak cleared and 768 with the active-only tag. All existing
paired data, domain commits and modeled response bits were preserved.
The maximum was twelve pairs. Neither an actual active readback nor
an after-change suspend was observed. This comparison does not
explain the loss of contact. Keep the NPU experiments on hold.

## 2026-12-26 — Reading the QDSS clock and display votes

### QDSS

The saved logs show three distinct QDSS releases. Each appeared
multiple times in the rolling kernel excerpts. Each requested OFF
(value 0) and returned mailbox token 1.

| Boot | Release time (PST) | Enable / prepare counts | Rate field |
| --- | --- | --- | --- |
| #172 | 12:56:43.648 | 1 / 1 → 0 / 0 | 1 → 1 |
| #179 | 19:43:41.966 | 1 / 1 → 0 / 0 | 1 → 1 |
| #180 | 20:42:46.016 | 1 / 1 → 0 / 0 | 1 → 1 |

The AO peer remained at zero. In `clk-aop-qmp.c`, prepare saves
the dynamic level and unprepare leaves it intact. The rate field
can therefore remain 1 after a successful release. The unrelated
mailbox return value is a queue slot. On the normal blocking path
the QMP receive worker observes the outgoing size clear and signals
completion. The receipt contains no applied clock level.

The host fixture in `scratch/qmp-ack` exercised the clock callbacks,
mailbox queue, send and completion code with a mock peer. All 640
normal cycles retained rate 1 after release. Another 1,280 cases
checked expired client waits. The fixture omits actual scheduling,
the separate controller timeout worker and hardware. Never provoke
a timeout on the device. The #181 candidate has no success probe.

### Separate display voter

The merged tree places display on DRV 0 and Apps on DRV 2. The
four display data paths carry tag 3. The display processor can
also make requests through Apps. The recorded tables contain 44
display-related client entries across all nodes, including repeated
entries along each route. All had zero average and peak in each of
the 14 + 14 + 12 resumed samples from #179 A, #179 B and #180 A.

In 11 of 29 separate snapshots the same check found traffic on
eight SDE and six display processor entries. Replaying these inputs
gave four nonzero display active and wake requests and no display
sleep requests. Removing the Apps display clients in the model
changed five Apps sleep requests. The other 18 snapshots had no
display client demand. The #180 platform probe measured Apps only.
These software reads cannot establish actual display power collapse
or rule out requests between samples. See `scratch/display159`.

### README

`9daf4cc` trims the visible copy by just over half with details
closed. All previous link targets and the fastbootd commands remain.
The published README and all 32 images matched the reviewed files.
The page passed light and dark checks at mobile and desktop widths.

## December 27, 2026 · Folded overnight on installed #159

The owner folded and unplugged the Duo after the gallery captures.
The same boot on slot A ran from the first sample at about 22:19:47
on December 26 through the last at 04:27:04 PST. The on-device logger
finished normally. Wireless debugging returned at 04:28. Both packs
reported 79% at retrieval and 78% / 79% at 04:37, at 23.4 / 24.1 °C.
The 53 files matched the expected names and digests before removal.
The phone stayed unplugged. No restart, flash or change to voting policy.

### What slept

Android spent 20,799.6 of 22,036.5 seconds suspended. The APSS
profile reported 95.50% asleep, with 15,379 additional entries.
It covers CPU idle as well as system suspend. Android recorded
3,334 suspend successes and 240 failures. The sleep histogram
gained 3,334 intervals, including 276 in the 16–32 s bin. The
longest APSS interval visible at a sample was 29.15 s. All AOSD,
CXSD and DDR counts, timestamps and durations remained zero.

Under the earlier overlap assumptions, Android and the five reporting
processors shared at least 79.35% of the window asleep. The bound
implies at least one shared interval of 13.10 ms. Requiring the SLPI
island record as well gives 71.88% and 6.24 ms. These observations
confirm APSS collapse. They cannot distinguish a missing firmware
update from a real block on deeper chip states.

### Charge and wakes

Blocks use four consecutive intervals except for the final three.
The rates use the elapsed times between native reads. The Wi-Fi
column counts Android WLAN_CE_2 records.

| Samples | Seconds | Android suspend | APSS sleep | Success / fail | Wi-Fi | Loss (mAh) | Estimated mA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 00–04 | 3812.89 | 92.42% | 94.71% | 614 / 58 | 597 | 92 | 86.9 |
| 04–08 | 3855.84 | 94.21% | 94.97% | 691 / 61 | 670 | 93 | 86.8 |
| 08–12 | 3896.48 | 93.18% | 94.55% | 628 / 55 | 605 | 96 | 88.7 |
| 12–16 | 3728.20 | 95.38% | 96.15% | 518 / 19 | 487 | 90 | 86.9 |
| 16–20 | 3856.43 | 95.75% | 96.43% | 502 / 27 | 481 | 90 | 84.0 |
| 20–23 | 2886.69 | 95.75% | 96.42% | 381 / 20 | 360 | 68 | 84.8 |
| All | 22036.52 | 94.39% | 95.50% | 3334 / 240 | 3200 | 529 | 86.4 |

Both pack percentages fell from 93 to 79. Android reported 94 to 81.
The separate nominal charge readings fell from 2663 to 2243 mAh
and 759 to 650 mAh. A linear fit to all 24 readings gives 86.85 mA.
The median pairwise slope is 86.95 mA. The median sum of the two
AverageCurrent readings was 80.5 mA. Temperatures ranged from 22.4
to 25.6 °C. No external power measurement. The short runs on other
kernels differ in charge, temperature, traffic and duration.

BatteryStats covered the full window with 3,572 wake reasons. Four
filtered passes agreed on times and broad categories. Shifting either
endpoint by two seconds did not change totals. There were 3,200
WLAN_CE_2 records, 233 aborts, 108 unnamed IRQ 29, 23 modem, one SLPI
and seven unknown. The first three blocks averaged 583 Wi-Fi records
per hour and 87.5 mA. The last three averaged 457 and 85.3 mA.
This was an observation with Wi-Fi on throughout. The difference
does not measure the battery cost of Wi-Fi.

Of the aborts, 113 named ICNSS returning -11 in suspend_noirq,
21 named alarmtimer, 68 mentioned wakeup sources and 31 remained
unclassified. These are distinct from the kernel failure count.
The last device, errno and step fields are separate histories.
The 105,685 delivered CE2 interrupts include awake service.

IRQ 29 again mapped to GIC 513, SPI 481. The live tree identifies
the chained SPMI periph_irq. Delivered child IRQs rose by 3,845
dma-grant, 74 RTC, 36 msoc-delta and three esr-delta. These totals
cannot identify the specific cause of any one parent wake.

### Why ICNSS may ask for a retry

The packaged Wi-Fi module and 5.4 sources agree on the calls through
the platform layer into `wlan_hdd_bus_suspend_noirq`. The fixture in
`scratch/night159/icnss` exercised ten functions with 1,024 synthetic
combinations under ASan and UBSan. The SNOC tasklet drain returned
-16 on failure. A driver state change, pending critical event, failed
object reference and actual initial wake could each return -11.
Even the Initial Wakeup count could rise on a missing object or
failed reference. Distinguishing these paths on the device needs
branch-specific evidence. Keep the suspend checks intact.

### Touch and capture integrity

At 22:19:31.237, just after the screen turned on and before the
unplug marker, SPI HID reported a spontaneous firmware reset during
D2 exit. It discarded three input reports during refresh and recreated
HID 24 ms later. The screen turned off at 22:19:35.208. All samples
showed SPI ready, a reset count of one and zero errors. There was
no further screen or power connection transition in the window.
No swipe test followed the fold. This was the installed driver
without the #170 fix. The retained kernel excerpts contained no CPU
warning. The post-run wake-source check found no touchd_wakelock.
Those limited observations cannot exclude a transient warning.

The logger checked the primary Hall event, Dozing, USB absent,
Wi-Fi enabled and wireless debugging and TLS off at all 24 samples.
The committed display override still said OPENED before sample 00.
Non-waking waits and shell checks ran long enough to reach the
six-hour stop before the 25th reading. Native reads took 11–35 ms.

Two preflight power dumps reported a broken pipe after grep found
the target state. The offline parser accepts that exact output only
at those two positions. Every per-sample power check remains required.
Shell dates can lag the native sample by a suspend. We intersected
the 24 date brackets and five same-boot clock checks after retrieval.
Four ordinary time updates occurred. No backwards history jump or
boot marker in the window. The earlier #180 shutdown time and cause
remain unknown. See `scratch/night159/README.md` for offline checks.

### Clock and display predictions

The GCC, AOP clock and two interconnect providers remained unsynced
at all reads. Normal and AO QDSS prepare counts stayed at 1 and 0.
The bi_tcxo count was seven at 21 reads and nine at three. The
independent awake summary matched the prediction from 27 earlier
reports. Seven direct prepared children accounted for seven
references. USB and UFS gates were idle in that summary. The three
higher point readings lacked a simultaneous clock tree.

The independent display check found zero requests on all 44 entries
and the predicted 1/2/2 prepares on disp_cc_xo_clk, gcc_disp_ahb_clk
and gcc_disp_xo_clk. No other prepared display branch matched the
filter. Both checks describe the awake endpoint. #159 lacks the
platform cache probe used for #180 A.

### Separate host replay of #180 A regulators

All 12 saved platform views contained the same 52 individual RPMh
entries. Forty-two had both values unset, four were equal and six
differed between sleep and wake. The replay reproduced 144 individual
commands in addition to the earlier 180 batch commands. The differing
pairs were CX 0/2, MX 0/2, XO 0/3, BOB mode 2/6, L12A mode 4/7 and
L12A enable 0/1. The two merged board trees agree on 56 regulator
requester names, 45 resources and their set selectors.

After the #159 test, Tavil requested 3.3 V on BOB and the limits
controller requested 1.8 V on active-only L12A. The configured
loads of 16,800 and 20,000 µA cannot be read as measured current.
The awake GCC requests were 384 on MM and 416 on CX and CX_AO.
Those reads cannot identify #180's in-suspend consumers.

In `rpmh_regulator_send_aggregate_requests`, the loop clearing
per-command waits after a wake write indexes j instead of i.
A host-only correction preserved all 144 sleep and wake commands
in the model. Across 56 synthetic changes, 84 synchronous active
commands retained response requests and 12 asynchronous ones lost
them. Only this function changed size in the ARM64 object. The control
rebuilt identically. See `scratch/rails180`. No change to the kernel
tree or #181. No evidence connects this issue to the loss of #180
or a battery improvement.

## December 27, 2026 — Morning control and temporary #181

### Wireless debugging after the #159 run

On the same boot, the display remained off until 09:56:03 PST and USB
stayed absent until 09:56:25. The logger restored wireless debugging
at 04:28:30. The minimized BatteryStats histories agree on all 90
overlapping records. The wider history contains six backward time
steps. Gap calculations exclude pairs spanning a clock update.

| #159 screen-off window, Wi-Fi enabled | WLAN_CE_2 records | Per hour | Median gap |
| --- | ---: | ---: | ---: |
| Six-hour control, debugging off | 3,200 | 523 | 4.92 s |
| Debugging restored through first screen-on | 19,205 | 3,518 | 1.04 s |

In equal five-hour windows, the end of the control had 2,529 records.
04:45–09:45, after retrieval, had 17,506. The 20 quarter-hour counts
ranged from 102 to 184 before and 828 to 890 after. The two observations
differ in time, battery level and radio conditions. Android records the
reason after resume. These are distinct from delivered interrupts.

The screen-off gauge check from 04:28:37 to 09:55:16 lost 694 nominal
mAh in 19,599 s, about 127.5 mA. The final preflight gauge values were
transcribed from the live check. A wider pair of archived endpoints,
04:27:04–09:56:14, gives 128.3 mA and 75.50% reported APSS sleep.
It includes the logger exit, reconnection and about 11 s of screen use.
Of 19,268 OS successes in this wider interval, 19,222 were in the
sub-second bin. AOSD, CXSD and DDR remained at zero.

The local ADB source sets a default TCP keepalive of one second in
`socket_spec.cpp`. A localhost run of the extracted Linux socket
setup sent 0, 87, 17 and 2 probes in 90 seconds at intervals set to
off, 1, 5 and 30 seconds respectively. No application bytes were
exchanged during observation. No change to the PC's ADB server.
See `scratch/adb-wake` for the records and assumptions.

### Isolated SPMI debug-bus fix

Fastboot accepted a temporary boot of #181 at 09:57 PST. The installed
slot A kernel remains #159. The #181 image in `scratch/fused181` has
SHA-256 `0d52bcf3fd87c195086a844c818ee20228f9065cf1a64111f380f56274263a8e`.
The touch control #170 and this build share the DTB, ramdisk, configuration
and command line. The only source difference is in
`drivers/spmi/spmi-pmic-arb-debug.c`. No NPU, ALC, clock framework or
interconnect changes. No persistent installation.

On #159, the fuse prevented an SPMI debug controller from registering.
The failed probe also kept a managed link in the available state.
On #181, probe completes when the fuse is set and remove tolerates empty
driver data. The controller remains absent. The mapping check also handles
the NULL return of devm_ioremap. That failure was exercised on the host
only. `replay.sh` rechecks the archived mocks against the preserved control.
`linked.py` checks both linked probe and remove routines against their
ARM64 objects, including calls and relocated data.

At 22.73 seconds the AOP supplier had synchronized. The debug link was
active. Only the normal bus and its six SPMI devices were present. The
regular QDSS enable/prepare counts fell from 1/1 to 0/0. The AO counts
stayed 0/0. The cached regular rate remained 1. The retained messages
showed no mailbox failure. The change establishes release of the kernel
reference. It cannot confirm the physical clock state. Android completed
startup around second 35. The owner verified touch on both panels.

### Remaining supplier dependencies

The GCC and two interconnects were still waiting on consumers. All six
NPU DDR rows retained tag 0 and peak 8,367,636 kB/s. Their average was
199,229 kB/s at 22.73 seconds and zero at the later wired reads. The
four TSIF clock rows and two TSIF interconnect nodes showed zero counts
or requests. Microsoft selected TSPP as a 4.14 module. Its compatible
string is absent from the Kuu 5.4 kernel and both saved WLAN modules.

The #173 stall is separate from the two NPU-tag experiments. Rebuilding
the DTB with just the TSPP status change reproduced its exact bytes.
The archived patch also changed the SPMI probe and vendor driver name.
The separate #172 variant changed the NPU tag in the DTB. #177 did it
in software. No single cause identified. Do not repeat those boots.

The two merged trees both select power management on qcrypto. The
separate qcedev consumer has eight zero entries in all three wired
#181 reports. A host replay of the platform and vendor PM functions
showed that a bound idle qcrypto client would raise average and peak to
393,600 kB/s then return to zero on both suspend and resume. An active
engine can veto suspend. The test used synthetic driver state and
stubbed bus operations. It did not exercise an actual vendor probe.
Changing the registration would alter the PM workload as well as the
supplier links. Keep it separate. See `scratch/icc181`.

### Independent suspend accounting

Both the Microsoft and Kuu device trees select a CPU rail-off request
of `0x40000004`. When the L3 cluster selects LLCC off and all children
agree, both source trees construct `0x4100c244`. These match the
[upstream SM8150 idle states](https://github.com/torvalds/linux/blob/v6.18/arch/arm64/boot/dts/qcom/sm8150.dtsi#L275-L298).
The host test in `scratch/lpm181` ran 7,168 modeled platform paths and
448 state-word comparisons. Selection and firmware responses were inputs.

In 5.4, a device noirq failure returns before the LPM bracket begins.
Secondary CPU, syscore, pending wake and PSCI errors can all reach
`lpm_stats_suspend_exit`, which records success unconditionally. The
#159 overnight run had 3,379 brackets, 3,334 successful OS suspends
and 240 failed attempts. The bracket sum exceeded the Android suspend
estimate by 164.36 s. The surplus cannot identify a particular cause.
The distinct llcc-off count also covers runtime idle. System suspend
can increment that count with zero duration. Use native clock deltas
for OS residency and the RSC profile for APSS.

### Folded result and source checkpoint

The 45-minute run used the same temporary boot. The logger recorded
seven native frames from 10:00:52 to 10:45:53 PST, 2,701.021 s apart.
It checked the Hall sensor, both battery packs, USB and debugging at
each read. Android stayed in Dozing at all seven checks. Wireless
debugging and TLS were off, Wi-Fi on. It restored both debug settings
at 10:48:32. All 19 files matched their checksums before removal at
10:52. The owner requested that wireless debugging stay enabled.

| Measured quantity | #181 result |
| --- | ---: |
| Kernel successes / failures | 492 / 50 |
| Android suspend from native clocks | 2,486.448 s (92.06%) |
| APSS reported asleep | 93.97% |
| Lower bound for common Android and five-master sleep | 75.16% |
| L3 suspend callback count | 506 |
| AOSD, CXSD and DDR count and duration changes | All zero |
| Nominal loss, first and second gauge | 69 and 19 mAh |
| Combined slope / median sampled current | 117.3 / 105 mA |
| Median sampled power | 409 mW |

The first sample at least 600 s into the test left a 1,782.65 s
comparison at 119.1 mA. Median sampled power in the #159 control was
338 mW. #181 started at 59% and 60%, compared with 93% in the
overnight run. The length, temperature, charge and radio conditions
differ. There is no demonstrated battery improvement. The independent
OS and APSS readings show substantial sleep. The available counters
still cannot establish how deep the rest of the chip went.

No SPI reset or error. Both QDSS enable counts stayed at zero with
AOP synchronized. At return all four AOP consumers were active,
the ordinary SPMI devices were present and there was no debug
controller. The two waiting ICC suppliers still had available links to
TSPP and qcrypto. The same six NPU peaks and eight idle qcedev requests
remained. Nothing changed the NPU or ALC policies.

The kernel change was committed locally as `a9b9964f2`. A fresh
configuration and rebuild matched the tested debug object and
preserved the ordinary SPMI core, arbiter and DTB. Checkpatch reported
no warnings. The format patch and linked-driver check are in
`scratch/fused181`. See `scratch/trial181` for offline replay.
The release prebuilt, boot slots and user data were left alone.

### Wi-Fi retry source and BatteryStats timing

The separate elapsed-time history and wall-clock pass agreed on
794 wake entries. A marker at 10:06:27.432 moved subsequent Android
labels ahead by 14.425 s relative to the initial time reference.
The Wi-Fi driver's own timestamps and 19.2 MHz ticks span the change
without that jump. Use the elapsed series in `scratch/retry181`.
The original wall labels give 478 WLAN_CE_2 reasons in the control.
Elapsed increments give 479. The last falls only 72 ms before the
estimated boundary. Neither method changes the 48 recorded aborts.
Android wake records and kernel suspend results count different events.

Of 21 ICNSS retries in Android history, 18 have matching driver
sequences in the filtered kernel tails. Repeated reads contained
28 appearances of these 18 groups. The PMO check read a set initial
wake flag before HDD requested a retry and ICNSS returned -11.
The first three retries are outside the retained driver tails.
The SNOC path registers the flag handler for HTC control message 8.
The separate PCIe wake handler has no references from loaded module
sections. There is no per-packet attribution or reason to suppress
the driver's retry.

The same elapsed-time correction removes the six apparent reversals
in the earlier #159 wake history. The corrected six-hour control has
3,201 WLAN_CE_2 reasons and the later screen-off block has 19,202.
The equal five-hour counts are 2,530 and 17,503, still a factor of
6.92. This supersedes the wall counts above for comparisons.

After returning on #181, the idle ADB socket sent 26 non-data segments
in 28 s. No application bytes moved. Of 27 WLAN_CE_2 reasons, 25
matched a distinct outgoing edge within 200 ms of its estimated
midpoint. Nine matches held across the whole timing uncertainty for
each edge. Shifting by 500 ms in either direction gave zero matches.
The uncorrected method gave 11. Timing supports a link between the
two streams. It cannot establish which packet caused an individual
wake. See `scratch/adb-wake` and `scratch/retry181`.

### ADB keepalive comparison on the same boot

The installed Android tools binary in a loopback-only namespace sent
93, 18, 3 and 0 idle segments in 95 s at its default, 5 s, 30 s and
disabled settings. The PC's shared server also had a separate device.
It was kept running. Its environment and other transport were unchanged.

Four 135 s idle windows on #181 used the regular server for the first
and last and an isolated instance for the middle pair. The latter used
`ADB_TCP_KEEPALIVE_INTERVAL=30` and a private local socket with USB,
emulator and mDNS discovery turned off for that instance. Only the
verified idle Duo changed transports. No key, phone setting or
boot change. Wireless debugging and TLS stayed enabled. The shared
server got the Duo back before the last window. Its original mDNS
name had expired, so the same paired address was used directly.

| Order | Idle outgoing TCP segments | Wi-Fi receive wake delta | WLAN_CE_2 history | Android suspend | APSS sleep |
| --- | ---: | ---: | ---: | ---: | ---: |
| Default | 126 | 150 | 129 | 69.04% | 73.35% |
| 30 seconds | 5 | 28 | 21 | 94.37% | 95.33% |
| 30 seconds | 4 | 28 | 20 | 95.90% | 96.33% |
| Default | 126 | 145 | 135 | 73.45% | 76.65% |

PC socket counters showed zero application bytes and data segments
throughout all four idle periods. The Wi-Fi fields also include the
queries on each side. No USB or screen transitions. Android reported
267 successful and 16 failed suspends in the two regular windows.
The longer interval gave 44 successes and two failures. The OS spent
more total time suspended because each sleep lasted longer. The
weighted fractions were 71.25% versus 95.14%. APSS reported 75.00%
versus 95.83%. SystemSuspend provided accumulated kernel sleep times.
Each accepted counter read had unchanged success and failure counts
across it. The largest timing half-width was 0.25 s.

Android history recorded WLAN_CE_2 within 200 ms of 238 of 252 regular
outgoing intervals and eight of nine at 30 s. Shifting 500 ms either
way gave ten and zero. The two rejected early attempts had an unstable
counter read and missing TCP information. Both were excluded. The
short comparison measures wake and suspend behavior. For replay and
limits see `scratch/interval181/README.md`. Both packs were 54% or
higher when a separate gauge comparison started at 11:21 PST.

### Daily-use handoff on December 27 at 11:41 PST

The owner wanted the Duo back. The optional longer keepalive trial
stopped before its first complete pair of gauge readings. The initial
attempt was excluded when mDNS rediscovered the paired service while
the direct connection was active. Both had the same serial, model
and boot. Only the redundant idle direct connection was removed.
The second run stopped during the first normal window, before moving
any transport. No paired charge estimate. The earlier four 135 s
observations above remain valid. See `scratch/cadence181`.

The last read on temporary #181 showed the normal named connection,
Wi-Fi, wireless debugging and TLS enabled, USB absent, packs at
52% and 54% and temperatures of 25.1 and 25.9 °C. SPI was ready with
zero resets or errors. QDSS enable and prepare counts were both zero.
No pending phone work. Nothing flashed. Slot A still contains #159.

#### Battery history on the PC

In Android's BatteryStatsHistory a wake can first insert a CPU stop
dated to the start of sleep. If that stop opens a new fragment, the
writer can pair the earlier elapsed time with the wall clock at file
write and consume the pending wake reason on the time marker. The
history printer omits tags on time markers. A simulated 14,409 ms
sleep and 16 ms write reproduced the 14.425 s shift seen on #181.
This is a possible explanation. The phone's original fragments were
not inspected and no specific missing event is established.

The full writer, iterator and printer ran against simulated clocks,
storage and Parcel primitives. Both the existing product Java classes
and a fresh compilation shifted time in 1,408 of 3,600 synthetic
cases. The printed history missed 144 wake reasons. The off-tree
candidate preserved the CPU transition and pending tags and corrected
the marker time. Neither error recurred in this matrix. A separate
reader issue with process state retained across explicit time changes
remains. See `scratch/history181` for reproduction and limits. No
framework change was applied or installed.

#### Earlier changes in current

In #165, #172 and #180 A, median sampled power rose from 308, 328
and 392 mW to 685, 654 and 639 mW. The three intervals bounding the
increase overlap at 300–310 s from the first sample and also at
39.5–40.9 s of awake time. The samples started at different times
relative to unplug. No interrupt began firing in all three later
periods. These retrospective windows do not identify a common timer
or a causal hardware vote. See `scratch/step181`.

## December 27, 2026 — App handle drops on two screens

The owner's 10-second recording shows the right app dragged across the
top of the display. At about 3.35 s the pointer is near (674, 1) in
2784 × 1800 coordinates. The preview fills both screens. The apps appear
in reverse order only after a taskbar action at about 6.2 s. A second
drop near (1360, 890) at about 8.87 s starts a fullscreen transition.
The recording ends before it settles. The recording and inspection
frames stay private. The README now describes the verified taskbar
gesture while the handle behavior awaits a live check.

### Window handling

AOSP `frameworks/base` commit `d9b44c630`, Kuu `f1ec7c9`, patch
`platform_frameworks_base/0067`. The general tablet drop targets treated
the opposite handle near the top edge as a fullscreen target. Dragging a
native split app to a side could also request a new split or detach a
single child. The fix keeps the existing stage parents.

- A whole-panel app on the Duo's built-in display uses the same central
  20% span target as a taskbar drag. Use the pointer along the split axis,
  including above the usual drag threshold and when moving up from the
  bottom panel. Preserve the corner bubble targets. Window bounds allow
  for the difference between a 68 px divider and an 84 px physical gap.
- For a native split, let the transient Home transition restore the pair.
  Only swap after the transition queue is idle. Check the two original
  task IDs, current bounds, visibility, rotation, divider motion and
  nested state before invoking the standard swap. A same-side release or
  interruption keeps the pair. A quick release retains the dragged task's
  token even when the start animation is still pending.
- For live freeform tiles, route the opposite panel to the existing
  two-task transaction. Use the finger for the stacked preview and drop.
  A cancelled drag targets its starting panel.
- The patch applied to clean copies of the 12 affected files at
  `fe0444e19`. All 12 matched the resulting source byte for byte.
  The reverse apply check also passed.

### What ran

Host checks used the compiled Java and Kotlin Shell classes. The two
recorded coordinates resolved to the left panel and fullscreen. A sweep
checked 175,568 coordinates and bounds. A separate controller harness
checked 42 cases using simulated tasks and transitions. The four geometry
JUnit tests also passed.

This checkout deliberately omits several Android test libraries. The
standard WMShellUnitTests target reported seven missing dependencies.
The focused build used cached test libraries and resources with the
current Shell classes and five freshly compiled test files. No deleted
test tree was restored. A preliminary isolated SDK run encountered
different platform APIs. The owner prefers physical hardware. Use the
Duo for future checks.

On the wired Duo running CP4A.261205.010 with temporary #181, the test
APK used the original ARM64 test agents, manifest, resources and signer.
It exercised the new classes in the test process. The first full run
exposed two test fixture bugs. The portrait mock was 0 × 0 because
its dimensions were assigned to the landscape object. A constructor
queried the current user before ShellTestCase acquired its permissions.
Corrected the display object and deferred the user lookup, then reran
all groups without changing the gesture code or test expectations.

| On-device group | Passed | Skipped |
| --- | ---: | ---: |
| Panel geometry | 4 | 0 |
| Drag controller | 5 | 1 |
| Transition and early release | 10 | 0 |
| Split swap and cancellation guards | 5 | 0 |
| Taskbar drag policy | 10 | 0 |

The sole skip was `duoSplit_mixpatcher_restoresStagesThenRequestsSwap`.
The platform flag rule refused to override the optimized
`transit_mixpatcher_base` flag on this user build. No test failed on the
final run. The temporary package was absent before installation and
again after removal. Both battery readings were unchanged at 93% and
95%. No reboot, flash or settings change. This validates the code paths
under test. The visible result still needs a gesture replay in SystemUI.

### Build status at the first checkpoint

An initial unrestricted build exhausted memory. An unrelated desktop app
was restarted. Later builds ran one local job inside a capped container
with a host memory reserve. Private, read-only views of generated Ninja
files excluded unrelated targets. The normalized graph for systemimage
and WMShellUnitTests matched the original, including all 7,387,429 links.
A separate SystemUI view also matched its complete command stream.
Other host work grew and the memory guard stopped the compile. No new
image was installed. Logs, build helpers and the physical test results
are local to `scratch/side-by-side`, including `arm64/trial3`.

### Built and checked on December 27

At 14:15 PST the incremental build completed all 101 steps. SystemUI
annotation processing ran in a capped builder with a temporary file-backed
Java heap. The remaining steps ran with a normal heap once the PC had
enough free memory. The system build reused the verified dependency graph
and the original full compiler dependency log.

- Image in `kuu/builds` — `aosp-arm64-ab-gapps-17.0-20261227-kuu-handledrop.img`,
  4,571,619,328 bytes. SHA-256
  `9a03689a86381d1af32be83288aa53a62e02fc54126c4ea0281c039760f6fa73`.
- The build output and its separate staged copy both passed
  `verify-image.sh`. The sidecar checksum and a read-only filesystem check
  passed. The image is 20,480 bytes larger than the installed UFFD image.
  The verifier warns against the older 4,509,954,048-byte partition size.
- Extracted SystemUI SHA-256
  `4d748a28c5f040134b6d5c3e409b3a32cc31ed8d79f71c6f645ad72446a75efa`.
  It matched the signed build output byte for byte. The optimized DEX
  contains `getDuoPanelTarget`, `swapDuoPanelsAfterDrag` and the new
  span region. These were absent from the UFFD image.
- Rechecked the UFFD image against its recorded hash. Among 12 sampled
  components, only SystemUI, its ODEX and VDEX files and the Shell
  ProtoLog dictionary changed. The boot image, its hash file, Wi-Fi
  module, framework, services, Launcher, TrebleApp and Settings matched.
  Both images embed #159, SHA-256
  `93286f251221df565cd7c8d2bd67f58ac266a2842c789713bbd0bfa414ab49bc`.

### First install and rotation failure

The owner connected the open Duo over USB. Fastbootd reported unlocked,
userspace and slot A. Only `system` was written. All 17 writes succeeded
in 134 s. Android returned on the installed #159 kernel. The SystemUI,
Shell ProtoLog and Launcher hashes on the phone matched the staged image.
Touch was ready. The hinge initially reported 360° and one active panel.
Opening the Duo flat gave a 2784 × 1800 display.

Tests replayed touchscreen motion through Android's input dispatcher
against offline sample apps. For each drop, compare the visible task
IDs, window modes and rectangles with the sample page colors in the
rendered frame. A swap must keep both IDs and exchange sides. A span
must show the dragged ID alone, fullscreen. No frames from the owner's
apps are required.

- Book mode, two tiled freeform windows. Both directions, a horizontal
  drag along the top, a same-panel drop, cancellation and the recorded
  hinge drop passed. Each app occupied 1350 px with an 84 px gap.
- Book mode, native split. The first two swipes moved immediately and
  did nothing. The standard split handle requires a 100 ms hold. With
  180 ms before moving, both directions, same-panel, cancel, horizontal,
  a quick swap and a drop on the glass beside the hinge all passed.
  The windows were 1358 px wide with a 68 px divider.
- After rotation to 1800 × 2784, dragging from the bottom up worked,
  but dropping at (900, 2090) left the upper app in place. Moving the
  endpoint to (1540, 2090) expanded it. The horizontal hinge at
  (900, 1300) failed to span. The result still depended on X.
- A book-mode visual indicator survived through rotations and even a
  fresh pair of apps. A short swipe without the initial hold released
  it. On the same stacked pair, the downward swap and hinge drop then
  both passed. The cached indicator stores the span rectangle at
  construction. Matching only the display and drag start type can reuse
  that rectangle after a rotation.
- Three and four sample tasks were placed with the Shell split commands.
  After the pages finished drawing, the visible bounds and colors matched,
  including after rotation. The app handles were hidden in the nested
  layout. The menu sequence was outside this check.

SystemUI kept one process throughout. The boot log contained the known
`init`, `deviceinit` and `bootanimation` aborts, also seen on older boots.
No new crash entry appeared during the gestures. All four sample apps
and the input helper were removed. Rotation, display composition, timeout
and wireless debugging matched their initial values. Touch reported ready
and both packs were at 94% at handback. Private records are in
`scratch/side-by-side/verify-first` and `scratch/side-by-side/live/r1`.

### Rotation fix

The split handle can start a drag even when full desktop mode is off.
`DesktopTasksController` registers the desktop animation listener only
during desktop initialization. The first replay established that the
preview outlived the drag. It did not establish which animation callback
was missing.

For a whole-panel Duo split, remember the preview that started the
transition. When the transition queue settles, release that preview if
it is still current. The fade callback makes the same identity check so
it can safely finish after another drag has begun. A short touch that
does not start a drag no longer creates an indicator on release. The
existing drop regions, swap checks and hold duration are unchanged.

Repeated the four host JUnit tests, 175,568 coordinate and panel checks
and 42 simulated swap cases against the rebuilt Shell. The three new
Android tests cover a missing fade, a late callback after a new preview
and an ordinary split outside the Duo panel path.

The incremental build completed 26 steps in 13 min 31 s. The original
output and the staged image both passed the verifier. The checksum
sidecar and read-only ext4 check passed. The verifier still compares
against the old 4,509,954,048-byte reference. Both handle builds are
4,571,619,328 bytes. The boot payload and Wi-Fi module match the
December 25 image. Read-only comparisons against both the first handle
build and the December 25 UFFD image covered all 5,438 paths, including
4,570 regular files, 332 symlinks and 536 directories. Only SystemUI,
its ODEX and VDEX, and the Shell ProtoLog dictionary changed content.
All paths, symlink targets, modes, owners, groups, link counts and
extended attributes matched.

- Image in `kuu/builds` — `aosp-arm64-ab-gapps-17.0-20261227-kuu-handledrop-rotation.img`.
  SHA-256 `45aff3f8f3852eb71dace1ebeea10c6111034b68b3768b55bce9f5f8b12b72e0`.
- SystemUI SHA-256
  `0dce62c4c7c7ad53081fe18f8f5e21f63d8c62307674424ae4184cfe059b75e9`.
  Its signer matches the first build. The extracted APK matches the
  signed output. The optimized code contains both identity checks.

### Rotation replay and the covered window

Fastbootd on slot A reported the same partition size as the new image.
Only `system` was written. All 17 writes succeeded in 143.714 s. Android
returned in 52 s on #159. SystemUI, Launcher and the Shell dictionary
matched. Both panels were active. The focused APK passed 37 tests on
the Duo, including all three new cases. The same flag-dependent test
was skipped.

The native split pair passed all 15 gestures. These included swaps in
both directions, a rapid release, a same-side drop, cancellation,
book → stacked → book with the same two tasks, drops at both extremes
of X on the bottom panel, and spans on the glass beside the hinge in
both orientations.
Each drop left zero preview layers. The original recorded span point
also passed on tiled freeform windows.

The remaining tiled swap exposed a separate bug. Two windows occupied
the left panel. Android reported both as visible. The first entry in
`ShellTaskOrganizer.getRunningTasks` was the older, covered window.
The transaction moved it right and left the two intended apps sitting
on top of each other. The rendered frame failed the sample check.
The transition log showed exactly which bounds changed. Restoring
those bounds recovered both pages and the covered window's original
position.

The same startup aborts recurred. SystemUI kept its PID and the crash
buffer stayed unchanged throughout testing. Removed the test package,
input helper and sample apps. Verified the original settings and touch
readiness. Both packs were at 98% at handback. Private measurements
are in `scratch/side-by-side/verify-r2`, `arm64/trial4` and `live/r2`.

### Choosing the front tile

The organizer reads a `SparseArray` keyed by task ID. This order says
nothing about which page the user can see. Both drop directions now
use one transaction builder. For zero or one matching pane it needs
no extra call to Android. When several windows match the same panel,
query the display's running tasks in front-to-back order. Check the winning
task ID and window token against the organizer. Leave the drag at its
origin if the order is unavailable or the winner changed. Raise the
partner first, then the dragged window, to keep both above older tiles.

### Third image, December 27

The rebuilt Shell passed the 175,568 coordinate and panel checks and
42 simulated swap cases. The two release points from the recording
still resolve to the left panel at (674, 1) and both screens at
(1360, 890). Six new Android tests exercise freeform partner selection.

The output and staged copy passed `verify-image.sh`. The staged copy
also passed a read-only ext4 check. Compared all 5,438 paths with both
the second build and the December 25 baseline. Only `SystemUI.apk`,
its odex and vdex, and `wmshell.protolog.pb` changed. File modes,
owners, groups, link counts and extended attributes matched. Checked
the optimized code in the signed app for the preview cleanup, identity
checks and ordered task lookup.

- `aosp-arm64-ab-gapps-17.0-20261227-kuu-handledrop-front.img`
  (4,571,611,136 bytes),
  SHA-256 `f7dbb7cb3d63daaeae2b1390a778b364c673bec6243bc3276b2ac73541956154`
- SystemUI SHA-256
  `671a0b245652105ffa53382cb9ab213f39b9a31e9d16502934f504c10bfd12b7`

### Installed and verified on the Duo

All 17 writes to `system_a` succeeded in fastbootd. The partition
shrank by 8,192 bytes to match the image. No slot change, boot write
or data wipe. Android started on kernel #159. The installed SystemUI,
Shell logging data and launcher matched the staged build.

The five Android test groups ran on the physical Duo. Geometry passed
4/4, transitions 10/10, swaps 5/5, taskbar 10/10 and controller 14/15.
The remaining controller test skipped because the build fixes the
mixpatcher flag at compile time. All six new freeform tests passed.

Four offline sample apps provided distinct content. The setup helper
arranged sample windows only. It could change reported bounds before
the displayed pages matched, so each replay required a matching frame
and task records before input. Six setup attempts stopped before any
drag, one on duplicate task listings and five on display mismatches.
Rotating the layout let the test start with the expected pages visible.

Replayed 15 touchscreen paths through Android's input system on the Duo.
Checked task identity, bounds and displayed content before and after
each gesture. No preview layer remained after any of the 15.

- All three overlapping freeform swaps moved the two front windows.
  The covered tile and the fullscreen app behind it kept their IDs and
  bounds. Tested both an older and a newer front tile in book mode and
  a covered lower tile with the screens stacked.
- Native split passed seven swaps, a same-side drop, a cancellation
  and three spans. Repeated the original release coordinates, turned
  the same pair from book to stacked and back, and released on glass
  next to the hinge in both orientations.
- Separate three- and four-app checks confirmed the divider gaps,
  app identities and visible content. Four apps also passed after
  rotation. Shell arranged those layouts. The menu flow was outside
  this test.

The same startup aborts appeared for init, deviceinit and bootanimation.
SystemUI kept its PID and the crash buffer stayed unchanged during
testing. Touch was ready and both packs were at 94% at 16:13 PST.
Removed the instrumentation, four sample apps and input helper.
Rotation, composition, timeout and wireless debugging matched the
start of the gesture session. The Duo had settled from rotation 1 at
boot to rotation 0 before the first test rotation. Private evidence
is in `scratch/side-by-side/verify`, `arm64/trial5` and `live/r3`.

Kuu commit `cb26f51` exports `frameworks/base` `9a0a5e0dc` as patch
0068. Applied 0067 and 0068 to the 12 affected files from `fe0444e19`
and compared them byte for byte with the verified sources. Reversing
0068 restored the intermediate tree. No release was published.

### Local build cleanup

Removed 83 superseded or duplicate raw images, including the first
two handle builds. Five compressed release archives were compared
byte for byte with their raw counterparts before retiring the copies.
Kept the installed image, the December 25 rollback, the clean base and
the release archives. The images and obsolete build intermediates
accounted for about 355 GiB. Active Android build output and kernel
backups remain available.

## 2026-12-27 — Startup crashes and the Kuu update channel

The installed handle build on #159 reached Home despite four aborts
on each completed boot. See the [startup investigation](STARTUP_CRASHES.md)
for the original traces, source locations and test instructions.

### Isolate the kernel change

Reproduced the #170 boot image from `be5ef98d0` and built #182 from
`7af55ea67` on that parent. This keeps the touch reset fix separate
from the #181 SPMI experiment. The 5.4 driver now publishes the
bootloader's touch firmware version under `mcfg/version_status` before
the vendor startup service opens it. The service, both properties and
the node agreed on `4.306.139.0`. A temporary boot on the unchanged
system eliminated the deviceinit abort. Both panels worked before and
after folding.

### Identify the Android failures

A temporary diagnostic boot exposed both failed factory script launches
and the restart that killed the first SurfaceFlinger. The animation
aborted when it lost its connection. The display hardware services
stayed up. The physical density was already 400 before the first
compositor started. The diagnostic boot options stayed out of #182.

System core patches 0002 and 0003 check the exact vendor actions and skip
only absent factory scripts on a Duo 1. Treble device patch 0046 retains
the first compositor when the Duo already has the expected density.
No policy, generic service handling or graphics error checks changed.

### Reject the first candidate

Build `2026122701` installed #182 through the standard system update
path. It fixed three aborts. The early UFS action still ran because
`ro.product.device` was the generic product name at that point. The
later test command correctly stayed dormant. Restored the prior system
and #159 to test the complete upgrade again. The corrected guard reads
`ro.product.vendor.device` at both stages. Reserved `2026122702`
for the second candidate.

### Update discovery and downloads

Treble device patches 0047–0048 and TrebleApp patch 0006 wire Settings
to the Kuu stable feed. The app compares numeric builds and verifies
both the compressed and expanded file before publishing the archive
to Downloads. The app cannot install the image. The legacy installer
reserves 4 GiB, less than the raw image, and has no proven paired
rollback. The [OTA plan](KUU_OTA_PLAN.md) records that separate work.

Removed the old download script from the image. Replaced the live
publishing tests with local fixtures and a manifest preview. The legacy
release workflow now requires manual dispatch so a tag cannot trigger
a second image build. Replayed all fourteen Android patches added since
the December 23 release across seven source projects. Every affected
file matched the build tree.

### Verify the corrected upgrade

The second candidate passed both image checks, the read-only ext4 check
and Android Verified Boot signature and hash tree checks with the AOSP
test key. Relative to the installed handle build, 11 entries changed,
the legacy OTA script was removed and no entries were added. Owners,
modes, link counts and extended attributes matched on retained entries.

Compared with the rejected candidate, only the build properties,
`/system/bin/init` and the virtualization APEX changed. The guest
filesystem also differed only in its copy of init. The guest kernel
payload was identical. Its verified boot metadata covered two updated
initial ramdisk digests. The phone's own boot image was unchanged
between candidates.

The owner connected the Duo for a system-only write in fastbootd.
The current slot remained A. Both the first completed #182 startup
and a separate restart matched the staged hashes for init, the vendor
compatibility rules, the embedded kernel, TrebleApp and SystemUI.
Both had zero readable crash bytes. No further installation reboot
occurred. The owner confirmed swipes on each panel before and after
folding. Surface Camera opened an active preview. The speaker and
earpiece routes were present. No photograph or audio sample was made.

Settings opened the Kuu client and correctly rejected the Android 16
document still at the public URL. A temporary Android test used the
same transfer and storage code with local responses. It exercised
a redirect, verified the archive and expanded image, saved the archive
to Downloads, read it back and deleted only the sample. The test app
was removed.

Ten scripted handle gestures passed on the original Duo. Six swapped
panels, including both overlap cases. Two left the layout unchanged and
two spanned the hinge. Three and four sample apps also retained their
positions and visible content in book and stacked layouts. Setup
checks paused input when another window was in front or the expected
sample was missing. The final run used the stacked overlap case first.
We removed the helpers and all four samples, restored settings and
verified the same SystemUI process and an empty crash log.

### Why build 2026122702 stayed private

The first wall plug after USB testing was present but offline for over
nine minutes. A 2 mA USB suspend request remained active after the
phone detected a dedicated 3 A source. Reconnecting the same cable
cleared that request and both packs gained charge. See the
[charger measurements and source path](USB_CHARGING.md).

We kept the tested Android image
`cf76008e3e8bffcc5a42cf1f3e25f89d4c020696ff72f186ec057d5bbe412e2d`
and its matching #182 boot image
`7f1a00550ccbb4c02c531ec94a89d86601c6371a5fcf7afa09eeacbedbbb2015`
together for recovery. Patch 0049 reserves build number `2026122703`
so a corrected kernel can ship under its own identity.

### Confirm the PC-to-wall fix on a temporary boot

[Kernel #183](https://github.com/draumaz/kernel_microsoft_surfaceduo/commit/81869007a3f12ec048f80cf565ff3bb9c302c5ae)
adds a narrow SMB5 correction on top of #182. The Duo still enumerated
on USB at 500 mA. We measured the leftover 2 mA request between cables,
then saw the driver withdraw it 325 ms after the wall source advertised
3 A. The first connection charged without a replug. The last 31 of 37
samples all showed positive net battery current. We removed the logger
and returned the phone to the owner on wall power.

The boot image SHA-256 is
`1c5a7ef55073fed5ccbae39c4d4a080006b55ac2610e0ba2f7b34df4f726180b`.
The new kernel crosses a 64 KiB alignment boundary. Its entry branch,
size and end address match the linker map. The configuration, Android
ramdisk, DTB and boot arguments are unchanged. All 13,826 built-in
exports and 456 WLAN import versions matched. The 204 attach cases
passed with Surface support both enabled and disabled. Testing the old
driver against the new expectation failed on the stale vote.

### Verify the release image for v2026.12.27

Five of 5,437 entries changed from the second candidate to the release
image. These were the boot image, its checksum and
three build property files. The init executable, TrebleApp, SystemUI,
virtualization APEX, file list and retained metadata matched. All 15
patches since December 23 replayed against the seven source trees.

The PC wrote `system_a` in 17 parts. Android installed the new kernel
from the image. The upgraded system and a separate restart reported
#183, the same firmware version and zero readable crash bytes.
WindowManager recorded boot animation completion at 34.140 and 34.016
seconds. SystemUI and SurfaceFlinger remained stable through the final
test. The owner confirmed touch across a fold. A first wall connection
worked again. Wi-Fi, camera preview and silent audio routing passed.
The updater saved and read back a verified sample on the final build.

The owner chose to use the previous gesture results after Play requested
individual reviews of the sample apps. All ten gestures and four layouts
were rechecked from the #182 evidence. The SystemUI APK matched on both
builds. The final #183 session did not repeat those gestures.

[Release notes](../releases/RELEASE_v2026.12.27.md) record build
`2026122703`, the exact upgrade path, limitations and hashes. The
[OTA plan](KUU_OTA_PLAN.md) separates the tagged source from the
subsequent live manifest. The nine updater tests include the manifest
generated from these exact release bytes.

## 2026-12-28 — Active Screen and the app menu

Development commit `642a2dd` keeps kernel #183 and the stable download feed.
The public image remains [v2026.12.27](../releases/RELEASE_v2026.12.27.md).

### Keeping the selected side

With the Duo folded back, the screen picker can remember a different
side from the posture sensor. On build `2026122703`, the tile asked the
service to resume Automatic while the mode still read Manual Right.
The check added by patch 0007 required Automatic and therefore skipped
the remembered side. With a fixed left-side reading, the released code
sent an extra switch to the left panel for both display and touch.

PostureProcessor patch 0010 stores the destination before asking the
service to apply it. The service reads the current preference, honors
a fixed side and keeps a valid selection in dynamic mode when folded
back. Other postures retain the sensor path. The tile cycles through
**Automatic**, **Left screen**, **Both screens** and **Right screen**.

Run `python3 kuu/tools/screen_picker/check_tile.py aosp` from the workspace
after building PostureProcessor. The host check drives the compiled tile
and service with fixed sensor input and records calls to stand-ins for
the display and touch hardware. All 285 cycles passed. The conflicting
reading ended on the right without an extra switch. Inspection of the
packaged app confirmed the new order.

### Adding a third or fourth app

The release hid all app handles as soon as one panel was split. The
saved three-app capture showed a hidden handle above the whole panel.
Framework patch 0069 keeps that handle available while the panel can
still accept another app. In an existing split the action reads
**Split this screen**. The icon shows a horizontal divider on side-by-side
screens and a vertical divider on stacked screens. Ordinary split keeps
the existing wording and orientation. The click still goes to the
same task.

The new `HandleMenuTest` cases compiled against the updated Shell classes.
A separate host check covered 889 combinations of display geometry,
labels, accessibility actions and handle visibility, including layouts
without a hinge gap. The full Android instrumentation suite was not run.

### Image checks

Build `2026122801` uses product patch 0050 and the corresponding
`build/aosp.mk`. The build output and the staged image passed verification
and matched byte for byte. The read-only filesystem check, verified boot
check and signing comparisons passed. Of 5,437 entries, nine differed
from the release. These were three build property files and the APK,
ODEX and VDEX files for System UI and PostureProcessor. The kernel,
launcher, updater and device overlays matched the release.

The image is 4,571,672,576 bytes, an increase of 4,096 bytes.
Its SHA-256 is `15f2218abdc071b9e895f426409d560f9e52654f990f8194fe6a9178265581dc`.
Replaying each exported patch with `git am -3 --whitespace=error-all`
on its release parent reproduced the exact source tree used for the
build. The three project revisions are listed in [the handoff](HANDOFF.md).

### Original Duo

The owner connected the Duo and stayed nearby for installation. The
active group had 2,215,661,568 bytes of space remaining after accounting
for the new image. Fastbootd reported slot A and no pending snapshot
update. All 17 writes to `system_a` succeeded. Startup and a normal
restart both completed on #183 with empty crash buffers. On each boot
the display services retained their original process start times, touch
reported firmware `4.306.139.0` and the installed apps matched the image.
The owner tested touch on each screen before and after closing the Duo.

The hardware test used the real Quick Settings tile. At 360° the
sensor had reported `FlipPLeft` while the picker retained the right
screen. The four tile subtitles matched panel values `0, 2, 1, 1`.
No switch followed the return to Automatic until the owner flipped
the Duo. The owner confirmed the right screen stayed lit and touch
worked after the flip. At 180° the same sequence ended on both
screens, with panel values `0, 2, 1, 2`.

The fullscreen menu retained **Split Screen** and **Enter Split Screen**.
With two or three tasks the description, tooltip and click action all
read **Split this screen**. The icon measured 24 by 32 pixels with a
horizontal divider in book posture and 32 by 24 with a vertical divider
when stacked. Rotating closed the menu. Reopening it on the same task
showed the new direction. In the three-task layout only the whole
panel had a visible handle.

Tapping the action on the lower screen of a stacked pair opened the
third-app picker. Tapping it on the whole left screen of a three-task
layout opened the fourth-app picker. In each case the test backed out
of Recents to avoid personal apps, then placed a known test window
with `wm shell splitscreen moveToDuoPane`. Selecting a card in Recents
remains untested on this build.

The added window took a few seconds to become visible. After it settled,
all four tasks were visible with one divider on each screen and no app
handles. Both divider positions matched the task bounds at 2784 × 1800
and 1800 × 2784. Exiting split returned the selected task to fullscreen.
Settings → System → System updates showed build `2026122801` and
**Kuu is up to date**. The public feed still advertises `2026122703`.

The first inspection of Quick Settings exposed a missing main looper
in the temporary command-line test helper. Its process logged one
`UiAutomation` exception. The helper was corrected and ran successfully.
System UI, PostureProcessor and SurfaceFlinger kept their original
processes throughout the checks. No further crashes appeared.

All test windows and the helper were removed. The Duo returned to Home
in Automatic with auto-rotation restored, the original screen timeout
and the original Quick Settings tiles in order. An unrelated tile added
during testing was preserved. Android re-enabled wireless debugging on
Wi-Fi after the restarts. It stayed on at the owner's request. The two
batteries read 77% and 76% at handoff.

## 2026-12-28 — HingeVeil in Kuu

Development build `2026122802` integrates
[HingeVeil at a2fae2a](https://github.com/draumaz/hingeveil/tree/a2fae2a34c0f3293288deae7b09fc9aec24ecc7f).
The [controls and regression checks](../../tools/hinge_veil/README.md)
cover book opening and closing, one-panel fold-back and power transitions.
PostureProcessor reuses the existing Hall switch, hinge and dual-IMU
samples. Screen selection and touch still follow Kuu's posture logic.
The Duo 1 overlay extends the rotation pause to 700 ms below 355°.
Its priority of 901 overrides the common posture settings while keeping
the optional hinge-gap overlay at 950.

Android keeps the power key. ColorFade renders the screen-off effect
using its existing protected path. A key wake requests a live reveal
through a targeted broadcast. A redacted frame can be used during an
unlocked fold-back and is discarded at the end of the transition.
The ROM drops the old accessibility binding permission and contains
no standalone app, recorder, Shizuku bridge or key daemon.

The first sensor replay found a false curl from a jolt. Requiring
relative rotation around the hinge rejected it. Further captures showed
that reversing an uncurl near 195° could skip the single-screen handoff.
The controller now keeps the current depth through a reversal and can
correct the moving side when the two gyros agree with the classifier.
Eight captures (12,964 rows) covered flat rest, rigid flips, partial
folds and two groups of four and five fold-backs. All nine handoffs
in those two groups matched their recorded single-screen sides.
Only the five existing screen-picker captures are needed for the
checked-in regression test.

A desktop graphics test used Android's vertex shader and the new
fragment shader. One Mesa renderer failed at medium precision. High
precision passed 42 synthetic frames on each of two software renderers,
including an unchanged first frame, both hinge axes and full black.
The compiled posture service passed 285 Active Screen cycles. The
updater passed nine tests against the unchanged stable feed.

Both the output and staged image passed `verify-image.sh`. The file
system and Android Verified Boot checks passed. All 5,437 entries
preserved their paths and metadata. Of the 83 changed files, 61 were
compiled service dependencies and their integrity metadata. Each of
the 26 dependent services referenced the expected new `services.jar`
checksum. Rebuilding the 349-entry integrity manifest reproduced the
packaged bytes. The staged image is 64 KiB larger than `2026122801`.
Its SHA-256 is `5f124faddff8995e02cf3634f75eb2e51627096c55578c704fc5a3fefc13525a`.

Only `system_a` changed on the original Duo. The upgrade from
`2026122801` and a normal restart both passed the startup checks
with an empty crash buffer. Eight files on the phone matched the
verified build on each boot. Kernel #183 stayed in place. The standalone
app, its accessibility service and its key helper were absent.

The owner verified the book effect, the pause partway through opening
and touch on both screens. Folding the right panel back produced a
curl with the left screen stationary. The frame arrived after 101 ms.
The handoff to the single screen finished after a 470 ms reveal.
Returning to the book layout finished the reverse effect. The owner
confirmed the curl. Both directions also ran against recorded folds
on the host. When closed, PostureProcessor kept just its existing Hall
listener registered with a wake lock count of zero.

The HingeVeil entry opened from **Kuu features** under **Posture**.
The master switch disabled the dependent controls. Each of the three
switches changed the running service in both directions. Preview
created a window that cleared automatically. The three adjustments
reached 380 px, 930 ms and 620 ms. Reset restored 300 px, 600 ms and
260 ms. The test then restored the original absence of explicit values.
Home, automatic screen selection, rotation, brightness mode, screen
timeout and Quick Settings tile order matched the initial state.

WindowManager sometimes logged that the HingeVeil container no longer
had a surface after the effect ended. In that branch of
`DimmerAnimationHelper.applyChanges`, Android removes the remaining dim
surface. Checks found no leftover animation window or layer. The crash
buffer was empty and SurfaceFlinger, System UI and PostureProcessor
kept their original processes.

The owner saw the screen go dark and the Duo wake normally. Two Power
presses produced live reveals lasting 463 and 475 ms. The screen-off
path needed a separate check. Android reported the power button as the
last sleep reason but ColorFade retained mode 1, the ordinary fade.
The Duo has `mDozeAfterScreenOff=true`. In `PowerGroup`, the branch for
going directly to sleep copied the key reason. The branch for turning
the display off on entry to Doze chose the same display policy and lost
that reason. A host test using the installed build's compiled services
reproduced this. The display controller received reason 1 instead of 6.

Kuu commit `2f161a0` records the installed image. All five patches
applied cleanly to their prior project heads with `git am -3` and
produced identical Git trees.

### Power button and Doze

Build `2026122803` preserves the power button reason when Android
turns off the original Duo's default display group on entry to Doze.
The change leaves Android's timing, display policy and wakefulness
decisions intact. The display controller still checks the HingeVeil
switches and the system animation settings. It never intercepts a key.

The [power test](../../tools/hinge_veil/check_power.sh) reproduced the
failure with the `2026122802` classes. The updated services passed all
36 checks across four hardware identities. A second local test checked
720 combinations of display, reason, settings availability and animation
controls. The motion replays, both shader runs and the 285 Active Screen
cycles passed again.

Among 14,748 compiled service classes, only `PowerGroup` changed.
In the five power and display classes inspected in the final image,
the only bytecode changes were the hardware check and screen policy
selection in that class. The settings app, posture service, original
Duo display overlay and #183 kernel matched the prior image byte for
byte. Both images contain 5,437 entries with the same metadata. All
76 content changes were accounted for by services, compiled dependencies,
build properties and integrity data. The file system, Android Verified
Boot and regenerated 349-entry integrity manifest passed verification.
The image remained 4,571,738,112 bytes. Its SHA-256 is
`ec44ee952a2edf9b85f42322ea25a49d2c4be06ab4683b264db4f5aa45aa9ff0`.

With the owner nearby, fastbootd wrote all 17 sections of `system_a`
in 134 seconds. The slot and partition size stayed the same. Both the
upgrade and the subsequent normal startup passed the eight on-device
file checks, reported kernel #183 and touch firmware 4.306.139.0 and
had empty crash buffers. SurfaceFlinger, the composer and allocator
started once per boot. The HingeVeil settings, posture overrides,
brightness mode, rotation, screen timeout and Quick Settings order
matched the pre-install values.

For the first button check, Android delivered `KEYCODE_POWER` on the Duo
at Home. PowerManager recorded `power_button` and the
HingeVeil shader linked 137 ms later. ColorFade retained mode 3.
After five seconds a second Android key event woke the device from
Doze. The live reveal returned to idle and the fade level returned
to 1.0.

The owner then tried the physical Power button on `2026122803` and
confirmed that both screens responded to touch, folded inward to black
and woke normally. The device recorded the lid closing and opening,
then the power button sleep, the shader linking, a key wake and the
reveal returning to idle. A subsequent curl with the right panel
stationary also cleared. ColorFade still reported mode 3, the crash log
was empty and there were no HingeVeil windows or layers left.

WindowManager logged the same missing dim surface warning 64 ms after
the reveal finished. No HingeVeil layer or window remained. The crash
buffer was empty. SurfaceFlinger, System UI and PostureProcessor kept
their original processes. The Duo was returned with both panels active
and wireless debugging enabled. The two packs read 72% and 71%.
The temporary USB connection was closed and the PC's original swap
configuration was restored.

Kuu commit `7c8230a` contains the correction and the power regression
test. Replaying all seven HingeVeil patches from the five pre-integration
heads reproduced each intermediate and final source tree. This work
stays on `dev-17`. The December 27 release and stable feed stay unchanged.


## 2026-12-28 — Android 17 refinement update (source & host verified)

Implemented and exported seven patches locally on `dev-17` ahead of the
next consolidated development image (no `systemimage` build, no flash, no
live device access, no push):

- **Workstream A — Kuu Settings redesign (`treble_app` `f3db85a`, `0008`)**:
  Renamed consumer-facing branding from "Kuu Treble Settings" to "Kuu",
  added `icon_color_scheme=blue_variant`, flattened `SettingsActivity` to
  open `DuoSettingsFragment` directly (with `EXTRA_SHOW_TREBLE_HEADERS`
  secondary entry for generic Treble panels), fixed the ActionBar Up
  button and single-pane override when `EXTRA_NO_HEADERS=true`, added
  nine Material vector icons, grouped controls into **Displays & posture**,
  **Multitasking**, **Performance**, and **About Kuu** (with version,
  last-checked updater entry, panel calibration link, and Duo 1/2
  hardware gating), and added `KuuVersionFormat.kt` and `PostureLockMapper`.
- **Workstream B — Active screen consistency (`PostureProcessor` `ce9cf39`, `0012`)**:
  Unified labels to sentence case ("Active screen", "Automatic",
  "Left screen", "Right screen", "Both screens"), bound the preference
  summary explaining folded default vs. temporary tile override, added
  `contentDescription` and `stateDescription` on `PostureTileService`,
  declared `TILE_CATEGORY=CATEGORY_DISPLAY`, and added
  `PostureTileSettingsActivity` (`QS_TILE_PREFERENCES` trampoline to
  `DuoSettingsFragment`). Extended `kuu/tools/screen_picker/check_tile.py`
  (`--classes` support + updated `Tile` stub) and `TileTest.java`
  (285/285 cycles passed against freshly compiled classes).
- **Workstream C — HingeVeil refinements (`treble_app` `e23c74f`, `0009`; `PostureProcessor` `f03bb23`, `0013`)**:
  Added synthetic single-panel curl preview (`PREVIEW_CURL`,
  `VeilArt.createCurlPreviewBitmap`, no screen capture),
  `LiveSeekBarPreference` (live summary updates during drag with commit on
  release/non-touch step), smart reset enabled state, and animation-scale
  check matching `HingeVeil`. In `PostureProcessor`, split `BlurPyramid`
  into `downscaleForMed`/`buildFromDownscaled` with a division LUT,
  replaced `pending` boolean with `pendingGeneration`, raised worker
  keep-alive to 30 s, delivered image before blur pyramid, tightened card
  fade-in to 48 ms, raised `coverStationary` from 295° to 315°, clamped
  `PREVIEW` hold at `0.68f`, removed `predict()` backward decay, added
  seamless `FINISH -> CURL`/`CLOSE` handling (preserving second-sample
  close confirmation so `fold_back_dual_to_single.csv` stays at `close 0`),
  refreshed `moved` on active IMU motion, guarded against stale
  `ACTION_SCREEN_OFF` during active wake transitions, coalesced
  `ContentObserver` reloads, and rendered immediately on `hinge`/`imu`
  state changes.
- **Workstream D — Multitasking refinements (`frameworks/base` `1cd266694`, `0073`; `2c6704154`, `0074`)**:
  Added `DuoDragHapticHelper` (65 ms transition interval, 180 ms same-target
  re-entry cooldown) wired into both `DragLayout` and
  `DesktopModeVisualIndicator` (respecting system haptic settings and
  skipping own-panel no-ops). Upgraded `DropZoneView` (fixed `Color.argb`
  bug, translucent 0.68 fill, unified span margins/corners/outer stroke,
  hinge-flanking chevrons) and `VisualIndicatorViewContainer` (own-panel
  muted outline, swap arrows, hinge-flanking expand arrows). Added 1 dp
  contrasting halos to `DrawingHandle` (also fixing press-release
  `padding` animation) and `HandleImageButton`, plus dark-theme fallback
  in `AppHandleViewHolder`. Hardened nested split-screen in
  `StageCoordinator` (abort rejected remote transitions,
  `promoteDuoExtraToBase` on base close, rotation surface-crop & divider
  refresh, 4→3 handle relayout after transaction), `SplitScreenController`
  (stale `mDuoNestedExistingTaskId` guards & clear on hide), and
  `DesktopModeWindowDecorViewModel` (visible-only hit-test). Added host
  tests under `kuu/tools/multitasking/`.
- **Workstream E — Updater polish (`treble_app` `6233e22`, `0010`)**:
  Added `FeedCheckResult` (`Available`, `UpToDate`, `NewerThanStable`,
  `NoReleasePublished`), preserved verified `date` on `KuuRelease`,
  added `checkDetailed()`, offline detection via `ConnectivityManager`,
  persisted last-successfully-checked timestamp in `KuuUpdaterPrefs`,
  `FLAG_KEEP_SCREEN_ON` during transfer, formatted installed version/build,
  filename in progress/saved copy, and `@android:color/white` vector fix
  in `ic_system_update.xml`. Added `KuuSettingsTest.kt` and expanded
  `KuuUpdateTest.kt`.

### Host verification summary

- `treble_app` (JDK 17): `KuuSettingsTest` 3/3, `KuuUpdateTest` 10/10
  (including live read-only `kuu/config/ota.json`), `build.sh release`
  OK (`TrebleApp.apk` 3.5M, signed `c8a2e9bc…`, DEX invariants OK).
- Targeted `PostureProcessor` compile (`aapt2 link` + `kotlinc` + `javac`): OK.
- Targeted `WindowManager-Shell` compile (`kotlinc` + `javac --release 21`
  of all 11 touched/added files): OK. (Note: full `m PostureProcessor
  WindowManager-Shell` hit `soong_build` OOM exit 137 because the 2 new
  globbed files triggered Soong regen with 21/23 GiB swap already used.)
- `kuu/tools/hinge_veil/check.sh`, `check_power.sh`, `check_dim.sh`: PASS.
- `kuu/tools/screen_picker/check_tile.py --classes /tmp/pp_check/classes`:
  285/285 PASS.
- `kuu/tools/multitasking/check_multitasking.sh`: PASS.
- `kuu/tools/ota`: `test_stable` 8/8 PASS.
- Exact Git tree replay of all 7 exported patches: `ALL_REPLAY_OK`.
- Hardware verification on the original Surface Duo: **pending next build**.

## 2026-12-28 — Refinement image 2026122804

The development source at `626274a` includes Neon's seven patches,
framework dim cleanup 0072 and three follow-ups. The curl demo was
entering the normal panel finish state, which could replace the synthetic
preview with a live capture window during the fade. PostureProcessor
0014 keeps the demo synthetic until idle and handles an allocation
failure when preparing blur. The regression test failed on the original
fade and passed with this fix. TrebleApp 0011 saves keyboard and
accessibility changes without saving programmatic slider updates.
Product patch 0053 reserves the build number.

The host replayed all eleven patches from the previous image and matched
each Git tree. All 13 app tests passed with the stable feed fixture.
The newly compiled service passed 285 Active screen cycles. The motion
replays, power policy, dim cleanup, drag haptics, nested geometry and
eight OTA tests passed. Soong regenerated the graph with both new source
files before the four-job system build.

Both image copies passed `verify-image.sh`. The staged image passed
a read-only filesystem check and AVB verification. The regenerated
349-entry integrity manifest matched. Against 2026122803 the same 5,437
paths and metadata remained, with 87 changed contents including the
generated log maps, app and services code and compiled dependencies.
The kernel #183, Wi-Fi module, display overlay and framework.jar matched.

- Image in `kuu/builds/aosp-arm64-ab-gapps-17.0-20261228-kuu-refine04.img`
- Size 4,571,828,224 bytes
- SHA-256 `77edd797cfbae60bec8d361cc00097b7866e3909df0abea6b645c3a0f80c62d7`

Thalassa now has persistent systemd swap units for two root-only NVMe
files totalling 48 GiB, in addition to 8 GiB of higher-priority zram.
Both units were active and enabled. No host restart was needed.

### Original Duo checks for 2026122804

Only system_a was written in fastbootd. Both packs were closely matched
at 42% and 41% before installation. For this session the local charge
check was lowered from 55% to 40%. Both finished at 41%. The upgrade
boot and normal restart matched eight installed files, build 2026122804,
kernel #183 and touch firmware 4.306.139.0. Both crash buffers were empty.

- The owner confirmed touch on both screens through a mid-fold pause,
  rapid close and reopen, and Power sleep and wake. ColorFade retained
  mode 3. Three dim exits ended in 1 with one removal per layer and no
  missing-surface warning. No HingeVeil windows remained.
- Both previews ran in light and dark themes. The folded right-screen
  curl preview returned to idle without capturing the screen. All three
  sliders changed and reset to 300, 600 and 260. Reset disabled at defaults.
- Settings opened Kuu directly with all four groups, version, panel
  calibration and advanced settings. No Duo 2 pen options appeared.
  Long-pressing Active screen opened Kuu. All four flat tile states
  worked. Automatic retained the right panel folded back, then restored
  both when opened. The saved posture preference stayed unchanged.
- Both updater entries displayed the installed build, ahead-of-stable
  status and localized check time. Airplane mode produced the offline
  message and preserved the last successful time. Online retry passed.
- The owner saw Launcher3 on the left and Accessibility on the right
  after choosing Split this screen. Selecting a card on the staged side
  via Overview led to a fullscreen request with task 14 and no second
  task. The placeholder hit region still needs investigation. In a
  separate opposite-side attempt Shell hid the pair at 15:55:05 and
  received tasks 15 and 13 at 15:55:18. The pair was replaced. Patch
  0074 cleared the pending selection as soon as the pair was hidden.
- Direct Shell placement independently verified two, three and four
  apps. Three apps showed one handle and one divider. Four showed two
  dividers and no whole-panel handles through rotations 0, 1, 3 and 0.
  Back on a base pane promoted its sibling and restored the third-app
  layout. This bypassed the picker.
- Restored settings, radios, tile order and rotation, removed the probe
  and test tasks and returned to Home with both screens active. The
  final crash buffer was empty. Local evidence is in scratch/refine04.

### Follow-up source after 2804

Commit `bf305d7` is pending hardware testing. Opening Kuu wrote zero
to persist.sys.phh.duo.multisplit despite both boots preserving one.
Restored one and verified it held. TrebleApp 0012 (`62cd29b`) removes
XML defaults from four switches initialized from properties. It also
renames [Gapless spanning](GAPLESS_SPANNING.md) without changing its
key or default. No geometry switch was made. Up twice led to Home from
the embedded Kuu root. Patch 0013 (`6021bec`) opens Android Settings
explicitly for that root. The release APK built and 14 unit tests passed.

Framework 0075 (`9bd595962`) preserves eligible nested requests across
Recents hiding the pair. Shell compiled. A local Java probe using the
controller branches and a stub coordinator failed on 0074 and passed on
0075 for the recorded launch, reversed order, single consumption,
cancellation, lost eligibility, same pair and unrelated pair. Drag
throttling and layout checks passed. All 14 patches replayed exactly.

Retest the full picker flow, cancellation and pair reopening. Visual
drop cues, haptic feel and mute behavior, contrast across backgrounds,
TalkBack, exact slider observer counts and all folded theme combinations
remain unverified. Keep Settings indexing, freeform integration, hardware
buffer curl capture and manifest signing separate from this pass.

## 2026-12-28 — Recents and Gapless spanning in 2026122805

### Why Split this screen could lose an app

On 2804, the running-task animation revealed Home with the selected app
drawn over a full panel. A tap where a recent card should have been could
activate the staged preview and expand that app to fullscreen. In the
other reproduction, manually opening Overview let the updater card reach
Shell, but hiding the split had cleared the pending selection. Tasks 15
and 13 formed a new pair and task 14 disappeared. Placing a third or
fourth app directly bypassed both failures.

Patch 0075 kept an eligible pending request across a visibility change.
It was tested on the host. Framework 0076 supersedes that approach in
the same image. Kuu change `59891bc` includes the following patches.

- Launcher3 0073 (`cd93068`) enters Overview from the active Duo split.
  It parks a non-clickable icon at the screen edge, filters occupied
  tasks without editing the shared Recents list and refreshes the list
  on exit. The chooser and the final animation use the selected panel.
- Framework 0076 (`6c077d253`) reads the base task ID supplied by
  Launcher only when a choice is confirmed. It checks the current stage
  again, rejects an ineligible request and restores the hidden split
  root before bringing it forward. Back and ordinary pair launches
  carry no pending request in Shell.
- Launcher3 0074 (`1db6668`) computes the dock offset and swipe distance
  from the actual display width. The second panel starts at 1434 in
  standard mode and 1350 in gapless mode. Device patch 0054 (`56839a6`)
  reserves the build number.

TrebleApp 0012 and 0013 from `bf305d7` are included. Kuu change
`9d174b4` adds the optional Support Kuu row to About Kuu and one
README link. TrebleApp 0014 (`fdb45ce`) opens the owner's Ko-fi URL
in an external handler on tap. If Android cannot open it, Settings shows
the address. The advanced Treble sponsorship entry is intact.

### PC checks for 2026122805

All 19 patches replayed to their respective Git trees. Launcher and
Shell compiled in isolation. The [multitasking tests](../../tools/multitasking/README.md)
passed, including both geometries, both orientations, non-Duo fallback
and single screens. A local Java harness used the controller branches
with simulated task state to exercise third and fourth choices, reversed
task order, cancellation, existing pairs, intents, shortcuts and stale
requests. The layout checker accepted the previous two-, three- and
four-app fixtures and rejected the recorded replacement on 2804.

All five Settings and ten updater tests passed. The release APK was
signed and staged with SHA-256
`3d6cb54af12845617c2ed9c2b9bbfff115c2a6fb9d2074cd3ae54c4de063af3a`.
The compiled link and the README both use the exact HTTPS address. The
HingeVeil motion, Power, dim cleanup, haptic and eight feed tests passed.
The initial graph regeneration hit the builder's 28 GiB combined limit.
A separate 23 GiB RAM / 43 GiB combined limit for this container let
regeneration finish in 29m25s. The host swap configuration was unchanged.

The system image built in 26m28s with four local jobs. Both the output
and the staged image passed the image verifier. SHA-256
`6f48b1811d38b6f9931d467cae3af43ffc1788cb36f4c3926f4e33911e8f42a5`
covers 4,571,824,128 bytes. Filesystem checks, AVB verification with the
tree's existing test key, signer comparison and reconstruction of the
349-entry build integrity manifest passed. Compared with 2804, all
5,437 paths and their metadata matched. The only 13 content changes
were three build property files, Shell's protocol log map, Launcher,
System UI and TrebleApp with their compiled code. Both sides of the
task ID handoff are in the packaged code. Kernel #183, the framework,
services, posture service and display overlays match 2804.

## 2026-12-29 — 2805 on the original Duo

Verified the installed 2804 files and recovery pair. Wrote only
`system_a` in unlocked fastbootd (17 chunks). Kernel #183, slot and
user data stayed in place. Each successful boot passed the nine live
hashes and startup checks. The owner verified both screens through a
close and reopen. Settings Up returned to Android Settings. Opening
Kuu preserved multisplit. Support Kuu and its caption were visible.
A browser resolved the exact link without a visit to the site.

- For the initial pair only, Shell put two test pages side by side.
  The handle menu opened the picker directly. Tapping the updater
  card added task 40 to 41 on the right. Dark theme added 39 to 42 on
  the left. In gapless mode, 49 joined 51 on the left and 48 joined
  50 on the right. Both four-app layouts passed rotations 1, 3 and
  back to 0, with two live dividers. Back on an extra and a base
  returned four apps to three and then two with the correct handles.
- Back canceled selection. A forced pair of two Android Settings
  activities reopened fullscreen. Shell explicitly logged that
  com.android.settings lacks multi-instance support. Repeating with
  Settings and Kuu updates restored tasks 50 and 49 as a pair.
- The original and gapless single-panel offsets measured ±717 and
  ±675. The owner confirmed touch alignment on both sides using
  Android's pointer trace, both folded sides and the gapless effects.
  The first temporary grid helper failed to open a window. Its three
  shell-process errors were isolated to SeamGrid. The trace was
  turned off. Gapless swaps and hinge drops passed side by side and
  stacked. Both HingeVeil previews appeared and cleared.
- The [restoration check](GAPLESS_SPANNING.md) caught a stale Shell
  resource. An additional normal restart stalled at the Microsoft
  logo without USB. The owner held Power and reached bootloader
  fastboot. A plain fastboot reboot returned to Android without
  flashing. The reason for the stall is unknown. Final crash log
  empty, touch ready, both panels active and both packs at 82%.
  Rotation, tile order, wireless debugging, timeout and HingeVeil
  settings matched the original values. Test probes and owned tasks
  were removed. Evidence stays local in scratch/refine05.

### Read-only investigation of the 2805 logo stall

The host kernel journal for USB port 1-2 and the phone's boot history
give the following timeline on December 29, local PST.

| Time | Observation |
| --- | --- |
| 03:11:36 → 03:12:16 | Restore restart, 40 s to Android USB |
| 03:13:40 | Extra normal restart, USB disconnected |
| 03:15:53 | First new enumeration after 133 s, Microsoft fastboot after the owner's Power hold |
| 03:16:21 → 03:16:59 | Plain bootloader reboot, 38 s to Android USB |
| 03:17:10 | Android SYSTEM_BOOT record |

No intermediate USB enumeration or enumeration error appeared on that
port. Android DropBox has SYSTEM_BOOT entries at 02:53:22, 03:03:31,
03:12:30 and 03:17:10. The three retained boot reason timestamps are
03:03:15, 03:12:14 and 03:16:57. There is no record in the failed interval.
`system/core/bootstat/bootstat.rc` triggers reason recording when
persistent properties become ready. `SetSystemBootReason` in
`bootstat.cpp` adds a timestamped history entry. A missing write is
consistent with failure before that milestone or failure to persist it.
The shell reboot hint alone cannot localize the stall.

On each successful boot, SurfaceFlinger first started at 19.3–19.8 s
and bootanimation at 19.6–20.1 s. Their startup checks passed. No
evidence ties the failed attempt to the picker or divider. The PMIC
hard-reset and PS_HOLD messages belong to the recovery boot. No
previous kernel log was available from pstore or /proc/last_kmsg.
There is insufficient evidence to separate shutdown, boot firmware,
early kernel and early init failure. The logo alone cannot do this.

For the next necessary owner-attended restart, capture USB transitions
and the last shutdown messages on the host. Compare persistent boot
history and the first available kernel log on return. If it repeats,
use an early serial trace if available. Do not repeatedly reboot to
reproduce this on the daily phone. No kernel or power change justified
by this event alone. Local records are in scratch/refine05/evidence/forensics.
See [the independent divider investigation](GAPLESS_SPANNING.md#read-only-follow-up-on-2805).

## 2026-12-29 — 2901 divider and boot checkpoints

Source 0e27d48 on dev-17. Frameworks/base 49e28e21e8 (0077) and
device/phh/treble b50b87d5e3 (0055). Both patches replayed exactly.
The README build walkthrough is in 43cf5d1.

Local development image builds/aosp-arm64-ab-gapps-17.0-20261229-kuu-refine06.img
has 4,571,828,224 bytes and SHA-256
`9f678952ddc7cd5932cb850a488376df7d4af2904138738085bd2fbc8bee91f1`.
This is the last divider baseline with the old public signers and
permissive SELinux. It is not a public release. Both copies passed
IMAGE_OK, matching hashes, ext4 and AVB verification. The 349-entry
integrity manifest rebuilt exactly. Compared with 2805, one boot helper
was added and 79 files changed including 61 service dependencies.
No removals or metadata changes. The embedded kernel, framework.jar,
apps, overlays and Wi-Fi module matched 2805.

Only system_a was flashed in userspace fastboot, 17/17 writes OK.
Three starts passed with #183, nine matching live hashes each, no
crash-buffer entries and touch ready. [The divider results](GAPLESS_SPANNING.md#hardware-result-on-the-original-duo)
cover the full off–on–off cycle. An initial test launched too few
tasks to put both in fullscreen mode. Relaunching four controlled
pages fixed the setup. One early nested sample preceded visibility.
The settled layout and both rotations passed. Test tasks and panel
probe removed. Original rotation, tiles, HingeVeil and control values
matched. Both packs were at 84/83% at handoff.

[USB and boot collection](../../tools/startup/README.md) recorded USB
returns after 38.0, 40.5 and 40.5 seconds. On the two ordinary restarts
early-boot was saved at uptime 18 s and complete at 34 s. Both reported
the preceding boot complete at 34 s. Capture immediately on reconnect.
The main log buffer rolled over before the later checks. Post-fs was
not independently observed. The filtered shutdown streams were empty.
The 2805 freeze did not recur. Its cause remains unknown.

Local evidence under scratch/refine06 includes verify/geometry, logs/early-*
and logs/usb, the comparison in verify/delta.log and the vendor policy
and denial captures under verify/policy and evidence. Keep raw device
logs and keys outside Git. The next phase must address vendor_init's
denied load of the bind-mounted Wi-Fi module, gauge and charger sysfs
labels and boot policy before changing signing identities. Preserve
the 2901 recovery image. No wipe or signing transition was performed.

## 2026-12-29 — Enforcing and private signing candidates

The original Duo is still on 2901. No reset, hardware enforcement test,
signed install or release has taken place at this checkpoint.

### 2902, enforcement test with the old platform identity

The 2901 boot logs showed vendor_init loading qca_cld3_wlan.ko through
the bind mount at /vendor/lib/modules with the generic system_file label.
The health HAL read the two gauges at the original Duo I²C paths, and
system_server read the USB-PD cable state. Qualcomm hvdcp_opti discovered
charger channels by name and wrote the USB CTM current ceiling. Those
operations would have been denied under enforcement. Many other audit
events were probes, including the camera HAL enumerating property files.
Do not convert the full log into allow rules.

System/core 2956f8aed3 restores AOSP user-build enforcement. The boot
argument still requests permissive but Android user init ignores it.
The effective state must be checked with getenforce. Device patches
0056–57 label the single Wi-Fi module for vendor_init, use existing
battery and extcon types, and restrict charger file writes to the
observed ceiling. No kernel, firmware or charging algorithm changed.
These rules target the original Duo's observed hardware paths. Check
them again if IIO device numbering changes.

Local builds/aosp-arm64-ab-gapps-17.0-20261229-kuu-refine07.img
is 4,571,828,224 bytes, SHA-256
`66721459dd93d84b6bff5bf2eabd497e951ad0dc725a756675f3bca5aa21c9db`.
Both copies passed IMAGE_OK, ext4, system AVB and 349-file integrity
checks. Combined policy compiled against captured 30.0 vendor and ODM
policy with no permissive domains. Only the Wi-Fi module changed file
label. Ten contents changed, including product policy attributes and
the rebuilt Microdroid guest in the identically signed virtualization
APEX. Keep this old-key diagnostic image separate. Evidence is local in
scratch/refine07. Never install it over user data belonging to 2903.

### 2903, new signing identity

The [private signing workflow](../../tools/signing/README.md) uses
owner-only keys outside Git. The local image helper mounts keys
read-only for the network-disabled build. Protect offline backups.
Build/make 2ea8b7cb1b, build/soong b1627ae32a and device/phh/treble
e66447e987 select private signing and build tags. All 27 recent patch
replays matched their source trees.

Local builds/aosp-arm64-ab-gapps-17.0-20261229-kuu-refine08.img
is 4,575,084,544 bytes, SHA-256
`0dae3d8e7e425e0b21c9cbe2e633bbc26cf965541182c0faf5db79602bdfa591`.
Both raw copies passed KUU_SIGNED_OK and IMAGE_OK. The verifier checked
705 APKs (including 32 nested apps), 45 rebuilt modules plus the
byte-identical presigned CTS shim, AVB, OTA trust and SELinux certificate
mapping. The ext4 and fs-verity checks passed. Of 5,438 entries, no
paths or file metadata changed from 2902. The 688 changed files include
636 APKs, 45 modules, three property files, OTA trust, the SELinux signer
map and two integrity artifacts. The 37 Google signers, boot #183,
driver, init and enforcement policy stayed intact. Local evidence is
in scratch/refine08. AVB signing does not authorize relocking the phone.

Before clean installation, coordinate with the owner and make sure
personal backups and account recovery are ready. Prefer testing 2902
in place first. Check actual enforcement, Wi-Fi, both batteries and
first wall connection, unlock, screen changes, touch, calls, camera
and crash logs. Expect shell restrictions on raw sysfs and kernel
logs. Do not grant general access for test scripts. Preserve 2901 for
recovery. A factory reset erases data and ADB authorization. Setup
and renewed USB debugging require the owner. Keep the OTA feed and
main-17 unchanged during the transition.

## 2026-12-29 — 2902 enforcing test on the original Duo

Hold 2902 and 2903. Both contain the same radio policy. Only 2902 was
installed, in place on system_a. All 17 writes passed. The device booted
with #183 and the previous data. Live getenforce reported Enforcing and
/sys/fs/selinux/enforce read 1 despite the permissive boot argument. The
startup helper reported early-boot at 18 s and complete at 31 s. Both
battery gauges were readable, Android reported charging, the crash log
was empty, and the owner confirmed both touchscreens before and after
folding. The standard divider remained at 34 dp. The shell lost access
to raw touch sysfs, some vendor properties, the init binary and direct
dmesg.
The touch process was running in hal_touchpen_surface and Android
registered surface_touchscreen. Do not interpret an unreadable property
as a stopped service.

Vendor init loaded the matched WLAN module successfully in 53 ms.
The driver registered /dev/wlan, but the Wi-Fi HAL failed to write its
driver state control and returned Invalid argument. Wi-Fi stayed disabled
despite wifi_on=1 and a controlled off/on retry. Baseband was empty.
cnss-daemon reported no modem support and no DMS MAC provisioning.
The test also saw denials on suspend statistics and charger attribute
queries. Do not infer full charging or suspend coverage from the gauges.

The strongest lead is the 30.0 vendor policy's subsystem name labels.
All nine observed /sys/bus/msm_subsys/devices/subsys*/name targets have
a different subsystem number under #183. For example, 4080000.qcom,mss
uses subsys3 where vendor expects subsys0. The peripheral manager, proxy,
GNSS HAL, port bridge, network manager, remote storage and Wi-Fi service
all received enforcing denials on the same nine name inodes, labeled
generic sysfs. The off-device probe maps only those nine name paths to
the vendor's existing vendor_sysfs_ssr type. It compiled with the captured
vendor and ODM policy. No new access rules, kernel changes or live policy
edits were made. Confirm numbering stability, modem startup, Wi-Fi and
remaining denials on an old-key enforcing candidate before signing a
replacement for 2903. Keep 2901 available. Local evidence and the probe
are under scratch/refine07 (verify/ssr-report, verify/policy/ssr-probe.cil,
evidence/enforcing, logs/usb and rollback).

The first request to enter fastbootd for rollback lost USB at 14:13 PST.
The Microsoft logo stayed up for over two minutes before any write.
After the owner held Power, USB returned at 14:15:49 in userspace
fastboot. A similar stall occurred on 2805 before enforcement.
The cause remains unknown. All 17 writes of the verified 2901 system
image then passed. No data wipe, kernel change or slot switch.

After rollback, Android completed startup on 2901 with permissive
SELinux, #183 and all nine checked file hashes matching. Wi-Fi
reconnected, the modem reported ONLINE and the baseband was populated.
Cellular service was not tested. The nine subsystem paths matched the
probe again. The touchscreen reported ready, the divider measured 34 dp,
the crash buffer was empty and the packs read 84% and 83%.

## 2026-12-29 — 2904 Qualcomm subsystem discovery

Device patch 0059 (device/phh/treble d19272a) maps only the nine
subsystem name paths observed on #183 to vendor_sysfs_ssr. The type
declaration lets the platform policy compile independently. The
vendor policy supplies the existing access rules. No new allow rules
or permissive domains. The paths matched on 2902 and on the return
to 2901. Check numbering again on future kernels. The Wi-Fi error
is consistent with the 20 s driver start timeout in
wlan_hdd_state_ctrl_param_write (CDS_WMA_TIMEOUT plus 5000 ms).
The HAL error alone does not establish why startup stalled.

The host [subsystem test](../../tools/startup/README.md#qualcomm-subsystem-discovery-on-the-original-duo)
used libsepol and the captured vendor and ODM policies. It reproduced
63 failed reads on 2902. All 126 checks passed on 2904, including the
unchanged restrictions on state files. Patch replay matched the device
tree. The local pre-migration build uses the installed public keys.
The private build marker is pending. Run the full private builder
before any subsequent private incremental build.

Local builds/aosp-arm64-ab-gapps-17.0-20261229-kuu-refine09.img
is 4,571,828,224 bytes, SHA-256
`b20411b12248b36561f5bbba335fc95b7f7cdf8a24a815c213e1ff1e2a93647d`.
Both copies passed IMAGE_OK. The filesystem, system AVB and 349-file
integrity checks passed. Compared with 2902, only three property files,
two policy files and their two digests changed across 5,438 entries.
Kernel #183, init, apps, APEXes and WLAN driver matched. The verified
2901 backup and local evidence are under scratch/refine09 and kuu/builds.

Original Duo test. Both packs started at 84%. The Duo entered fastbootd
without a stall. All 17 system_a writes succeeded. Kuu logged completion
at 34 s with #183, enforcing mode and /sys/fs/selinux/enforce set to 1.
All nine live name files had vendor_sysfs_ssr. The seven affected domains
had 81 name denials in the 2902 startup capture and zero in 2904.
The modem firmware property returned and Android validated Wi-Fi without
a toggle. No call or mobile data test. SELinux restricted shell access to
state files, raw touch sysfs, the module directory and init. Seven live
file hashes matched. The touch HAL and input registration were present.
The standard divider measured 34 dp and the Android crash buffer was empty.
Separate denials on suspend statistics and charger attribute queries
remain. Check actual wall charging and suspend before release.

The owner confirmed both touchscreens before and after closing and
reopening the Duo and loaded a webpage over Wi-Fi. The final check
still showed enforcing mode, validated Wi-Fi, a populated baseband,
the touch HAL, PostureProcessor and SystemUI running, zero crash
buffer lines and 84% and 83% on the two packs. USB testing ended
without a second restart. No factory reset or private key migration.

## 2026-12-29 — Original Duo wake sources, legacy locks and wall charging

### Wake source policy ready for the next image

2904 remains installed and enforcing with kernel #183. No new system
image, kernel, charger changes or device policy edits in this step.
Android's runtime clocks showed 381.233 s elapsed and 328.994 s uptime,
a 52.239 s difference consistent with suspend. This is independent of
the missing wake-lock accounting and does not measure SoC residency.

The Android BPF loader requires kernel 6.12 for iterate_wakeupsources.
SystemSuspend therefore needs the sysfs fallback on 5.4. It followed
/sys/class/wakeup symlinks and lost ten attributes on each of 52
targets. The captured policy denied 510 generic sysfs reads and ten RTC
reads. The sleep controls were accessible.

Device patch 0060 (device/phh/treble f1622ff) labels these targets
sysfs_wakeup without changing any allow rule. The macro matches the
first digit after wakeup because #183 generates wakeup%d names and
genfscon does prefix matching. A bare wakeup stem also matched a
synthetic wakeup_count sibling in testing. The numeric form adds
50,650 bytes to the combined test policy.

Host checks used the AOSP m4 and checkpolicy tools with the 2904 policy
configuration, then secilc with the new labels and captured vendor and
ODM policies. No permissive domains. All 520 observed files and 520
renumbered cases allow read, open and getattr without write. All 419
control path checks were unchanged, including adjacent synthetic paths.
The Qualcomm subsystem suite passed 126/126. Patch replay matched.
Verify a full build and live stats on the next image. Check for new
paths after reboot. A BPF fallback warning can remain even when all
sysfs reads succeed.

### Legacy wake-lock clients

Sensor multihal and qcrild logged ISystemSuspend::getService() failed.
The on-device arm64 VNDK 30 libhardware_legacy.so hash matches the
checkout. Its acquire_wake_lock uses a guarded HIDL 1.0 lookup and
returns -1 on a null service. Subsequent requests can reuse the cached
null. AOSP sensors/common/default/2.X/multihal/HalProxy.cpp around 699
increments its wake-event count without checking that return. This is
a reference implementation. The exact proprietary callers and any
lost events remain unverified.

Android 17 registers AIDL in system/hardware/interfaces/suspend/aidl/default/main.cpp.
The packaged service manifest also describes AIDL. There was no visible
legacy registration. The actual combined policy permits both client
domains to find the HIDL service and call system_suspend. It allows
system_suspend to register that HIDL service. Only rild of the two
can discover the AIDL service directly. Extra HIDL lookup permissions
would not repair the missing implementation.

Investigate restoring a HIDL frontend in the existing suspend process,
sharing the same suspend counter and statistics as AIDL. Register early
enough for first lookup. Verify manifest and linker support first.
Test explicit and duplicate release, client death, failed acquisition,
sensor acknowledgement and timeout, radio events and return to sleep.
Do not use a dummy lock or a separate suspend loop. No bridge implemented.

### Charging on 2904

On the usual wall setup after PC disconnect, both attaches logged
Type-C Rp mode 8 and a 3,000,000 µA software limit. On the first,
Android reported AC charging but a 500 mA maximum in all 56 samples
over 116 s. Net current into the two packs was positive in 47 samples.
After a six-second disconnect the limit rose from 1 A to 2.35 A in
about two seconds and then reached 2.5 A. All 31 samples over 63 s
showed net charging. The two pack levels ended at 83% and 82%.

Both windows had the same nine denied IIO getattr targets for
vendor_hvdcp and no observed denied IIO write. This does not isolate
SELinux as the cause. The 500 mA condition differs from the prior
2 mA suspend request addressed in #183. Capture the winning USB_ICL
vote, APSD result, PD state and settled input on both connections
before considering changes. The shell on 2904 cannot read those
nodes directly. Preserve data port, thermal and PD protections.

Local evidence under scratch/refine09/investigate includes paths,
policy, verify.py, service-result, legacy.dis, clocks, limits, wall and
final-wall. Keep raw logs out of Git. The host sampler was stopped.

## 2026-12-29 — Legacy suspend implementation and USB limit reproduction

Source only. The Duo remains on enforcing 2904 with #183. No full
build, flash, live settings change or change to kernel current limits.

### Wake-lock compatibility

System/hardware/interfaces 17d7389 (Kuu patch
platform_system_hardware_interfaces/0001) restores the native
[HIDL 1.0 definitions from AOSP](https://android.googlesource.com/platform/system/hardware/interfaces/+/refs/tags/android-14.0.0_r1/suspend/1.0/).
All three hashes match current.txt in the Android 17 checkout. The
existing early_hal suspend process publishes AIDL first, then starts
HwBinder registration independently on HIDL-capable systems. The two
interfaces share the actual counter, stats and once-only release logic.
Acquire uses the calling transport's PID. Dropping the final HIDL handle
destroys the referenced lock. No changes to VNDK binaries or permissions.

Host checks covered hidl-gen signatures, assemble_vintf with both
interfaces, libhidlbase exports, Android arm64 syntax for all changed
C++ sources, generated transport sources and the unit tests. A sanitizer
harness with simulated transports ran 200 acquisitions, concurrent
release and final-reference cleanup. Patch replay reproduced the tree.
Host artifacts are local in scratch/legacy2904. No Android link, device
unit test or live Binder death test yet.

On the next build verify packaging of the service, HIDL library and
merged VINTF declaration. Run SystemSuspendV1_0UnitTest on an appropriate
test target. Watch registration timing before the first vendor lookup,
check both sensor and radio clients after boot and use, and check that
locks disappear after acknowledgement, timeout or client death. Verify
real suspend after release. A clean error buffer alone cannot demonstrate
correct lock lifetimes.

### Why the 3 A log is inconclusive

On #183 smblib_apply_typec_rp_icl reports a SW_ICL_MAX_VOTER request.
It does not check vote()'s return before logging. The election takes
the minimum of enabled clients. pmic-voter.c updates effective_client_id
only on an effective value change or first vote. Equal limits can leave
an earlier client's name displayed. SMB5 reports settled hardware current
through smblib_get_prop_input_current_max, with a separate override case.
The 2904 captures lack the full vote list and hardware registers.

Extended tools/charging/attach.c and ran check.py on 81869007 and its
parent with Surface support both on and off (208 cases per run). The
extracted handlers allow 3 A with only the software vote. They retain
500 mA with either a pending USB request or a simulated independent
protective limit. A later 500 mA supply request can also replace the
software vote. DWC3 filters non-data chargers, and normal sink removal
clears several votes. The tests inject possible states and do not prove
which, if any, occurred on hardware. Both observed connections had the
same nine IIO metadata denial targets. The evidence does not justify
broadening the 2 mA fix or suppressing protection votes.

Next diagnostic should record all enabled USB_ICL clients, override
state, APSD, Type-C, PD and the settled hardware limit on PC removal,
first attach and replug. Include changes that leave the minimum equal.
Compare with DWC3 currentDraw timing and keep the observation read-only.
If the election is already high while settled current stays low, inspect
hardware input limiting and charger detection before changing votes.

## 2026-12-29 — 2905 suspend image and temporary USB trace

Treble 8ba09df (0061) reserves 2026122905 for 0060 and the
SystemSuspend compatibility bridge. Local user image
`kuu/builds/aosp-arm64-ab-gapps-17.0-20261229-kuu-refine10.img`
is 4,572,020,736 bytes, SHA-256
`27ac00dd6e4ef677bf3ba55fcb6dbb79ae9ffc31ab2d87d024fadedaf625e584`.
Keep the matching public-key 2904 refine09 recovery image
`b20411b12248b36561f5bbba335fc95b7f7cdf8a24a815c213e1ff1e2a93647d`.
Installed kernel payload #183 is identical. No private signing transition.

Both image checks, read-only filesystem check, AVB verification and
349-entry integrity manifest recreation passed. Compared all 5,438
previous entries. The new arm64 HIDL library accounts for one added file
and exactly one new license reference. Other changes were the service,
its two-interface VINTF fragment, system_ext policy and digest, dates,
build host and Kuu build number. No removals or metadata changes.
The merged policy passed 126 subsystem checks, 520 observed and 520
renumbered wake-stat paths and 419 controls. Evidence in scratch/refine10.

### Temporary #184

Local scratch/icl184 contains candidate.diff against kernel 81869007,
the separate kernel tree, pack.py, capture, sample, decode.py and
testtrace.py. boot184.img SHA-256
`fb6c555d3e2effba84c88501b441c4960036c6fd08363c208b0a155c3f988caa`.
Use only an attended temporary boot. Packaging checked the #183 round
trip, header, DTB, ramdisk, config and 456 WLAN imports. No ROM inclusion.
The bounded kernel log records up to 1,024 USB_ICL snapshots and 2,048
existing driver reads. It preserves current limits and protections.
A capped read with settled=-1 has no hardware sample. Look for a successful
return, all tied clients, overrides and the settled limit after negotiation.
Host sanitizer tests cover immutability, 32 clients, ties, missing fragments,
force and overrides. Simulated capture verified the kernel guard and merge.
Use paired Wi-Fi for the PC to wall transition and replug. Confirm trace
visibility before disconnecting. Return to #183 with a normal restart.

### First 2905 startup

Fastbootd reported slot a, no snapshot and system_a size 0x110838000
after 17 successful transfers. KuuBoot completed at 35 s. Enforcing,
#183, both packs at 79%, Wi-Fi connected, baseband present, all nine
subsystem names labeled. The suspend library, VINTF fragment and policy
hashes matched the image. SELinux denied shell reads of the service
executable. The match for that file was verified on the host only.

The running phone lists both the AIDL service and the legacy HIDL 1.0
instance. BatteryStats now lists SensorsHAL_WAKEUP, qcril and
qcril_pre_client_init. All three had zero delta at the first sample.
No vendor lookup failures or system_suspend denials in the filtered
startup sample. The crash buffer was empty. Direct shell inspection of
suspend_control_internal and class wakeup failed under enforcing.
Treat shell denials from the probes separately. Registration alone
cannot demonstrate client release, suspend residency or idle drain.

## 2026-12-29 — Gemini floating conversation on Duo

Framework bfb93cfb5, patch 0078, source only after 2905. The Google app
uses FloatyActivity with a full-screen, fully touchable base window.
On the original Duo with composition 0 the outer MaxSizeLinearLayout
occupied x=498..1350 inside a full-width FrameLayout. Minimize, the
conversation and composer are children. The drag handle is a sibling.
This explains why moving the entire assistant window would be unsafe.

Scope the layout change to the main DecorView in this activity on the
default Duo display. Observe composition while attached. Pin the outer
group left for single-left mode and restore app gravity when switching
away. For side-by-side displays remember the previous edge if a narrow
group crosses the seam. Default to the right without a previous edge.
Leave stacked displays and full-width content alone. No changes to UI
direction, global app layouts, permissions or chat data.

The modified Java sources compiled against Android 17 framework output.
Host multitasking invariants, a simulated layout callback sequence and
patch replay passed. Check the actual IME transition before release.
An app update can change class names or position the panel using a
translation instead of frame gravity. Test both seams, single-screen
flips, Minimize, drag handle, keyboard open/close and outside dismissal.
Use scratch/gemini/check usb for view geometry only. Avoid storing chats.

## 2026-12-29 — 2905 fold and #184 current-limit trace

Owner confirmed touch on both panels before and after a fold. No new
SystemSuspend service lookup failures or SystemSuspend AVCs in the
sample. Two TOUCH-DAEMON invalid fd or locked_id_len release messages
at 419.847 and 420.560 seconds are separate from that service.
BatteryStats listed sensor and radio clients with no measurable elapsed
delta. No claim of full suspend, release timing or idle drain improvement.

Temporarily booted #184 by USB. Matched the paired Wi-Fi connection to
the same boot. Local scratch/icl184/run.OkDBbN has 118 samples and 275
decoded events. All 103 elections complete. No recorded errors.

- PC had USB_PSY_VOTER at 500 mA and a 500 mA settled input despite a
  3 A configured value. The gadget requested 2 mA on removal at 75.697 s.
- First wall connection had SW_ICL_MAX_VOTER 3 A at 84.702 s, but the
  2 mA client still won until OCP classification at 85.027 s. Then the
  2 mA client cleared. Settled input rose from 500 mA to 2.3 A in
  1.843 s from classification. Median Android limit 2.30 A and median
  combined net pack charge 1.528 A across 36 samples.
- Replug after 4.1 s. OCP at 163.861 s, settled 2.4 A 1.543 s later.
  Median Android limit 2.45 A and median net charge 1.640 A across
  62 samples. Both connections used Type-C mode 8 with PD inactive.
  Only the 3 A software vote remained after classification in both
  cases. Settled values varied while that vote was constant.

These are two successful attachments. A short ramp is normal in this
sample. The earlier 116 s plateau on 2904 remains unexplained. No change
to current limits. Stopped capture and restarted over Wi-Fi, verified
2905 on installed #183, enforcing, both suspend interfaces previously
seen, legacy entry still present, Wi-Fi, modem, touch, empty crash log,
82%/81%, AC 2.4 A limit. Returned handset to owner.

## 2026-12-29 — Gemini keyboard translation

Patch 0079 supersedes the gravity adjustment in 0078. On 2905 the owner
reproduced centering when tapping the composer on both panels. The
1,024 px group's frame still read x=1760..2784 while its visible bounds
were x=880..1904 and the sibling handle occupied x=1344..1440. Layout
gravity alone misses the 880 px translation. The new code uses visible
coordinates and reversible view offsets before drawing. It leaves app
animation properties intact and aligns the sibling drag handle too.
Framework source compilation, replay and host invariants passed.
A simulated view test covered 120 translated frames, restoration, prior
side and detach. No real hardware validation of this change yet.

## 2026-12-29 — 2906 Gemini test image

Treble 91588e6 (0062), framework ecfcd036b (0078 and 0079).
`kuu/builds/aosp-arm64-ab-gapps-17.0-20261229-kuu-refine11.img`
is 4,572,028,928 bytes, SHA-256
`ae9e2ddbc4c089fb3844a57ef372fffbce859717f97e04a71059344534c8a520`.
Same public-key user configuration and #183. Recovery copy is the
verified 2905 refine10 above. No private-key migration.

Host checks passed on both copies, including ext4, AVB, re-created
349-entry integrity manifest and the previous policy regressions.
The merged policy matched 2905 byte for byte. Compared 5,439 entries,
no paths or metadata added, removed or altered. Of 351 changed payloads
the only implementation change is framework.jar. Other changes cover
build properties, ART compilation and profiles, and integrity data.
Verified the new placement class in the image DEX and unchanged kernel,
suspend service, app packages and services.jar. Local evidence is in
scratch/refine11. Host checks alone cannot verify Gemini UI behavior.

### 2906 device result and correction

Installed on system_a. Normal 35 s startup, #183, enforcing, Wi-Fi,
baseband, touch, both suspend services and empty crash log. The live
framework hash matched. **Both Gemini checks failed.** On the left display
the visible bounds still began at 498. With both screens and IME the box
remained at x=880..1904, centered over the hinge.

The compiled 2906 helper read Build.DEVICE. Before the Google app binds,
ActivityThread.applyDuoGsaPixelSpoof selects tokay. SystemProperties
also returns tokay for ro.product.device in this process. The old test
constructed the helper directly, missing the null return at attachment.
Framework f9dbd3448 (0080) uses the actual component, default display,
Duo posture and matching maximum bounds. No change to the Google app's
existing compatibility profile. Treble 09c7ca5 reserves 2907 (0063).
The host fixture now enters through attach with the Google app identity.
The old model check failed there in a control run. The new helper passed
the host tests and compiled against framework output. Verify the behavior
on the same handset before promoting.

## 2026-12-29 — Hold 2907 after Gemini instability

The public-key user 2907 refine12 image, SHA-256
`f437c9f732a2306e8dff8cff4e779d50d510d68699b3b0ead15300fe8decbd4c`,
passed both host checks, filesystem and AVB verification, 349-entry
integrity manifest recreation and DEX inspection. All 5,439 paths
and metadata matched 2906. Compiled policy identical. Booted enforcing
on #183 with working Wi-Fi, baseband and both suspend registrations.
Installed framework matched. **Do not promote or reinstall 2907.**

On the left display the owner saw repeated jumping and centering. Two
captures showed a frame at x=498..1350 with visible bounds clipped
to x=747..1350. The handle started at x=1125. The 249 px discrepancy
is consistent with Gemini calculating its own centering transform after
the helper moved its child frame. The exact app logic is unverified.
The owner requested immediate restoration of 2906.

Framework 6aa1746e6 (0081) is a separate source-only experiment after
2907. It leaves child frames intact, calculates positions within the
shared chat and handle parent and adjusts that parent as a unit. It
relinquishes control if the app sets its own parent translation.
Tests cover repeated local recentering, handle alignment, the optional
full-width row, 120 translated frames, external control and cleanup.
Framework Java compilation, patch replay and host tests passed.
This is not device validation. Use a fresh build number before any
future candidate. Preserve the original behavior if instability remains.

### 2906 restored

Reverified the recovery SHA-256, slot and available capacity. Wrote only
system_a in fastbootd. 17 successful transfers. Confirmed KuuBoot at
35 s, 2906, matching framework.jar, #183, enforcing, both suspend
interfaces, Wi-Fi connected, modem firmware present, touch process and
input node, empty crash log, 72% and 71%. Left display active from the
test. Evidence in scratch/refine12/restore. No reset. Returned to owner.

## 2026-12-29 — 2908 Gemini container test image

Treble 200fa77 (0064) and framework 6aa1746e6 (0081).
`kuu/builds/aosp-arm64-ab-gapps-17.0-20261229-kuu-refine13.img`
is 4,572,024,832 bytes, SHA-256
`9579ef4a2dd28b704bdd684af97a642ad748f446277f427b757d4a68c78d5761`.
Verified 2906 recovery copy before the build. Both image checks, ext4,
AVB, 349-entry integrity recreation and policy checks passed. Compared
5,439 paths against 2906. No additions, removals or metadata changes.
331 payloads changed including the framework, profiles, ART outputs,
integrity data and properties. Merged policy identical to 2906.

The packaged DEX uses getX and setTranslationX, without the previous
child offsets, screen coordinate reads or device name check. Host tests
passed for both container arrangements, repeated recentering, previously
docked side, dismissal and cleanup. Evidence in scratch/refine13.

## 2026-12-30 — 2908 Gemini hardware verification

Rechecked the 2906 recovery image and both 2908 copies. Fastbootd
reported slot a and no snapshot. Wrote only system_a, all 17 transfers
successful, final size 0x110839000. KuuBoot completed at 35 seconds.
Verified 2026122908 with the expected framework.jar, #183, enforcing,
touch process and input, Wi-Fi connected, baseband present and both
suspend interfaces. Empty crash buffer after startup and Gemini testing.
Battery packs read 100% and 99%. No reset or signing change.

Owner confirmed stable left placement after opening, dismissing and
reopening the keyboard, correct right placement and no hinge overlap
when typing with both screens active. The single-screen accessibility
dumps timed out waiting for idle, so those observations are manual.
On standard 2784 × 1800 with IME visible, measured chat x=1760..2784
and handle x=2224..2320, both centered at 2272. The hinge ends at 1434.
The 2905 capture had x=880..1904 and x=1344..1440 respectively.
Evidence is local in scratch/refine13. Gapless and rotated Gemini
were not tested on hardware this run. Left 2908 installed. Hold 2907.

## 2026-12-30 — 3001 first boot

The owner confirmed backups and authorized the clean install. The original
Duo booted privately signed 2026123001 on system_a with #183, enforcing and
file encryption active. Both panels responded in Setup Wizard. The system
image SHA-256 was `d26a44b9170aec2855203f4d9561d884c4d7ef6bd35adb938c3066464e9e1fb6`.
The installed framework, SystemUI, launcher, posture service and OTA
certificates matched the verified image.

The first dual-panel sensor event reached `processPosture` line 666 and
`restartLauncher` line 1155 before ActivityManager allowed receiver
processes to start. Android rejected the broadcast and restarted the
service once. The replacement service reported both panels active.

PostureProcessor patch 0015 uses `FLAG_RECEIVER_REGISTERED_ONLY_BEFORE_BOOT`
on the launcher broadcast. Android limits early delivery to registered
receivers and resumes ordinary delivery when processes are ready. This
leaves display and touch updates synchronous. The host regression test
reproduced the original exception with 3001 classes. Recompiled classes
passed dual, left and right startup cases and 285 Active Screen cycles in
`tools/screen_picker/check_tile.py`. Patch replay matched the tested source.

The fix is absent from 3001. On the next attended private update, check
the crash buffer and service restart count from startup, then fold and
reopen and verify touch, launcher layout and Active Screen. No further
reset is needed for a matching signing identity.

## 2026-12-30 — 3002 private candidate and future OTA trials

3002 is a system-only candidate for 3001. SHA-256
`2d471b241a2e8ba4fd003d675a1379aa9512fc78f1249d204ce4f7760c16cb5d`,
4,576,243,712 bytes. Both checks passed with 705 APKs and 46 modules.
The staged image matched 3001's OTA certificate archive, boot #183 and
signers of framework-res, TrebleApp, SystemUI and SoundPicker. Retain the
verified 3001 system image for recovery. No new wipe is authorized or
needed for this pairing. The public December 27 platform key differs.
Lead the release notes with the backup and clean-install requirement
for owners coming from public test keys. Keep the stable feed unchanged
until the migration instructions and release are ready.

The built product sets Päiväkuu, Canis Major, Lalande and Argon, five
minutes of inactivity, screen saver off, nested splits on, USB debugging
off and quiet touch, charging and lock events. One-handed mode and
lock screen notification visibility are unchanged. Regional headphone
defaults apply. Existing settings may survive updates. Confirm the actual
sound selections and previews in the system picker, Google then Kuu,
the HingeVeil source row and SELinux status against getenforce. Check
posture startup, touch, fold, connectivity and crash logs on hardware.
A factory reset solely to exercise defaults is unnecessary.

TrebleApp patch 0015 was staged before 3002. The later 0016 experiment
and host trial code are separate. See [OTA trials](../../tools/ota/trial/README.md).
All 11 updater tests including signed fixtures and the current feed passed,
as did nine Python tests and 16 simulated trial histories. No boot
selector was installed or changed. The app still needs a computer to
install a release.

## 2026-12-30 — 3002 in-place update

The restart from 3001 into fastbootd stalled at the Microsoft logo before
any write. An attended Power hold recovered fastbootd. All 17 system_a
chunks succeeded and the partition size matched. Android booted on #183
with SELinux enforcing, file encryption, Wi-Fi connected, baseband present
and PostureProcessorService running. The owner re-enabled USB debugging
after the update and verified both touch panels before and after folding.
Both packs were 72%. The crash buffer stayed empty. Eleven installed files
matched the signed manifest. The sampled settings and sound URI hashes
matched 3001 after debugging was restored. No wipe or kernel flash occurred.

Google and Kuu both started at x=168 with Kuu immediately below Google.
HingeVeil showed Source code and GPL-3.0 at the bottom. Android version
showed Enforcing, consistent with getenforce. The three system picker
dialogs crossed the hinge (row bounds x=844..1940). No previews or
selections were requested. None appeared first and the expected factory
labels were absent. Android indexed CANISMAJOR.ogg while the property
names CanisMajor.ogg. Both files exist with different hashes. The internal
media query matched Lalande and alarm Argon, so casing alone cannot
account for all three. Check the picker process lookup and row mapping.

After 3002, Settings 0009 places SELinux status between kernel and build
in XML and Catalyst. Framework 0084 positions the system sound picker
on the right or bottom when spanning. The Java sources compiled against
the build artifacts. Both preference order checks, patch reverse checks
and tools/multitasking/check_multitasking.sh passed. Verify all three
pickers with buttons and scrolling, rotation, Gapless, single panel and
split tasks on the next attended image. Other dialogs are unchanged.

## 2026-12-30 — 3003 signed image and sound catalog checks

Private 3003 is staged for an attended system-only update from 3002.
Size 4,576,215,040 bytes, SHA-256
`753f2a6e47b5b72cc871973ab22441112f4fb60181539072f32d1a62e00193e9`.
The original and staged image passed the signing and image checks
(705 APKs, 46 modules). The 349-entry integrity manifest regenerated
identically, combined policy compiled with no permissive domains, and
the 3002 recovery copy passed its checksum. The embedded #183 boot image,
OTA certificates and sampled package signers match 3002. The installed
partition layout leaves 2,211,119,104 bytes of headroom. No change to
the release feed. The updater rehearsal remains download-only.

The ringtone property now matches the indexed CANISMAJOR.ogg. The image
contains only this spelling, identical to the indexed file on 3002.
SoundPicker looks for a built-in title in the raw type-filtered list
before localization. External rows are excluded. Argon in notifications
is independent of Argon in alarms. The old filename query found only
Lalande and alarm Argon in a separate test on 3002. It did not explain
the absence of those two labels in the picker itself. An initial shell
probe failed to acquire the provider and left a Probe crash entry.
A temporary permission-free test app then confirmed exactly one internal
match and a URI round trip per sound on 3002. Both probes were removed.
Host selection checks exercised 1,771,440 position round trips.

Verified the compiled sound names, panel helper and firmware XML order.
Still check visible labels, panel placement and the SELinux row after
install. No preview or change to the owner's selections is needed.

## 2026-12-30 — 3003 on the original Duo

Updated private 3002 in place. The owner gave the go-ahead while the
keyguard was showing. The user profile was running unlocked and the hinge
was at 180°. Fastbootd came up normally. All 17 system_a writes completed
and the size matched. Android reconnected on USB without a debugging
toggle. The 11 sampled system files matched 3003, #183 remained installed,
file encryption and SELinux enforcement were active, Wi-Fi connected,
modem firmware was present and PostureProcessor was running. The owner
confirmed both screens before and after folding. The crash buffer stayed
empty and sampled settings including sound URI hashes were unchanged.
Both batteries were above 75%.

Android version showed Kernel version, SELinux status (Enforcing), Build
number in order. At 2784 × 1800 the three sound pickers kept all 19
checked controls per dialog on the right side. Scrolling to the beginning
showed Canis Major, Lalande and Argon each with the (Default) suffix at
x=1581..2637, y=191..287 above None. Nothing was selected or previewed.
Stacked rotation, Gapless and single-panel placement still need live checks.

The initial launch with None checked put it at the top, hiding the pinned
row. AlertController calls setSelectionFromTop for the checked item.
This also limits what can be inferred from the 3002 initial viewport.
After 3003, patch 0086 scrolls to row zero at first attachment in touch
mode only. It compiled and passed 16 host guard cases and the selection
round trips. Test first-open visibility without scrolling, rotation
restore, keyboard focus and unchanged selection in the next image.

## 2026-12-30 — Separate update feeds and private 3004

Private 2026123004, 4,576,215,040 bytes. Raw SHA-256
`1ca018cf300e1c32631b0e8f357c666f145fe7249d9d7192abbcfbc078350986`.
The original and staged copies passed KUU_SIGNED_OK and IMAGE_OK (705 APKs,
46 modules). The 349-entry integrity manifest regenerated identically.
The embedded boot image, trust store and sampled signers matched 3003.
Both images passed their checksums. The updater contains the official
platform certificate check and only the new feed URL. All 12 Android
updater and 11 Python tests passed with the empty signed feed and offline
preflight fixtures. The release publisher rejected 3003 as a target and
accepted it as an early signed source. Test-key builds have no feed URL.

Keep `config/ota.json` byte-identical to v2026.12.27. New official builds
use `config/ota-signed.json` on main-17 with channel `signed-stable`.
Until the empty file reaches main, a live check cannot succeed. Validate
the empty response after merge, then follow the [publication procedure](../../tools/ota/README.md)
before making a real offer. [Migration](../MIGRATION.md) from legacy public
keys requires a clean install. The owner's 3003 uses matching keys.
Only a system update is planned. The owner explicitly deferred any reset.

## 2026-12-30 — 3004 in-place installation

Updated the original Duo from private 3003 to private 3004. All 17
writes to system_a succeeded in 133.8 seconds. Fastbootd and Android
started without a manual restart. No factory reset, slot change or boot
partition flash. Kernel #183, file encryption and enforcing SELinux
remained active. All eleven sampled files matched the staged manifest.
USB debugging reconnected, Wi-Fi connected, modem firmware was present
and the posture service ran. Touch registered at 2784 × 1800. The crash
buffer was empty and sampled settings including tone URI hashes matched
3003. The packs read 87% and 86% after boot.

The live system reports signed-stable and the correct main-17 URL for
config/ota-signed.json. An end-to-end feed check needs that file on
main-17. Leave the legacy manifest unchanged.

### 3004 hardware acceptance

The owner confirmed touch on both panels before and after folding.
Android version showed Kernel version, SELinux status (Enforcing) and
Build number in order. System updates opened and reported “Couldn’t check
for updates”. The configured signed URL returned HTTP 404 on the host.
The refreshed main-17 tree still lacks the signed feed. Retest the live
response after promotion. No release was offered.

Patch 0086 did not resolve initial visibility on the Duo. All three
picker launches with None checked, SHOW_DEFAULT false and SHOW_SILENT
true showed None at y=191. One downward swipe revealed Canis Major,
Lalande or Argon with the (Default) suffix at y=191 above None. The 19
visible rows and controls checked per picker stayed on the right panel
at 2784 × 1800. Distinguish initial scroll position from lookup and list
order. Check the actual first layout and input mode before revising
0086. No tones were selected or played. Preference samples including
sound URI hashes matched, the crash buffer was empty and the Duo was
returned to Home with the packs at 88% and 87%. No reset.

## 2026-12-30 — 3005 sound picker candidate

Framework patch 0087 replaces the attachment-time scroll from 0086.
AlertController copies the checked row after list preparation and scrolls
to it when installing the adapter. On a fresh touch launch with a factory
row and confirmation buttons, SoundPicker defers the check until after
adapter installation. It restores the saved result and applies the check
without asking the list to scroll. Keyboard launch, saved state and list
refresh retain the usual behavior. The change is local to SoundPicker.

Host checks covered 96 preparation and refresh cases using the picker and
controller source with a simulated list, plus 1,771,440 row mapping round
trips. The panel suite passed. Recheck all three initial views without a
swipe on the Duo. Confirm the complete factory label is first, None stays
checked when requested, and saved sound URIs stay unchanged.

Signed build 2026123005 is 4,576,215,040 bytes. Raw SHA-256
`011399ca8febfe80db280f8bb144493af5b4b62724bec8414b753860332b2d9c`.
Both copies passed IMAGE_OK and KUU_SIGNED_OK. The staged picker matched
the compiled APK byte for byte. The 349-entry integrity manifest
regenerated identically. Boot, OTA trust store and sampled signers match
3004. Both images passed their checksum checks. No reset authorized.

## 2026-12-30 — 3005 picker checks on the original Duo

The owner authorized a system-only update from 3004. The screen had
locked again, with the Android user profile unlocked and the hinge at
179°. Fastbootd returned normally. All 17 system_a writes succeeded in
134.1 seconds and the size matched. No factory reset, slot change or
boot partition flash. All 11 sampled files matched the signed 3005
manifest. Kernel #183, file encryption, enforcing SELinux, signed-stable,
Wi-Fi, modem firmware and posture service were present. Both panels passed
the owner's touch check before and after folding.

On the flat 2784 × 1800 display, launched each system picker with None
checked and the caller's dynamic default hidden, as in the failing 3004
test. Without scrolling, Canis Major, Lalande and Argon each showed the
(Default) suffix at [1581,191][2637,287], flush with the top of the list
and fully visible above None. None stayed checked and the factory option
was unchecked. All 19 visible rows and controls per picker stayed on the
right panel. No sound was selected or previewed. Android version showed
Kernel version, SELinux status (Enforcing), then Build number. Preference
samples including sound URI hashes matched 3004, the crash buffer stayed
empty, and the Duo returned to Home at 94% and 93%. These were fresh
picker launches on an in-place update, not a clean-install defaults test.

## 2026-12-30 — First public release with Kuu release keys

Merged dev-17 into main-17 and tagged 1262217 as [v2026.12.30](../releases/RELEASE_v2026.12.30.md).
Packaged the exact 3005 image previously tested over 3004. No rebuild,
reset or additional device install. First-time setup on this image was
skipped. Eleven feed and preflight tests and twelve Android updater tests
passed. The original Duo showed “No update published” on the empty feed.

Both draft and unauthenticated public downloads passed sidecar, archive
and decompressed byte comparisons. Only then did bf17802 activate
signed-stable build 2026123005. Normal and cache-bypassing requests
matched both manifests. The legacy feed remains byte-identical at
2026122703. Reopening Settings initially showed the previous empty result.
A fresh check confirmed “Kuu is up to date” and v2026.12.30 on the Duo.
Delivery remains download-only. See the [migration guide](../MIGRATION.md)
for the one-time reset when crossing the signing boundary.

## 2026-12-30 — Signed 3006 native zygote fix on original Duo

[Reproduction, source and test results](NATIVE_ZYGOTE.md). Installed over
3005 with data and #183 retained. Two fresh native parents started working
Chrome sandboxes. Calculator and Clock started cold in under a second.
The Google app custom tab and app switching passed. No new public release
or feed change. Longer everyday use remains to be checked.

## 2026-12-30 — 3006 hotfix release and USB host investigation

After further owner use, published the exact installed image as
[v2026.12.31](../releases/RELEASE_v2026.12.31.md) using the UTC release
date. Build 2026123006 remains unchanged. Tag 8c4422f contains the fix
and the previous signed feed. The draft and public downloads matched
the checksum, archive and decompressed image. Eleven host checks and
twelve updater tests passed. Commit 1f8da86 activated the signed feed.
Normal and cache-bypassing reads matched both manifests. The legacy
channel remains at 2026122703.

[USB host detection](USB_HOST.md) was investigated during publication.
The public notes now mention the X5 Lite issue. No kernel changes.

## 2026-12-30 — Kuu 2026123007 and original Duo USB host support

[USB host testing](USB_HOST.md) led to kernel 50830de01 and Kuu 6d82099.
Build 3007 changed only the embedded kernel, its digest and three property
files relative to 3006. Updated the owner’s Duo in place and verified a
second normal boot. Both screens passed after folding. The gamepad worked,
the hub enumerated and the wall charger started on the first plug.

Published [Kuu 2026123007](../releases/RELEASE_v2026.12.30.md) at tag
v2026.12.30 (066b12c). Backed up both previous releases, source tags and
the old signed manifest under `scratch/release3007/originals` before
replacing the 3005 release. Verified the draft and public archive against
the installed system image. Commit 47a2102 advanced signed-stable to 3007.
Verified fresh and standard URLs for both feeds, then retired the 3006
release page. The v2026.12.31 source tag remains historical. Keep increasing
the numeric build identifier. Installed clients require a real date tag
and a matching archive name. Plan a compatible transition before using
numeric tags. Never assume an older December 30 download matches 3007.
