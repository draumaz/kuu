# Original Duo USB host detection

## Observed on 2026123006 and kernel #183

The owner connected a GameSir X5 Lite directly to the USB-C port and
repeated the connection. It stayed unpowered by visual inspection. The
owner also reported an OTG failure. Over Wi-Fi, Android reported USB host
support but zero host connections since boot, no enumerated USB devices,
and no host connection in the settled state. The kernel log showed no
new xHCI bus or device enumeration during the captured interval. The
available logs do not measure voltage or establish whether the connector
detected the accessory. SELinux limited direct shell reads of port state.

## Working hypothesis

An earlier #181 USB PD trace on this handset reported missing Type-C
mode, orientation, power-role and policy-start IIO channels (ENODEV).
The USB PD policy code is unchanged in #183. See
[policy_engine.c](https://github.com/draumaz/kernel_microsoft_surfaceduo/blob/81869007a3f12ec048f80cf565ff3bb9c302c5ae/drivers/usb/pd/policy_engine.c#L581-L612).
The fallback added in 9cbbbe13c maps VBUS present to a default external
source and absent to disconnected. Neither value identifies an attached
sink. In that case the normal policy path cannot choose PR_SRC for
an unpowered controller. Charging and PC USB can still work.

A local host test compiled usbpd_get_psy_iio_property and
usbpd_process_typec_mode from #183 with simulated inputs. Without the
mode channel the results were NONE and SOURCE_DEFAULT for absent and
present VBUS respectively. Supplying TYPEC_SINK through the channel
selected PR_SRC in both model cases. These are function tests, not
measurements of the port. The temporary boot below verifies the channel and attachment behavior.

## Temporary kernel #185 on the original Duo

The X5 Lite worked on the owner's Pixel 9. On the Duo both the mode
and orientation IIO channels were absent. Three direct X5 Lite inserts
each produced SMB5 misc 0xc9, SRC_MODE, TYPEC_SINK and extcon=0. Detach
interrupts also arrived. There was no PD source transition, regulator
enable request or USB enumeration. The controller stayed dark. A PC
reconnect showed misc 0xab and working wired ADB at a 500 mA limit.

The first bridge rejected bit 7 unconditionally. Both readings have
bit 7 and completed CC debounce set. In smb5-lib.c the liquid detection
worker smblib_lpd_ra_open_work exits when debounce has completed.
The source attach handler runs smblib_src_lpd before setting SRC_MODE.
The IRQ reading alone cannot establish the value on a later policy read.

## Temporary kernel #186

Require completed debounce and a fresh attached Rd/open source reading.
Retain the SMB5 liquid checks, moisture state, role-swap veto, voltage
checks and post-ramp attachment check. The host-side simulation passed
all 8192 misc and sink combinations, including 0xc9 with plain Rd/open,
plus faults and detach during startup.

Two direct X5 Lite connections now reached source mode on CC1. The
driver reported 5,025,126 and 4,992,426 µV. Both times xHCI enumerated
3537:1116 and the owner confirmed D-pad response. Android InputReader
reported GAMEPAD and JOYSTICK. The USB gadget field host_connected
remained false during active controller use, so use host enumeration
and InputReader for this test. Each detach returned zero from regulator
disable, stopped the host and removed both buses. The first subsequent
wall connection charged both packs with a reported limit of 2.3–2.5 A.

PC USB subsequently enumerated at 500 mA with wired ADB. A normal
restart returned to #183 on 2026123006 with SELinux enforcing, Wi-Fi
connected, modem firmware present, touch registered, both packs at 73%
and an empty crash buffer. No partition was flashed.

## USB hub and thumb drive

After returning to #183, Android saw zero host connections and no disks.
A second temporary #186 boot isolated the empty hub. Both connector
orientations reported SRC_MODE with TYPEC_SINK_POWERED_CABLE, misc 0xc9
and 0xcb. The light stayed off. #186 accepted only Rd/open, so Rd/Ra
never reached the USB PD source state. No filesystem was involved.

Temporary #187 preserves the distinction between Rd/open and Rd/Ra so
Qualcomm's existing VCONN path can run for the latter. Recheck the mode
against live CC status at startup and around the VBUS ramp. Simulated
tests include VCONN failure, detach during ramp, role mismatch, VBUS
failure and both orientations.

On CC2, #187 enabled VCONN and VBUS, measured 5,024,346 µV and
enumerated both hub interfaces (05e3:0610 and 05e3:0625). A downstream
346d:5678 drive bound to usb-storage and appeared as a 15.7 GB SCSI
removable disk. Android vold identified ISO 9660 and declined to mount
it. PublicVolume.cpp accepts vfat and exfat here. CONFIG_ISO9660_FS
is unset. This confirms transport, not file access. No drive formatting
or file inspection was performed.

Disconnect returned zero from VBUS disable and stopped host mode.
Flipping the empty hub to CC1 produced 5,027,850 µV and the same two
hub interfaces. No disk was present and the Android crash log was empty.

## Build 3007

Kernel [#188](https://github.com/draumaz/kernel_microsoft_surfaceduo/commit/50830de01fd4ddf91fd24bfb48b105737df18c28)
removes trial logging from the combined fix. It retains the #183 ramdisk,
device tree, command line and kernel configuration. All 13,826 exported
symbol versions and 456 Wi-Fi imports matched. The build embeds #188
through the normal first-boot installer.

From the Kuu checkout run these tests against that kernel source.

```sh
python3 tools/usb_host/check.py /path/to/kernel
python3 tools/charging/check.py /path/to/kernel
```

The host test compiles the actual charger and policy functions with
simulated registers, IIO and regulator calls. It cannot validate physical
voltage, interrupt ordering, system suspend or file access.

## Installed 3007 on the original Duo

Upgraded 3006 in place with no data wipe. The first boot installed #188
and a subsequent normal restart kept it. Both starts completed with
SELinux enforcing, file encryption, Wi-Fi connected, modem firmware
present, touch registered and empty crash buffers. The installed boot
image, app launch library, OTA certificate store and system apps matched
the verified image. The owner confirmed touch before and after folding.

Android registered the GameSir X5 Lite (3537:1116) and the owner confirmed
D-pad input. The owner saw the hub light in both orientations. The #188
trace captured one complete hub session with both USB 2 and USB 3 devices.
The #187 trace independently verified both orientations. Neither test
establishes successful file access on a FAT32 or exFAT drive.

On #187 a PC data connection after prolonged controller use showed zero
charging current. PC USB reported a 500 mA limit after both #188 boots.
Switching from hub to wall on #188 produced a DWC3 controller event and
soft reset, then first-plug charging on both packs with Android reporting
a 2.65–2.8 A limit. Follow up on rapid role changes, prolonged controller
use followed by PC USB, suspend and a known FAT32 or exFAT drive.
Pass-through charging remains untested.

## FAT32 with a Linux partition type

On 3007 the owner reformatted the 15.7 GB stick as FAT32. The kernel
found the partition, but vold logged `PART 1 83` and probed the entire
disk after skipping it. Linux reported a vfat FAT32 filesystem inside
an MBR partition of type 0x83. Changing only the type to 0x0c restored
access on the Duo. This confirms FAT32 support on 3007.

The [vold patch](../../patches/duo/platform_system_vold/0001-Probe-USB-Linux-partitions-for-portable-FAT-filesystems.patch)
probes a USB 0x83 partition with ReadMetadataUntrusted. Only vfat or
exfat enters normal public-volume handling. No new filesystem driver or
SELinux permission is required by the source change. The partition type
is left alone. The fallback is disabled during automatic formatting.

Patch replay and formatting checks passed. Linux blkid distinguished
vfat, ext4 and blank partitions in disposable 0x83 image fixtures.
This did not execute Android vold. After the next build, test a spare
0x83 FAT32 stick and exFAT stick under enforcing SELinux, verify file
access and safe eject, then check the original partition types on a PC.
Retest ordinary 0x0c media and confirm an ext4 partition is skipped.
Do not accept a format prompt during these checks.

## December 31 compatibility checks

The 3011 kernel lists vfat, exfat and ext4. On the PC, disposable FAT32,
exFAT, ext4 and blank fixtures passed both the host probe and Android's
host build of libext2_blkid. A harness exercised the patched vold branch
with simulated partitions. Only FAT32 and exFAT were accepted for USB
type 0x83. Ordinary 0x0c and 0x07 handling and the non-USB, missing
node and automatic format guards passed. This leaves real-media discovery,
SELinux, mounting and safe eject on the Duo unverified for the new path.

## 2027010103 on kernel #189

The GameSir X5 Lite appeared as 3537:1116 and Android registered the input
device. The owner confirmed light and D-pad input. Android detected the
direct wall connection on the first plug. Both packs were at 99–100%,
so this check establishes detection only. The owner skipped the hub and
spare drive checks because the hub was unavailable. The #189 host policy
harness passed 8,192 CC and status combinations plus detach, error and
fallback cases.
