# On-device update trials

Status as of 3004. The shipped updater still downloads a verified archive
for manual installation. None of the code in this directory runs at boot.
The experimental Android code has no entry in Settings or exported service.
The stable feed stays at schema 1 with download-only delivery.

## What the Duo supports

On the original Duo the vendor service advertises HIDL boot control 1.1.
The Android 17 client in `hardware/interfaces/boot/aidl/client/BootControlClient.cpp`
rejects versions below 1.2. The installed bootctl returned 70 on all slot
queries. Finding a running update_engine process is insufficient.
The two normal super metadata slots contained system_a, vendor_a/b and
odm_a/b. The third metadata copy had an empty system_b and a different
layout. Do not use it to infer a bootable second system.

The legacy PHH path chooses a file-backed system early in init. It
allocates 4 GiB, smaller than 3001 by 280,322,048 bytes, can select a
slot without proving a successful write, and deletes the other image at
boot completion. Keep its selector and services out of the Kuu flow.
No changes to active boot selection, recovery, vendor or userdata are
needed for the offline tests below.

## Signed preflight

The host tool `../preflight.py` accepts a verified source image, a dated
target image and archive, notes and a new output path. Run the normal
private image checks on both inputs before preparing a real trial.
The tool requires Python cryptography and the local signing configuration.
It verifies the release certificate matches both images, checks both boot
hashes against the tracked kernel, and uses the existing preview checks
for the archive and image bytes.

The signed bytes are the ASCII prefix `Kuu OTA preflight v1\n` (a final LF),
the source build as an unsigned big-endian 64-bit integer and the exact
UTF-8 schema 1 download manifest, up to 32 KiB. The last 512 bytes of the
packet are the SHA256withRSA signature. This format is **only for preflight**.
Never interpret a download signature as permission to install.

TrebleApp verifies against the single RSA-4096 release certificate in the
installed system's otacerts.zip. It requires a supported privately signed
source, an exact build match, a newer target, the same embedded boot hash
and room for the archive plus raw image and 512 MiB. This space check is
a lower bound. A rehearsal downloads privately, checks both lengths and
hashes, then deletes the temporary file. It never writes a block device.
The embedded boot hash cannot prove the active boot partition matches.
A production installer must check the actual boot partition independently.

## Run offline

From the Kuu clone with JDK 17 and the patched Android tree alongside it,
run the following. The fixtures generate temporary public certificates
and signatures. The disposable private keys stay in memory.

```bash
(cd tools/ota && python3 -B -m unittest test_stable test_preflight)
KUU_TEST_PREFLIGHT=1 bash tools/ota/test-ota.sh config/ota-signed.json
out=$(mktemp -d)
c++ -std=c++20 -Wall -Wextra -Werror -fsanitize=undefined \
    tools/ota/trial/TrialStateTest.cpp -o "$out/trial"
"$out/trial"
```

## Recovery requirements before a device trial

1. Prove the Duo can map a disposable image from its encrypted data
   partition before unlock. Test with an isolated name, no selector and
   no switch-root. Confirm clean removal after a normal restart.
2. Make the trusted base validate the candidate before mounting it.
   Bind a separate signed install authorization to the actual source,
   boot image, rollback version, image size and digest. Check the mapped
   device after writing and protect its contents through boot. Prevent a
   trial from automatically replacing the active kernel.
3. Store the selector in a separate namespace. Persist an attempt before
   handing control to a candidate. Use atomic writes, durable generation
   checks, bounded boot deadlines and integrity checks. Keep the confirmed
   image and base available even if mapping or persistence fails.
4. Require two consecutive healthy boots within three attempts. Validate
   the expected build, data unlock, SELinux, SystemUI, touch and radios.
   Reject stale health reports and keep shared data backward compatible.
   Prove automatic recovery after an interrupted download, incomplete
   write, invalid image, failed mount and failed startup in isolation.
5. Only after the above, arrange attended hardware trials with two known
   good updates and a non-destructive rollback. Keep manual installation
   available. A previous download-only client will need a computer to
   install the first version containing trusted boot and recovery logic.
