# App launches stall behind Chrome on the original Duo

## Reproduced on 2026123005, kernel #183

Opening Chrome or a Chrome custom tab can leave unrelated apps at their
splash screens. Already running apps can still resume. The bottleneck is
Android's process-start thread. Clearing application data is unnecessary.

On December 30, the system waited 68.2 seconds for Chrome's native sandbox
startup. Firefox spent 44.2 seconds of that interval waiting for its own
process. It reached the first frame about half a second after starting.
In a second run Chrome displayed its window in 630 ms and a warm Settings
process resumed. Meanwhile the native child aborted four milliseconds
after it was spawned. The sandbox request took 70.2 seconds and the
fallback child aborted too.

The native app zygote never opened its socket. The system recorded repeated
connection refusals, followed by an AppZygote fallback on the same thread.
In frameworks/base, android.os.ZygoteProcess uses a 60,000 ms budget divided
by a 5 ms sleep. Each retry also costs a connection attempt and logging.

## Candidate fix in 2026123006

The crash helper failed before producing a backtrace. Source review and
two read-only probes identified a failure path consistent with both aborts.
The Duo kernel supports capability numbers through CAP_BPF (39). On this
device libcap reported 40 capability bits. PR_CAPBSET_READ succeeded for
37–39 and returned EINVAL for 40 and 41. Android 17 includes
CAP_CHECKPOINT_RESTORE (40) in the native zygote's bounding set checks.
The original Rust code panics on any read error, before renaming the child.

The [native zygote patch](../../patches/duo/platform_system_zygote/0001-Respect-kernel-capability-range.patch)
allows only EINVAL for a number outside a positive libcap range. A successful
read still controls whether a capability must be dropped. Unexpected errors,
in-range failures and failed drops remain fatal. The change leaves SELinux,
kernel #183, sandbox selection and connection timeouts alone.

## Hardware checks

1. Confirm build 2026123006, enforcing mode, kernel #183 and the packaged
   libzygote.dylib.so hash. Check Wi-Fi, modem, touch and folding.
2. Capture process-start, native zygote, crash and launch events before
   opening Chrome. Confirm the native sandbox stays alive and a page renders.
3. Launch an app whose process is absent during Chrome startup. Measure
   process start and first frame separately. An already running Settings
   process can hide the fault.
4. Repeat with a custom tab and after several minutes. Check for native
   child aborts, connection retries, fallback, queued starts and new denials.
   Keep raw logs private. A visible browser window alone is insufficient.

## 3006 PC checks

The signed image is 4,576,215,040 bytes. Its SHA-256 is
`2520f1fd557e8655f82a195dfc121305fed51b1210c0908fcd9b956f41e700e5`.
The packaged 64-bit libzygote.dylib.so differs from 3005 and matches the
new build output. Its SHA-256 is
`f3e0b673c125605b28c2403c82c33529edf6716cde493919a017e6a87e374063`.
The previous system image and matching app signers were verified.
The policy compiled against the Duo vendor files matches 3005. The signed
output and staged copy both passed image verification. Eleven host cases
exercised the patched match expression with simulated read, range and
drop results. Hardware results follow.

## Original Duo results on 3006

Installed over signed 3005 on system_a. All 17 writes passed. The installed
native library matched the staged copy. Kernel #183, encryption and SELinux
enforcement were retained. Touch worked before and after a fold. Wi-Fi
connected and the modem reported firmware.

| Test | Result |
| --- | --- |
| First Chrome launch | Window in 721 ms. Native parent created a sandbox child in 103 ms. Owner confirmed page rendering and scrolling. |
| Calculator 11 seconds later | Cold start in 599 ms. |
| Chrome after a two-second stop | Cold start in 450 ms, reusing the native parent. Clock started cold in 615 ms. |
| Chrome after a nine-second stop | No Chrome processes remained. New native parent created a sandbox child in 39 ms. Cold start in 444 ms. |

The first and third launches logged 13 and 6 brief socket retries respectively.
Both reached a working sandbox. On 3005 the first native child aborted and
the process-start thread waited over a minute. Check the outcome and
duration when evaluating future logs, since retries alone can occur normally.

The Google app opened Chrome's CustomTabActivity in 213 ms. The owner
confirmed normal app switching afterward. Two Chrome sandbox processes
were running at the final check. The crash buffer was empty and neither
native launch fell back. Both battery packs reported 84%.
