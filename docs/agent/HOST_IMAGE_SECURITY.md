# Host Image security review — original Surface Duo

The 2027010103 release candidate uses the same Host Image code and kernel #189 as the 0102 trial.
[Integration and test history](HOST_IMAGE.md) covers how to reproduce the
tests. The [pinned Host Image source](https://github.com/draumaz/kuu-hostimage/tree/3b76f9d8c738cd3918b6e8374898620a2aa63f87)
includes the scoped labels and split-screen picker. The
[component importer](../../components/README.md) applies Kuu’s Duo
adaptations. Device patch 0085 enables the production product. Other ports must
review their own USB implementation.

The table describes the 3104 baseline. Build 2027010101 moved consent for app-initiated shares to
the file selection itself. See [the updated workflow](HOST_IMAGE.md#client-contract).
[Hardware results](HOST_IMAGE_CONFIGFS.md#signed-candidate-2027010101)
cover both direct modes and external cancellation on #189.

In 0102, the service returns the selection callback in the ordered
broadcast result to the UID-checked app. The app launches its private
picker only for a matching mode in PICKING while resumed and focused.
A late or failed launch cancels that generation via its callback. Shell
requests still launch a separate picker without the immediate-share flag.
Screen timeout and picker cancellation passed on 0102. The 0102 shell request waited at confirmation. Cancel returned IDLE with zero bytes.

## Production candidate 2027010103

The 12 targeted policy checks passed. SELinux was enforcing and the policy
contained no permissive domains. The strict build report matched the 0101
baseline byte for byte, including the inherited failures described below.
Both read-only modes, eject, shell confirmation and cancellation passed on
the [installed candidate](HOST_IMAGE.md#production-candidate-2027010103).
The debugging-off results below apply to earlier builds.

## Trust boundaries

| Boundary | Decision |
| --- | --- |
| Start and stop | The owner can use the bundled app. The shell interface requires both UID 2000 and MANAGE_USB. Neither command surface accepts a filename, path, URI, USB composition or writable flag. A request can open a picker. It cannot approve a share. |
| User consent | A non-exported picker opens Kuu’s DocumentsUI explicitly. 3104 accepts local regular files from Android’s external storage and Downloads providers. The app opens the granted URI directly. It never interprets document IDs as paths. The confirmation shows the file name, byte count and mode. Control and formatting characters are rejected. Confirmation requires window focus and protected touch input. |
| Selection | The callback checks the app UID, transaction, session generation, length and remaining parcel contents. The controller rechecks the installed system app, owner, unlock state, policy and current USB configuration. The app sends bytes over a pipe. It never passes an arbitrary file descriptor for mounting. |
| Staging | Owner credential-encrypted storage, a private directory, exclusive creation without following links, a bounded copy with space reserve, exact EOF, sync and rename. Only a regular, single-link, system-owned 0400 file with the correct label can be mounted. |
| USB control | Only the original board in normal boot with enforcing SELinux can enable the legacy backend. The controller is read-only. Four LUN attributes accept only the fixed staging path, eject or binary values as appropriate. The file descriptor must refer to a root-owned ConfigFS file in the system group with the expected mode. |
| End of session | Screen off, loss of authorization, policy or USB changes, sustained disconnect, eject or expiry initiate cancellation or restoration. The controller unbinds before eject and refuses to eject foreign media. A recovery journal contains the prior composition and flags. It cannot authorize a share at startup. |

Treat the connected host as trusted. It can read and retain the entire
selected image. Read-only protects the image from host writes. It does
not validate the contents or establish boot safety. Screen off ends an
active session even if changing USB wakes the phone. Explicitly eject
before changing computers. A quick reconnect inside Android’s USB debounce
and the subsequent 2.5 second grace interval can look like a bus reset.

## Kernel and policy decision

See the [offline ConfigFS labeling investigation](HOST_IMAGE_CONFIGFS.md) for the per-node policy and hardware checks on #189. The current policy forbids generic ConfigFS file and link reads for system_server.

[Kernel #188](https://github.com/draumaz/kernel_microsoft_surfaceduo/commit/50830de01fd4ddf91fd24bfb48b105737df18c28)
uses the same ConfigFS type for the whole filesystem. The framework already
has ConfigFS file open and write permissions. The earlier 3104 trial added file and
symbolic link reads to system_server. These are type-wide permissions,
including nodes outside the gadget where Unix permissions allow access.
The fixed path checks in the USB service constrain this code. They cannot
confine other code running in the same process. The validated #189 change enables per-node SELinux labels.

A separate reader was rejected at policy review before installation.
Android 17's `system/sepolicy/private/coredomain.te` forbids generic
ConfigFS file access by core domains other than init and system_server.
The candidate keeps the existing USB owner. It adds no native daemon,
new ConfigFS write grant, shell access or policy exception. The system
group only needs traversal of g1 and b.1. Staging no longer uses generic
file and directory creation macros. The kernel may read through a passed
descriptor but cannot open or write the staged file.

## Validation

Run `bash tools/usb_image/test.sh` after patching the sibling Android
tree. Run `bash tools/usb_image/check-policy.sh PATH_TO_BINARY_POLICY`
on the combined platform, system extension, product and original vendor
policy. The latter checks positive grants, rejects permissive domains
and tests specific forbidden permissions. A policy with the old generic
staging permissions fails the final check.

An independent strict compilation of the expanded system extension policy
input reported 923 neverallow and 16 extended-permission failures with
the Host Image rules removed, with 3102 and with the revised rules.
The normalized rule lists matched. The inherited Treble build sets
`SELINUX_IGNORE_NEVERALLOWS` in device/phh/treble/base.mk. This is
separate from runtime enforcement. The targeted checks do not establish
platform-wide compliance. Audit the inherited policy separately, including
rules for phhsu_daemon. No such executable appeared in the 3102 image
manifest under that name.


## Original Duo tests

3103 booted encrypted with SELinux enforcing on #188. Both panels worked
before and after folding. With USB debugging enabled, the host read all
17,190,912 bytes of the test image from a read-only disk and the SHA-256
matched. A second request was refused. Screen off canceled picking and
ejected the active disk. A locked request failed.

With USB debugging off, Host Image reported a busy port before the CD-ROM
picker could open. The PC saw no USB device. The old error combined several
checks, so this alone does not identify the failed check. Switching USB off
also stopped the debugging service and its local recorder. Verify from
the host first and collect transition logs after reconnecting.

3104 separates USB mode, readiness and existing media errors. The service
allows an unbound MTP transport only when both USB properties agree,
Android has no transfer requested, USB debugging is off, the controller
is empty and there are no unexpected function links. The ordinary checks
for a free LUN, explicit consent, unbinding before attachment and actual
controller binding in both sharing modes still apply.

3104 passed on the same original Duo with USB debugging disabled.
Both panels worked after folding. The owner selected the test ISO directly
from the Downloads shortcut. The host saw a single mass-storage interface
(05c6:f000). No additional interface was needed.

| Mode | SCSI type | Sector bytes | Bytes read | Read-only | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| USB disk | 0 | 512 | 17,190,912 | Yes | Matched |
| CD-ROM | 5 | 2,048 | 17,190,912 | Yes | Matched |

Both reads matched `0d3a1e84742c19c17a63bb84ee1787ae4dd1ec5e9473762d465c5d153e32fac2`.
The second confirmation explicitly named CD-ROM. Eject returned the app
to Ready. The host saw the device disappear until the owner re-enabled
debugging. The final status was IDLE with zero bytes and no error.
The test ISO was removed after verifying its digest. No Android crashes
were recorded. The recorder had no access to the unbound controller while
debugging was off, so the exact prior failing branch remains unconfirmed.

The signed system image SHA-256 is
`228405c1ac4f8c455a7ca6cec4a7cafa527fafe8cd187ed9106872c0378743fb`.
The kernel, WLAN module and merged policy matched 3103. The six targeted
policy checks passed. This verifies file exposure and cleanup as reported
by the service. Independent inspection of private staging storage, a physical
UEFI boot and wider policy review remain separate checks. The stable
distribution gate remains closed.
