# Host Image on the original Surface Duo

Host Image was an opt-in trial through 2027010102. Starting with 2027010103, the original Duo GApps user product lets a computer read
an image selected on the phone as USB storage. [USB host](USB_HOST.md) covers
the reverse direction, including hubs, controllers and flash drives.

The [standalone Host Image project](https://github.com/draumaz/kuu-hostimage)
includes [ROM integration](https://github.com/draumaz/kuu-hostimage/blob/main/docs/ROM.md),
[kernel and board porting](https://github.com/draumaz/kuu-hostimage/blob/main/docs/KERNEL.md)
and [hardware tests](https://github.com/draumaz/kuu-hostimage/blob/main/docs/TESTING.md).
[Kuu’s patch preparation](../../components/README.md) now imports the pinned
app, framework and Duo files. Patch numbers in the test history refer to
[the original 3102 series](https://github.com/draumaz/kuu/tree/cdce72df8af658771d7710bf1cbf28c0ad0220f8/patches/duo). Do not apply the standalone
framework patch over this tree or install a second copy of the app.

## Scope

See the [Host Image security review](HOST_IMAGE_SECURITY.md) for the ConfigFS scope, caller checks and policy tests.

Kernel #189 includes USB ConfigFS, the mass-storage function and path-specific SELinux labels.
The archived configuration enables both `CONFIG_USB_F_MASS_STORAGE` and
`CONFIG_USB_CONFIGFS_MASS_STORAGE`. Keep the existing boot and WLAN pair.
There is no external module to load.

The product includes the app, init rules and scoped policy together.
The controller requires a normal enforcing boot with the original Duo
device, hardware and vendor identity. Keep `KUU_USB_IMAGE_TEST` unset
for production. Setting it to true marks the build experimental.
The stable preview requires the production channel marker from 2027010103
and continues to reject trial builds. Advance the number before rebuilding.
The 2027010101 candidate includes [kernel #189 and narrower labels](HOST_IMAGE_CONFIGFS.md). The signing identity and feeds are unchanged.

The launcher app **Host Image** (`dev.kuu.hostimage`) adapts the icon,
theme and controls from the supplied HostImage source. It has its own UID
and no privileged USB, network or general storage permission. It can coexist
with the separate Shizuku diagnostic client (`dev.hostimg.probe`). Its
ordered, package-targeted requests are checked against the preinstalled app
UID. On 0101 the service sends the one-use Binder token to the non-exported picker.
On 3104 the owner confirms each selection. Starting with 2027010101,
**Choose image** warns that selecting a file shares it read-only. A valid
selection from the app starts the copy when the picker regains focus.
Requests from a computer or Shizuku still need separate confirmation.
On 0102 the service returns the callback to the verified app. Its focused
activity sets the immediate-share flag on the private picker. The shell path
has no such flag and cannot supply one as a command argument.

## Client contract

Use the following exact argument vectors under shell UID 2000 with
`MANAGE_USB`. A client should call status first. Validate JSON and API
version even for exit code zero. Older ROMs can print plain text.

```text
cmd usb kuu-image status
cmd usb kuu-image request disk
cmd usb kuu-image request cdrom
cmd usb kuu-image stop
```

An example of the expected idle response follows. This is a schema example,
not a measurement.

```json
{"api":1,"available":true,"state":"IDLE","modes":["disk","cdrom"],"mode":null,"bytes":0,"readOnly":true,"enumerated":false,"error":null}
```

- Exit zero means the command was accepted. Status may report an unavailable
  device or an earlier error. A rejected command returns a nonzero exit code.
  Only request when idle and available, with the requested mode listed.
- Request returns in PICKING. The system file picker accepts a local regular
  document from internal storage or, starting with 3104,
  Android’s Downloads provider. Where required, confirmation shows
  its name, length, mode and exposure. No input path or URI goes over shell.
- STAGING reports copied bytes. The service takes a private, read-only copy
  in owner credential-encrypted storage, reserves 1 GiB and rejects a short
  stream, extra data or a pipe error. Disk images must be multiples of 512
  bytes from 512 bytes to 8 GiB. Optical images use 2048-byte sectors,
  minimum 300 sectors, maximum 2,359,293,952 bytes. Size and alignment do
  not establish bootability.
- SWITCHING can disconnect both wired and wireless debugging. The phone
  handles the transition without any further client interaction. ACTIVE
  means the gadget is armed. `enumerated` means Android observed a configured
  event for this binding. It does not establish data integrity or UEFI boot.
- Stop is idempotent. Use the ongoing notification to cancel or eject if
  ADB disappears. RESTORING unbinds before eject, restores the previous
  attributes and allowed functions, then removes the private copy. ERROR
  retains recovery state. Retry locally after releasing any host lock.
  A journal records the prior allowed USB composition and LUN flags only.
  Service restart never resumes sharing.
- The owner must stay unlocked. Lock, user or policy change, conflicting
  USB configuration and physical disconnect should trigger cancellation or restore.
  See the 3011 failures below before relying on these protections.
  A USB bus reset alone does not count as cable removal. The picker allows
  two minutes, staging ten minutes and each USB transition fifteen seconds.
  Allow five minutes to enumerate and at most an hour of sharing. Handler
  checks run when the device is awake.
- Errors include BAD_ARGUMENT, PERMISSION_DENIED, UNAVAILABLE, POLICY_BLOCKED,
  BUSY, CONTROLLER_ACCESS, LUN_ACCESS, NO_LUN, PICKER_FAILED, INVALID_IMAGE, NO_SPACE, STAGE_FAILED,
  COPY_TIMEOUT, CANCELLED, USB_CHANGED, USB_TIMEOUT, USB_ERROR, INTERRUPTED,
  NO_NOTIFICATION and RESTORE_FAILED. Responses contain no file location.

## Evidence and next checks

The changes replayed with `git am -3` from the existing Kuu patch tips.
The resulting trees matched the working projects. The initial eight patch numbers
are Launcher3 0075, Settings 0010, treble_app 0018, frameworks/base 0088–0090
and device/phh/treble 0074–0075. The USB implementation is in 0090 and 0074.

Build 2026123008 passed both signed image checks (705 APKs, 46 modules),
the offline filesystem check and 349-entry integrity manifest regeneration.
The combined policy compiled with the saved Duo vendor policy, with no
permissive domains reported. The image is 4,550,266,880 bytes, SHA-256
`5a041b67cec5a2dc21e6cb3e750c16cad996414a5566ef908bfd568f0b6dbb79`.
The [fake backend tests](../../tools/usb_image/KuuImageTest.java) passed
against the production switch and copy classes. The app and init file are
present and the build property is true.

### 3008 on the original Duo, December 31

The in-place update from 3007 wrote only system_a. Installed files matched,
both screens worked before and after folding, Wi-Fi connected, and the
crash log was empty. SELinux was enforcing on #188. USB stayed in adb.
The Host Image launcher displayed “USB image sharing unavailable” and
“NO LUN”. A disk request exited 1 without opening a picker or switching
USB. The following is the actual status response.

```json
{"api":1,"available":false,"state":"IDLE","modes":[],"mode":null,"bytes":0,"readOnly":true,"enumerated":false,"error":"NO_LUN"}
```

The first failed operation was reading g1/UDC. Repeated audit denials
showed system_server requesting read on a configfs file named UDC with
target context u:object_r:configfs:s0. The installed policy includes
kuu_image_udc, but [#188's filesystem label selection](https://github.com/draumaz/kernel_microsoft_surfaceduo/blob/50830de01fd4ddf91fd24bfb48b105737df18c28/security/selinux/hooks.c#L755-L768)
does not set SE_SBGENFS for configfs. The per-path lookup also skips
symlinks. The failed probe precedes reading the LUN. Its existence and
permissions remain unverified. Separately, idle stop incorrectly reports
available=true because execute skips the readiness probe for stop.

### 3009 changes

Framework patch 0091 and device patches 0076–0077 replayed cleanly over
3008 and produced identical source trees. The trial adds file and symbolic
link read access for system_server across the configfs type. With #188
SELinux cannot restrict those reads to the USB gadget alone. No additional
ConfigFS write access is granted. Neither the app nor shell gets direct
access. Keep the trial out of public builds pending security review.

The service checks the controller and four fixed LUN attributes. It opens
without following a final symlink and checks ownership, file type and
label on the open descriptor. The controller is read-only in this code.
An idle stop repeats the readiness probe. CONTROLLER_ACCESS points to the
UDC check, LUN_ACCESS to the disk slot, and NO_LUN to invalid flags.
A probe that fails leaves USB unchanged.

The launcher and confirmation page use Material 3 Expressive, dynamic
colors and the same Google Sans Flex font as Pacepip and Kestrel. The font
license is bundled in the app. Both pages use separate scrollable panes
on a fully spanned Duo, including Gapless and rotated layouts.

The signed 2026123009 image passed both verification runs (705 APKs,
46 modules), filesystem and 349-entry integrity checks. Its size is
4,556,419,072 bytes and SHA-256 is
`f9d556fbe630b01ddc910bc7802ef4178188b77005c8f8e15494eda48ee17a21`.
Boot and WLAN match #188. The combined policy compiled without permissive
domains. The packaged picker is private and the font and license are present.

### 3009 on the original Duo, December 31

Updated system_a from 3008 without a wipe. The installed APK, services,
init rules and system extension policy matched the verified image. After
an extended wait for USB, Android reported #188, SELinux enforcing, touch
ready and an empty crash log. Host Image opened successfully. Status, idle
stop and a second status all returned available=true, IDLE, both modes
and no error on the same adb connection. This resolves the 3008 probe failure.

Both screens worked through a fold and reopen. The picker cancelled from
the first selection route. Navigating through internal storage to Kuu-Test
worked. After owner confirmation the PC saw class 08, 05c6:9015, 512-byte
sectors and a read-only 17,190,912-byte disk. SHA-256 of the whole block
device matched the original Kuu-USB-Test.iso and its phone copy
(`0d3a1e84742c19c17a63bb84ee1787ae4dd1ec5e9473762d465c5d153e32fac2`).

**Do not rely on 3009 for sharing.** The service stayed in SWITCHING past
the timeout even while the PC could read the disk. After stop the disk
disappeared and adb returned, but the service stayed in RESTORING.
Removed the matching test file and empty test folder. An attended restart
recovered IDLE with zero bytes, INTERRUPTED and normal adb after unlock.
No crash logs. CD-ROM testing was deferred.

### 3010 callback isolation

Framework patch 0092 ships in 3010 (device patch 0078). UsbHandler removes MSG_UPDATE_STATE
(number zero) when debouncing USB changes. Posted callbacks use the same
number. A separate Handler on the same Looper keeps serial access while
isolating polls, copy completion and Binder jobs from message removal.
Patch replay, source checks and the switch and copy tests passed. These
tests do not simulate Android message cancellation.

The 3010 simulation ejects disk and optical media in consecutive sessions
without recreating the service. Both image checks passed, including 705
APKs and 46 modules. The packaged services.jar constructs a separate Handler
on the USB looper. The Host Image APK, USB init file, system extension
policy, kernel and WLAN driver match 3009. The signed system image is
4,556,419,072 bytes with SHA-256
`6d72eaa5bf133161ad25a66cb74cfd6ee31528feb15d904fc7a22a7103aeafc1`.

The original Duo took the system-only 3009 → 3010 update. Enforcing,
#188, both panels through a fold, touch, installed hashes and crash log
checks passed. Sharing the test ISO as a disk returned USB_ERROR. The
controller returned to adb and IDLE with zero shared bytes without a
restart. No successful PC read or optical session was recorded on 3010.

### 3011 function verification

The Duo's /vendor/etc/init/hw/init.qcom.usb.rc creates configs/b.1 with
mode 0770 and defines f1 = ffs.adb, f2 = mass_storage.0 when debugging.
The standalone storage composition uses only f1 = mass_storage.0.
3010 checked the composite order backwards. A link read failure is
also possible given directory permissions. There was no captured errno
for that attempt. Device patch 0079 assigns root:system 0710 to b.1 in
the trial only. Framework patch 0093 checks normalized link targets,
logs link read errors without image paths and retains controller, state
and FunctionFS readiness checks. No new SELinux allow rules.

The signed 3011 system image passed both PC checks, filesystem and
349-entry integrity verification. SHA-256 is
`d854a5f8fd02dbc900278e9a229521cef208b7210695e39a19ff1cf107bd761a`
for 4,556,419,072 bytes. The inspected services.jar calls KuuImageLinks
and retains the isolated Handler. The init file matches source. The merged
policy, boot image, WLAN module and app match 3010. Link tests cover
both configurations, reversed and missing links, a wrong gadget and a
wrong storage function.

### 3011 on the original Duo, December 31

Installed over 3010 on system_a with #188, SELinux enforcing and wired
debugging enabled. Verified the installed services, app, init file and
policy against the image. Touch worked before and after folding. Used the
same Kuu-USB-Test.iso via internal storage → Kuu-Test in both modes.
The phone reported ACTIVE with enumerated=true for each. The PC saw
05c6:9015, USB class 08. Each read matched the whole 17,190,912-byte
test image (SHA-256 recorded under 3009).

| Mode | SCSI type | Sector bytes | PC read-only | Full hash |
| --- | ---: | ---: | --- | --- |
| USB disk | 0 | 512 | yes | matched |
| CD-ROM | 5 | 2048 | yes | matched |

Both in-app ejects returned IDLE with zero shared bytes, no error and
normal wired adb, without a restart. The crash buffer was empty. Removed
the test ISO after verifying its hash. The owner saw a brief disconnected
indication inside Host Image while optical mode started.
Kernel events went DISCONNECTED → CONNECTED → DISCONNECTED → CONNECTED
→ CONFIGURED within 454 ms. MainActivity currently renders “Ready to
connect” for ACTIVE before enumeration. The exact frame was not captured.
No boot from the image was attempted.

### After 3011

Device patch 0080 keeps “Connecting” during the first two seconds of
ACTIVE while waiting for the PC, checked on the existing 700 ms poll.
A configured host shows “Connected” on the first positive sample. After
that a negative sample immediately restores the cable prompt. Eject and
service timeouts are unchanged. The Compose sources compiled against
the 3011 classpath. InitialHandshakeTest covers the measured 454 ms
transition, missing cable, disconnect, reconnect and session reset.
The owner confirmed the initial flash was gone in CD-ROM mode on 3102.

### Reliability checks on 3011 and changes for 3101

On the original Duo, a second picker request returned BUSY. Explicit stop
returned the picker to IDLE. A shell stop during a 1 GiB synthetic copy
sampled at 46,923,776 bytes reached RESTORING at 51,642,368 bytes and
IDLE with zero bytes. A separate picker session could then share the
whole disk. Explicit stop restored adb and the crash buffer was empty.

With the swipe keyguard showing, the USB service still reported the screen
unlocked. A picker survived screen off for more than 20 seconds and another
request was accepted while locked. Neither request exported an image.
Framework patch 0094 in 3101 checks interactivity, keyguard and credential
lock and listens for screen off. Test both picker and live share revocation.

The PC rediscovered the read-only 1 GiB disk after an 8.3 second unplug,
despite the app appearing ready. The service was ACTIVE and enumerated.
Explicit stop removed the disk. On PC USB the Duo reported connected and
configured with both sink_power and usb_charging false. The old power-only
check can therefore miss the entire cable session. Patch 0095 in 3102
uses UsbDeviceManager’s debounced data connection. It keeps a connected,
unconfigured bus reset distinct from a sustained disconnect. Repeat with
disposable media on the Duo before trusting automatic eject. On 3011 and
3101 always explicitly eject and verify IDLE before changing hosts.

3101 passed both PC verification runs with Host Image enabled and an
unchanged boot image, WLAN module and merged SELinux policy. It was
skipped on hardware to combine both fixes in a single install from 3011.

### 3102 preflight

The signed image passed both PC checks, filesystem verification and
regeneration of the 349-entry integrity manifest. The staged services.jar
matches the inspected bytecode for screen off, both lock checks and
UsbHandler.imageCable reading mConnected. The boot image, WLAN module
and merged enforcing policy match 3011. Both state-machine suites cover
a brief reconnect and the 2.5 second grace period after Android reports
a data disconnect. System image SHA-256 is
`e8827efb80c242de7efb9b71f6558edfa58e2e79b2590826910813a8b076dca2`.

### 3102 on the original Duo

The system-only update from 3011 preserved user data and kernel #188.
The installed framework, app, USB rules and policy matched the image.
SELinux stayed enforcing. Both panels passed touch before and after
folding. A screen-off event canceled PICKING and a second request was
denied with POLICY_BLOCKED while the keyguard was visible.

The PC read all 17,190,912 bytes of the test ISO in both modes. Each
read returned SHA-256
`0d3a1e84742c19c17a63bb84ee1787ae4dd1ec5e9473762d465c5d153e32fac2`.
Both devices were read-only USB class 08. Disk used type 0 with 512-byte
sectors. Android cleared the notification seven seconds after unplug.
The service was IDLE before reconnection at 15 seconds and stayed idle
afterward. Optical used type 5 with 2048-byte sectors. Screen off caused
USB disconnect in 616 ms. Android woke again for the plug event during
restoration, but the optical share was gone and stayed off. An awake,
unlocked owner could open a new picker, which was explicitly canceled.

Both test files were hash checked and removed. The final state was IDLE
with zero bytes, normal adb and an empty crash log. All 18 matching
ConfigFS denials were from vendor_qti_init_shell at startup, before the
tests. No additional policy was granted. The ISO reached the boot menu
in isolated PC firmware testing from a local file. A physical computer
booting from the Duo remains untested.

### 3103 and 3104

The [security review and device results](HOST_IMAGE_SECURITY.md) cover
the new consent and USB checks. On 3104 the user can open Host Image,
choose USB disk or CD-ROM, tap Choose image, open Downloads and approve
one file. Keep the phone unlocked. Eject after the computer finishes
reading. Both modes passed with USB debugging off.

### Remaining checks and regression matrix

Verify private copy cleanup independently and check single-panel layout.
Repeat the following checks where relevant to the final product.

1. Verify that experimental images cannot enter the stable feed. Exercise
   Android Binder identity checks, session cancellation and picker lifecycle.
2. On an authorized Duo verify #189, enforcing mode,
   USB HAL and controller, configfs labels and readbacks. Capture sanitized
   status and any targeted denials. Verify refusal on locked or restricted
   devices, a second request, unavailable media and a foreign LUN.
3. Start with a small verified UEFI hybrid Linux ISO as a disk. With a
   separate PC and a data cable check USB class 08, read-only state, exact
   length and sector size. Compare the entire device hash to the original.
   Boot only to the UEFI menu. Do not install or write to PC disks.
4. Verify notification eject, cable removal, firmware resets, ADB loss,
   screen lock, suspend, process restart, reboot and restoration with wired
   ADB both on and off. Confirm the copy disappears after safe restoration.
   Check MTP, charging, the X5 Lite and a USB hub. Repeat with a BSD disk
   image and a small El Torito ISO in optical mode. Keep separate evidence
   for enumeration, matching bytes and a successful boot.

## Panel retention

On 2027010101 the owner saw Host Image expand across both panels after
selection. The activity trace shows DocumentsUI in a separate picker task.
Returning from it brought the original task forward, destroyed MainActivity
with clear-task-top and created it again before removing the picker task.

Signed build 2027010102 uses the picker flow now in the pinned component.
The staged image passed both verification runs and all 12 policy checks.
Its SHA-256 is `55c6f079d365bde4567594c3a0717efbac2458d0ddac99778d8693ab578ec061`.
The kernel and system extension policy match 0101.
The app starts the picker in the requesting activity’s task and finishes
only the picker. The existing main screen resumes. External requests keep
their separate task and confirmation.

On the original Duo running 0102, USB disk selection from Downloads
kept MainActivity, PickActivity and DocumentsUI in task 16. The same
MainActivity instance resumed in split screen. The owner confirmed a smooth
return with the other panel intact. The PC read all 17,190,912 bytes
read-only and matched the [test ISO hash](HOST_IMAGE_CONFIGFS.md#signed-candidate-2027010101). The five-minute screen timeout
ended sharing, restored adb and left the service idle with zero bytes.
CD-ROM also stayed in task 16. The PC saw a read-only optical drive
with 2048-byte sectors and verified the same full checksum. Eject restored
normal USB. Back from the picker preserved the split and returned IDLE
with CANCELLED, zero bytes and no enumeration. The crash buffer was empty.
The test ISO was removed after the hash check.

For broader coverage, try Host Image on each side, then rotate and repeat. Select from Downloads
in both modes, eject, cancel the picker and lock during selection. Check
the companion stays visible with its content intact and the main activity
retains its task ID and bounds. Check a PC request still asks before sharing.

## Production candidate 2027010103

The product now includes the app, USB init rules and scoped policy in
the Duo GApps user image. Build 0102 was rejected by the stable preview.
0103 passed the production check. Both independent signed image checks
covered AVB, the OTA identity, 705 APKs and 46 modules. The 349-entry
integrity manifest regenerated exactly. The #189 payload, services.jar,
Host Image APK and system extension policy are byte-identical to 0102.
The signed system SHA-256 is
`6bd597fdfc6c26ab221fcdd7ee2b8a2c6dd1968ef8c3ab3faac4a61b58c0b407`.

The original Duo took the system-only upgrade from 0102 with data intact.
Touch registered, Wi-Fi connected, modem firmware was present and the
crash buffer was empty. Two, three and four tasks passed layout checks.
The third task initially reported focused but invisible, then visible
after settling. Four tasks passed rotations 1, 3 and 0. HingeVeil logged
a ready screen-off shader on Power and the Duo woke normally. Motion
fixtures passed. No new physical fold cycle was performed on 0103.
A temporary offline WebView test loaded a local HTML page and reported
the expected title and Google provider. The test app was removed.

Host Image selected the Downloads fixture in each mode. The PC read
17,190,912 bytes at 512 and 2048 bytes per sector respectively, both
read-only with the [expected checksum](HOST_IMAGE_CONFIGFS.md#signed-candidate-2027010101).
Both ejects returned IDLE, zero bytes and normal USB. The second share
also exercises cleanup because staging refuses a pre-existing image or
partial file. The private directory was not inspected directly. The shell
disk request stayed in PICKING with zero bytes until Cancel. Screen off
blocked availability. The test ISO was removed. USB and wireless debugging
were restored. No matching USB denials appeared in the filtered check.

On 0102 the picker stayed in the same task after changing side and
rotating. The shell optical request required confirmation. Turning off
USB debugging disconnected both ADB transports and ended UiAutomation
before file selection. A temporary test timer restored the prior USB
debugging setting. The test permission was revoked and both test packages
were removed. Count this as incomplete. The prior debugging-off results
are 0101 CD-ROM and 3104 disk and CD-ROM.
