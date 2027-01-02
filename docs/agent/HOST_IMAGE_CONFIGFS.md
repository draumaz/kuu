# Narrowing Host Image access on the original Surface Duo

Offline investigation against [kernel #188](https://github.com/draumaz/kernel_microsoft_surfaceduo/tree/50830de01fd4ddf91fd24bfb48b105737df18c28)
and the privately signed 2026123104 system and original vendor policy.
[The current security review](HOST_IMAGE_SECURITY.md) describes the installed
version. The initial investigation ran offline. Temporary boot results follow below.

## Recommendation

Use the paired #189 kernel and 0102 system. Retain the verified 0101
system with #189 for rollback. Older build 3104 pairs with #188.
The current profile rejects the generic labels on #188. Leave Host
Image disabled on boards without the required label support.

## Where the labels come from

- [SELinux mount setup](https://github.com/draumaz/kernel_microsoft_surfaceduo/blob/50830de01fd4ddf91fd24bfb48b105737df18c28/security/selinux/hooks.c#L755-L768)
  omits configfs from SE_SBGENFS. On #188 its nodes inherit the superblock
  label. Policy-only path rules failed on the Duo in 3008.
- [Inode initialization](https://github.com/draumaz/kernel_microsoft_surfaceduo/blob/50830de01fd4ddf91fd24bfb48b105737df18c28/security/selinux/hooks.c#L1548-L1584)
  also skips symbolic links. ConfigFS creates function links with
  d_instantiate and attributes with d_add in fs/configfs/dir.c. Both pass
  the dentry to SELinux. The lookup uses a filesystem-relative path.
- The scratch patch adds configfs to the plain SE_SBGENFS list and admits
  symlinks only for configfs inside that lookup. It leaves xattr handling,
  other filesystems, drivers and the global symlink policy capability alone.
  Both baseline and modified hooks.c compiled to ARM64 objects using the
  archived #188 command, generated headers and configuration.

## Proposed policy

Keep the generic root rule. Add class-qualified genfs contexts under
`/usb_gadget/g1/` without the Android mount point `/config`. Declare three
fs_type labels. Remove both generic read grants added by Host Image.

| Relative path | Class | Type | system_server access |
| --- | --- | --- | --- |
| UDC | file | kuu_image_udc | getattr, open, read |
| functions/mass_storage.0/lun.0/{file,ro,cdrom,removable} | file | kuu_image_lun | getattr, open, read, write |
| configs/b.1/{f1,f2} | lnk_file | kuu_image_link | read |

Expand the braces into individual rules. Keep existing Unix ownership
and permissions. The prototype permits init and vendor_init to configure
the attributes and remove links. Check actual writers during cold boot
and rebind. Vendor USB HALs and vendor_qti_init_shell have permissions on
generic configfs that do not automatically transfer to the new types.
Investigate denials by caller and operation before granting anything.

[The kernel compares prefixes](https://github.com/draumaz/kernel_microsoft_surfaceduo/blob/50830de01fd4ddf91fd24bfb48b105737df18c28/security/selinux/ss/services.c#L2794-L2804).
An f10 symlink would also match f1. The reference vendor uses f1 through
f9. Keep the framework’s fixed paths and reject unexpected links. An
existing f3–f9 can now make readlink fail with EACCES, which must still
abort the switch. Never treat a denied link as absent.

## What the PC checks proved

1. Expanded baseline and proposed policy compiled to CIL with checkpolicy
   at policy version 31. Their strict builds both failed with the same
   923 neverallow and 16 extended-permission checks, including the same
   normalized rule and violation lines. These inherited errors remain open.
2. Applied only the generated CIL delta to the packaged system extension
   policy, then linked platform, 30.0 mappings, product, system extension,
   vendor and ODM with the existing build's neverallow checking disabled.
   No permissive domains were present. Round-tripping the binary confirmed
   all seven class-qualified entries and the generic fallback. A host
   prefix model checked adjacent LUNs, other gadgets, wrong classes,
   f3–f9 and the f10 caveat. Actual inode labels still need hardware testing.
3. sepolicy-analyze found both generic reads on the 3104 control and
   neither on the proposed binary. The table's permissions were present.
   No controller write, LUN create/unlink/setattr or link create/unlink
   was available to system_server on these labels. App domains and shell
   lacked the tested file open/read/write and symlink read permissions.
4. Platform system_server retains pre-existing generic configfs write
   and directory permissions. The inherited phhsu_daemon domain also has
   read/write on both new file types and link read through broader policy.
   This is a policy finding, not evidence of a running daemon. Track that
   separately. The change specifically reduces Host Image's added reads.

## Implementation and device checks

1. Update the standalone Duo profile, framework and Kuu importer together.
   Replace the single generic descriptor label check with path-specific
   UDC and LUN labels. Keep O_NOFOLLOW, descriptor mode and ownership
   checks, exact store values, consent, link order and fail-closed restore.
   Update both projects' policy tests to reject generic reads. Keep
   hardware-specific behavior opt-in for other ports.
2. A temporary kernel boot over 3104 can check old-policy compatibility.
   Its root-only policy cannot demonstrate narrow labels. Verify USB and
   charging, touch, Wi-Fi and modem. Do not flash a boot partition for
   this first check.
3. Test the proposed policy with the matching kernel and framework. Account
   for rw-system.sh installing the packaged kernel on first startup. An
   older kernel with the new policy must refuse sharing without changing
   USB. Verify recovery copies and keep the owner nearby for restarts.
4. Confirm actual descriptor labels and link access through the trusted
   service without adding shell access. Exercise both connector modes,
   MTP, charge-only, disk and CD-ROM, debugging on and off, hashes,
   screen lock, unplug, repeated eject, restart and failure recovery.
   Inspect AVCs, confirm unrelated nodes remain generic and verify the
   next normal boot. Keep stable distribution gated until review.


## Temporary #189 over 3104

The test image used the same configuration, ramdisk, DTB and kernel
release as #188. Only security/selinux/hooks.c changed. All 13,826
built-in export entries and 456 WLAN imports matched. Boot image SHA-256
was `f1eea4f836bbb34b26840a8a33b7fdca02495303cb84ebf1c958a603ea0f2a0e`.

Fastboot booted #189 from memory. Android remained encrypted and enforcing.
Wi-Fi connected, the modem reported firmware and both panels responded
before and after folding. With debugging on, the host read all 17,190,912
bytes of the test ISO as a read-only disk with the expected SHA-256.
Eject returned to IDLE with no error and normal USB. The test file was
removed. No crash entries or new Host Image denials were observed.
The existing vendor init ConfigFS denials were still present.

The normal restart lingered on the Microsoft logo beyond the first USB
wait. Android eventually returned on installed #188 with boot reason
`reboot,shell`, an empty crash log and normal USB. No partition was
flashed. The delay is unexplained. This test used the generic root label
and the original confirmation workflow. It does not validate the new
labels or the subsequent share-on-selection change.

## Signed candidate 2027010101

The [#189 boot image and source change](../../prebuilts/boot/5.4/README.md)
are paired with the scoped policy and descriptor checks. The seven
genfs entries replace both generic read grants. The service rejects a
controller or LUN descriptor with a generic, missing or swapped label.
The standalone Duo profile and the Kuu component pin now both target #189.

The signed system image SHA-256 was
`dc7b22eeae5cfba54f5b083234d7b3696a968e7c0a986ec8969272a4838f2a59`.
The paired policy passed the targeted permission checks. The earlier broad
policy failed the negative control. The separate expanded policy check
still reports the inherited 923 neverallow and 16 extended failures.
This test covers the Host Image permissions only.

On January 1 the original Duo upgraded from 3104 to 2027010101 and
installed #189 automatically. USB disk with debugging on and CD-ROM
with debugging off both shared immediately from Downloads. The PC read
all 17,190,912 bytes read-only in each mode. Both matched SHA-256
`0d3a1e84742c19c17a63bb84ee1787ae4dd1ec5e9473762d465c5d153e32fac2`.
The PC-initiated CD-ROM request showed confirmation. Cancel left IDLE,
zero bytes and no enumeration. The final check showed normal adb, an
empty crash buffer and no matching Host Image denials in filtered logs.
Retain 3104 and #188 as a recovery pair. A separate normal restart on
the installed pair and physical PC boot remain untested.
