# Surface Duo startup crashes, December 27, 2026

The December 27 handle build finished starting on #159
(`5ac314f4c`) despite four aborts. Two were children of init. PID 1
survived. The first three sections describe the original evidence.
[The controlled boots](#hardware-confirmation-on-december-27) identified
the callers and separated the kernel fix from the Android fixes.

## 1. deviceinit requires the Duo 1 touch version file

**Confirmed.** The vendor executable reads a file present in the original
4.14 driver and absent from the 5.4 port. The failure path closes a null
file handle. This happens while reporting a version. There is no firmware
write in this function.

- `/vendor/etc/init/hw/init.target.rc:91,273–281` starts the one-shot
  `device-init-svc` at late-init. The running binary's build ID is
  `04f766e20b5b0353e3d4917472360027`, matching the crash stack.
- In `/vendor/bin/deviceinit`, main calls the hardware revision helper
  first, then `getTouchFw` at 0x1444. The former published
  `vendor.device.hwrev=Invalid (17)`. Both SoC subtype files exist and
  return those values. That string is a separate issue.
- At 0x1098 the latter opens
  `/sys/devices/platform/soc/soc:surface_util/mcfg/version_status`
  for reading. At 0x109c a null result jumps to 0x1130, the call to
  `fclose` at `getTouchFw+232` in the crash report. Bionic aborts with
  `FORTIFY: fclose: null FILE*` before the fallback code can run.
  An empty read after a successful open would still have a valid handle.
- The directory exists on #159. It exposes `mcfg_status`, `act_status`
  and `rafla_status`. The version file returns ENOENT. Changing permissions
  or waiting longer cannot create the missing attribute.
- On success the helper reads at most 15 characters, strips CR/LF and
  sets `vendor.device.soc_touch`. The vendor rule copies that into
  `vendor.device.touchfw` on a hardware revision property event. Both
  properties were absent. Check both after a fix because the hardware
  revision is published first. Touch reported ready and the touch/pen
  service was running. No evidence links this abort to SPI resets,
  screen wake failures or idle drain.

### The missing interface

Compare `drivers/firmware/surface/mcfg_check.c` and `xbl_hlos_hob.c`
in `kernel_microsoft_surfaceduo` and `kernel_sm8150_54`. Both versions
of `include/linux/soc/surface/surface_utils.h` have the 16-byte
`TouchFWVersion` field at offset 6 in the bootloader handoff. The 4.14
driver reads it with `get_touch_fw_version` and publishes it as
`version_status`. The 5.4 driver retains the field and maps the handoff
with `of_iomap`, but omits that reader and attribute.

Kernel #182 reads the field once from the existing I/O mapping,
bounds the copy and validates the version. It caches the result before
publishing a mode 0444 attribute next to the three existing files.
The unknown value remains `0` if the handoff cannot supply a usable
version. The hardware test below distinguishes that fallback from a
real firmware version.

## 2. Two init children fail at the same SELinux call

**Both calls confirmed on the diagnostic boot.** Both
stacks point to `/system/bin/init` at 0xb33b8, build ID
`b6737d0834480aba828cc8aec729c56e`. The matching binary constructs
the fatal `cannot setexeccon` message immediately before that call.
See `system/core/init/service.cpp`, `SetProcessAttributesAndCaps`.
The two stacks enter through different launch paths.

| Launch | Evidence |
| --- | --- |
| Early `do_exec` | `init.qcom.rc:28` imports `init.qti.ufs.rc`. Its `on init` action at line 30 requests `u:r:vendor-qti-testscripts:s0` to run `/vendor/bin/init.qti.ufs.debug.sh` through the vendor shell. |
| Late `do_start` | `init.qcom.rc:718–723,737–739` starts `qti-testscripts` at boot completion with `u:r:qti-testscripts:s0` to run `/product/etc/init.qcom.testscripts.sh`. Service start at 32.803 s and abort at 32.807 s agree within 4 ms. |

Both scripts are absent. Both shells exist. Neither requested domain
is among the 481 domains enumerated from the live policy. These were
the unmatched labels among the explicit exec and service labels checked.
The fatal label check precedes execution of the shell. Permissive mode
does not make a nonexistent context valid. The first capture omitted the
fatal messages naming each service. Seventeen retained reports show the same
late `do_start` stack and offset.

The rules live on the vendor partition. System init checks these two
commands when it executes the corresponding actions. It requires the
Duo hardware and vendor identity, the source file, trigger, exact command
and, for the service, the declaration and security label. It opens the
containing directory first. Only a missing entry (`ENOENT`) qualifies.
An unavailable directory, a permission error, a symlink or a present
script follows the original path. The SELinux policy, generic failure
handling and adjacent `qcom-post-boot` action are unchanged.

## 3. Boot animation loses SurfaceFlinger

**The initial density sweep restarted SurfaceFlinger.** Fifteen
retained reports contain the same `DEAD_OBJECT` failure. The active
stack runs from `BootAnimation::playAnimation` into the failed
transaction in `frameworks/native/libs/gui/BLASTBufferQueue.cpp:938`.

| Seconds since boot | Event |
| ---: | --- |
| 19.549 | First SurfaceFlinger start from `ro.boottime.surfaceflinger` |
| 19.793 | Boot animation starts |
| 20.895 | Boot animation aborts during a graphics transaction |
| 24.550 | Current SurfaceFlinger process start from procfs at 100 ticks/s |

Init records first starts and normally retries five seconds after the
previous start (`system/core/init/service.cpp`, `service.h` and
`init.cpp`). The live compositor starts almost exactly on that boundary.
The graphics composer and allocator also have restart hooks but their
current start times still match their first starts to tick precision.

The original `/system/etc/init/vndk.rc` matched
`device/phh/treble/vndk.rc:70–71` byte for byte. It restarts SurfaceFlinger
on `ro.sf.lcd_density=*`. Init queues an initial property sweep, so a
matching property need not change at runtime. Qualcomm's early-boot
rule tries to set it from `vendor.display.lcd_density`. Observed values
were 400 physical, 480 vendor and 320 override. They do not establish
which writer supplied the first value. The later diagnostic boot
identified the caller directly.

The new `vndk.rc` records `ro.system.kuu.density_ready=1` at early-boot
only if the Duo already reports 400 and init has no first-start time
for SurfaceFlinger. In this case the compositor will read the correct
density on its first launch. Late density initialization and other
devices keep the existing restart rule. The graphics transaction
failure check is unchanged.

## Evidence

Filtered logs, the two locally inspected binaries, policy and comparisons
stay local in `scratch/startup` and `scratch/kuu182`. The clock changed during early
boot. Do not use pre-clock-sync wall times to calculate elapsed time.
The retained crash reports span multiple boots and do not establish an
incidence rate. No binaries or raw phone logs belong in this repository.

## Hardware confirmation on December 27

The installed handle build on #159 reproduced the four aborts. Test boots
kept that same Android image. The temporary #182 kernel is based directly
on #170, with no SPMI, power or touch injection experiments. The control
repacked byte for byte. The new image retained the same DTB, configuration,
ramdisk, page layout and command line. All 13,826 built-in exports and
456 WLAN imports matched. Eleven simulated handoff cases and 4,096
byte-position checks passed under address and undefined behavior sanitizers.

On #182 the read-only node and both vendor properties reported
`4.306.139.0`. Hardware revision remained `Invalid (17)`. The owner
confirmed both displays accepted swipes before and after folding. The two
init children and animation still failed.

Kernel logging normally limits writes from init. A second temporary boot
added only `printk.devkmsg=on log_buf_len=4M` to the command line. The
following times are elapsed seconds on that diagnostic boot. They
identify the commands directly.

| Time | Event |
| ---: | --- |
| 10.441 | The UFS debug exec fails to enter `u:r:vendor-qti-testscripts:s0` with `EINVAL`. |
| 10.521 | `device-init-svc` exits with status 0. |
| 19.310 | The density write fails because `ro.sf.lcd_density` is already read-only. The normal #182 trial also logged the attempted value of 480. |
| 19.985 | SurfaceFlinger starts with the physical density already set. |
| 20.324 | The first animation starts. |
| 21.318 | The initial `ro.sf.lcd_density=*` action at `vndk.rc:70` sends SIGKILL to that SurfaceFlinger. |
| 21.381 | Boot animation aborts with `DEAD_OBJECT`. |
| 21.505 | Init reports the restart at line 71 succeeded. |
| 24.98 | Replacement compositor starts. Composer HAL and allocator are still on their original processes. |
| 33.148 | Replacement animation exits normally. |
| 33.253 | `qti-testscripts` fails to enter `u:r:qti-testscripts:s0` with `EINVAL`. |
| 34.246 | Adjacent `qcom-post-boot` exits with status 0. |

The diagnostic command line is for temporary boots only. A normal restart
restored #159, rate limiting and working touch. `qcomsysd` and `traced`
also retried during startup on both kernels. These exits with status 255
and 1 are separate from the four SIGABRT reports. The #159 control logged
`Diag_LSM_Init` failure. The test phone has no SIM.


## Why the first Android candidate was withheld

Build `2026122701` installed #182 from the system image. All five
readable component hashes on the running phone matched the tested files.
The 0444 firmware node and both properties agreed. The first compositor
started at 19.396 s and the live process dated to 19.39 s. The animation
started at 19.665 s and finished. Init ran `qcom-post-boot` without
starting `qti-testscripts`. One abort remained in the early UFS exec.

The new stack identified `init` build ID
`0ff9d9719313da550199729127c37b5c`. The crash fingerprint contained
`tdgsi_arm64_ab` even though the settled phone reported `duo`.
Android imports the vendor properties in `PropertyLoadBootDefaults`.
For the unqualified product fields, `property_initialize_ro_product_props`
prefers the product partition to vendor. Here the product partition
identifies the generic system image. The UFS command runs during
`on init`. Only at `post-fs` does `vndk.rc` run `rw-system.sh`, which
copies `ro.product.vendor.device` to `ro.product.device`. That explains
why the same identity check passed at boot completion and missed the
earlier command.

The regression fixture reproduced the miss with the generic product
identity. System core patch 0003 now checks the original vendor device
alongside `ro.hardware`. All 59 simulated matches and near misses passed,
including the generic or absent product name, wrong or missing vendor
identity, wrong context, service or arguments and filesystem errors.
The density rule runs later and needs no change. The full set of 54
density trigger cases and the Android init file verifier passed.

Settings opened Kuu's updater on the handset. It reported an invalid
manifest for the then-current Android 16 document. A separate offline
fixture using the same transfer and storage code verified a sample XZ,
published it to Downloads, read it back and removed it. The test package
was removed. The previous handle image and kernel #159 were restored
through a system-only update before testing the corrected upgrade path.
Build `2026122701` was never offered to users.

## The corrected image on the Duo

Build `2026122702` has init build ID `91aaaa18d20086f3d7817c0dbaad00bb`.
The PC wrote only `system` in fastbootd. The phone came back on #182
from the previous #159 system, then started on #182 again after a normal
restart. The active slot stayed A. Both completed boots exposed the
read-only firmware value `4.306.139.0` and both matching vendor properties.
The following times are in seconds since each kernel started.

| Event | After the kernel upgrade | Normal restart |
| --- | ---: | ---: |
| Device initialization started | 10.152 | 10.019 |
| Composer HAL started | 19.247 | 19.431 |
| Display allocator started | 19.321 | 19.497 |
| SurfaceFlinger started | 19.490 | 19.676 |
| Boot animation started | 19.755 | 19.950 |
| WindowManager recorded animation completion | 34.232 | 34.340 |
| Adjacent Qualcomm post-boot service started | 34.305 | 34.428 |

Both current-boot crash buffers were empty. The compositor, composer
HAL and allocator process start times matched init's first start times
to within a clock tick. The original compositor signalled animation
completion. The density marker was 1, physical density 400 and the
display override 320.

The retail vendor actions and missing files were unchanged. Neither
boot recorded a start for `qti-testscripts`. The early init child
abort and both `setexeccon` failures were absent. Normal kernel log
rate limiting did not preserve the two informational skip messages.
The evidence for the decision is therefore indirect. The service
timestamps, empty crash buffers and host regression cases agree.
The boot hash marker was root-only. The running kernel, matching
embedded boot hash and second restart verified persistence without
reading or editing that marker.

## The final build on #183

The [PC-to-wall charging test](USB_CHARGING.md) held back the second
image. Build `2026122703` changed the embedded kernel, its checksum and
three property files. Init and the vendor compatibility rules matched
the second candidate byte for byte.

The phone had #182 installed and was running a temporary #183 when the
PC entered userspace fastboot. The host wrote only `system_a`. Both
subsequent boots had new boot IDs and ran #183. Neither required a
temporary boot command. The slot stayed A and the five checked files
matched the image. Times below are seconds since each kernel started.

| Event | After the kernel upgrade | Normal restart |
| --- | ---: | ---: |
| Device initialization started | 9.909 | 9.875 |
| Composer HAL started | 19.232 | 19.098 |
| Display allocator started | 19.303 | 19.162 |
| SurfaceFlinger started | 19.483 | 19.354 |
| Boot animation started | 19.748 | 19.662 |
| WindowManager recorded animation completion | 34.140 | 34.016 |
| Adjacent Qualcomm post-boot service started | 34.229 | 34.075 |

Both complete boots passed the same checks as the second candidate.
The crash buffers were empty at 89.80 and 89.52 seconds respectively.
The controller reported ready with firmware `4.306.139.0`. None of
the three graphics processes restarted. Neither missing factory command
produced a child abort. The separate retries below still occurred.

## Separate startup retries

The control and both corrected boots showed other services retrying.
The generic `phh-on-boot.sh` waits ten seconds, then thirty more,
and stops services still in the `restarting` state. Check their state
before and after this point. An empty crash buffer does not establish
that all vendor services are running.

- **Perfetto** · Both system images request `vsock://-1:2010` in
  `/product/etc/build.prop`. The source is
  `packages/modules/Virtualization/build/apex/product_packages.mk`.
  The Duo kernel has `CONFIG_VSOCKETS` unset. In
  `external/perfetto/src/traced/service/service.cc` the extra relay
  endpoint joins the local listeners. Socket creation failed with
  `EAFNOSUPPORT` (97) and the daemon returned 1. Local probes continued
  without a listener. Test omitting only the guest relay on this hardware
  and verify a local trace before changing the default.
- **Qualcomm diagnostics** · `qcomsysd` exited with status 255. On both
  corrected boots the library reported a failure opening the diagnostic
  driver and `Diag_LSM_Init` failed. The Duo had no `/dev/diag`.
  The original 4.14 tree has `drivers/char/diag/diagchar_core.c` and
  `CONFIG_DIAG_CHAR`. The current 5.4 tree lacks that driver. Its USB
  diagnostic function does not provide the character device. Check
  the vendor's supported interfaces before attempting a driver port.
- **AT forwarding** · Init also reported `vendor.atfwd` retrying on the
  corrected system. The daemon logged a minijail warning about a file
  descriptor. Its exit cause is unconfirmed. There was no SIM in the
  test phone. The radio service ran, but cellular registration, calls
  and mobile data remain untested.

## Repeating the startup checks

From the Kuu checkout, point the [Linux test runner](../../tools/startup/check.py)
at the patched Android tree and the kernel checkout used for the build.
The kernel argument is optional. The default Android tree is `../aosp`.

```bash
python3 tools/startup/check.py --aosp ../aosp --kernel /path/to/kernel --sanitize
```

This needs Python 3.9 or later, C11 and C++17 compilers, and the address
and undefined behavior sanitizer runtimes when using `--sanitize`.
The runner compiles excerpts from the checked-out code in a temporary
directory. It substitutes local property values, a service definition,
filesystem results and a simulated bootloader field. It reads both
density triggers from `vndk.rc` and evaluates them with Android's own
property matching functions. It never contacts a phone.

With system core patch 0002 alone, the UFS case fails under the generic
product name. Removing the density guard separately fails the initial
property sweep. Both controls reproduced the original behavior. Run the
Android init file verifier and repeat the [hardware checks](STARTUP_RELEASE_PLAN.md)
on any new image. These host tests cannot establish actual property
timing, SELinux access or service lifetimes.
