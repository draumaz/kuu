# First wall connection after a PC session

## What failed on the original Surface Duo

On December 27 a wall charger failed to start charging once on temporary
kernel #181. The owner reconnected the cable after six seconds. Only the
second connection appeared as AC power. Both attempts logged a 3 A Type-C
current advertisement. That log describes an available limit, so the
first trace alone could not explain the difference.

We repeated the switch from PC USB on the installed #182 kernel in build
`2026122702`. This time the owner left the wall plug seated for more than
nine minutes. Read-only samples captured the deciding difference.

| Reading | PC | First wall plug | Same cable reconnected |
| --- | --- | --- | --- |
| Charger class from SMB5 | Standard data port | Dedicated | Dedicated |
| Type-C source | High | High | High |
| Power Delivery active | No | No | No |
| USB power supply current request | 500 mA | 2 mA | Inactive |
| Effective input limit | 500 mA | 2 mA | 3 A |
| Settled input limit | 500 mA | 0 | 2.70–2.85 A once charging |
| External power online | Yes | No | Yes |
| Example net battery current | −64 mA | −583 mA | +1,666 mA |

The first wall plug had about 4.74 V. It stayed present and offline in
all 37 initial samples over 50 seconds. The charger-disable vote was
clear. The 2 mA request still won the lowest-limit election just before
the owner unplugged. On the second connection the USB-C orientation
and source classification matched the first. It was charging by the
second sample, 1.41 seconds after the first sample on that connection.

## Where the limit came from

At 721.677 seconds after boot, DWC3 logged suspend and a 2 mA draw.
Its VBUS session ended 6.5 ms later. The wall source appeared about ten
seconds after that. The #182 kernel handles this sequence in three steps.

1. `drivers/usb/dwc3/gadget.c` reports the suspend current. The MSM
   driver's VBUS work submits a data port request to the USB power supply
   in microamps.
2. The SMB5 USB setter in `drivers/power/supply/qcom/qpnp-smb5.c` passes
   the request to `smblib_set_prop_sdp_current_max()` in `smb5-lib.c`.
   The result is a `USB_PSY_VOTER` input limit.
3. The Type-C handler establishes a separate `SW_ICL_MAX_VOTER` limit.
   On the failed wall session it correctly selected 3 A. The 2,000 µA
   request still won. `smblib_set_icl_current()` suspends input at or
   below 25,000 µA.

Normal Type-C source removal already tries to withdraw the USB request.
The trace shows what survived, but does not establish the ordering of
that cleanup and the asynchronous draw request. The USB and power-supply
trees are identical between the December 23 kernel and #182. We cannot
date the first occurrence to a particular commit.

## The correction in kernel #183

[The SMB5 change](https://github.com/draumaz/kernel_microsoft_surfaceduo/commit/81869007a3f12ec048f80cf565ff3bb9c302c5ae)
leaves the suspend limit in place on a data port. It waits for charger
detection to identify a dedicated source, confirms the input is present
and checks that the normal medium or high Type-C source limit is already
in place. Only then can it withdraw the old 2,000 µA request. The check
and removal share a lock with USB current requests.

Power Delivery, role swaps, OTG, audio accessories and other USB requests
are excluded. The charger continues to apply the lowest remaining limit
and the existing battery and thermal protections. A 3 A advertisement
alone is insufficient. The PC in this test also advertised 3 A.

## Evidence on the Duo

The owner moved the open phone from PC USB to the same wall charger on
a temporary #183 boot. This time we sampled the unplugged interval too.

| Seconds after boot | Observation |
| ---: | --- |
| 45.260 | PC enumerated. The USB request and settled limit were 500 mA. |
| 220.631 | DWC3 requested 2 mA. The PC session ended 2.4 ms later. |
| 221.050 | VBUS absent. The USB request still won at 2 mA. |
| 228.649 | Type-C source limit changed from 100 mA to 3 A. |
| 228.974 | SMB5 reported clearing the old suspend request on a dedicated charger. |
| 230.200 | Android reported charging. Input was online with a 2.20 A settled limit. |
| 279.280 | Input remained online. The settled limit was 2.55 A and net battery current was +909 mA. |

The first plug worked. All 31 readings from sample 6 through 36 had
positive net battery current. The cable orientation differed from the
#182 control. The recovery log and the enabled request observed during
the unplugged interval show that the new branch ran.

### Installed kernel #183

We repeated the transfer after installing build `2026122703` and
restarting normally. The wall cable orientation, charger class and
source advertisement matched the failed #182 test. On the PC, the
settled input limit was 500 mA. DWC3 requested
2 mA just before disconnect, and that request still set the effective
limit while unplugged. The wall adapter advertised 3 A at 1070.040
seconds after boot. SMB5 cleared the USB request at 1070.370 seconds.

The owner confirmed charging on the first plug. Android reported
charging 1.50 seconds after the first wall sample. All 31 samples
from 6 through 36 showed positive net battery current and a settled
input limit of at least 2.05 A. At 50.78 seconds the battery was
gaining 1,355 mA. These measurements cover this PC and adapter.
The 1.5 A case was tested on the host.

## Repeating the test

The host test compiles the actual USB setter, charger classification and
limit handlers with simulated registers and votes. From the Kuu checkout,
run `python3 tools/charging/check.py /path/to/kernel`. Add `--baseline`
for the #182 checkout. Each run exercises 204 cases with Surface support
enabled and again with it disabled. These cover repeated notifications,
suspend on a data port, different charger classes and requests, failed
reads, role changes, Power Delivery and lower protection limits. They do
not test interrupt ordering.

For a hardware check, transfer from an enumerated PC connection to the
same wall charger. Record the USB request before removal, while unplugged
and on the dedicated source, along with the settled limit, net battery
current and both packs. A successful charge without a stale vote is a
useful control. Direct evidence of recovery also requires seeing the old
request retired.
