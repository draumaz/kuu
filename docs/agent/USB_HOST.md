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
measurements of the port. Missing channel data on this boot and actual
CC detection remain unverified.

## Next hardware check

Use a temporary diagnostic kernel while the owner is available. Capture
SMB5 attach and detach, cable orientation, measured Type-C mode, policy
channel availability, role decisions, VBUS regulator result, USB host
notification and xHCI enumeration together. Compare the X5 Lite with a
known working low-power accessory. Preserve the existing disconnect,
overcurrent and moisture protections. Never infer a sink from absent VBUS
alone or force a source role. Confirm detach powers down and retest PC
USB and wall charging in both orientations before shipping a change.
