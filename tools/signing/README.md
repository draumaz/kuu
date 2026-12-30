# Kuu image signing

Use the Android 17 GApps target and the [build instructions](../../README.md#building-kuu).
For private builds and verification, set `KUU_SIGNING_DIR` in a trusted
Bash session. Keep the location out of repository files and shared logs.
Start in the Kuu clone with the Android tree alongside it.

```bash
AOSP=$(realpath ../aosp)
read -r -s -p 'Absolute path to the signing directory: ' KUU_SIGNING_DIR
printf '\n'
export KUU_SIGNING_DIR
```

Use the same shell for the commands below. An empty setting stops the
helper. If the variable is unset, a previous private build marker blocks
the build and verification. A fresh output tree with the variable unset
uses public Android test keys.

## Provisioning a new identity

Skip this section for an existing Kuu key set. Never generate replacement
keys to fix a missing file. Restore the original set from an encrypted
offline backup. These keys authorize future platform packages, including
packages sharing system identities. Only use a trusted machine, builder
image and reviewed sources.

Run these commands once on the Linux host. Use Python 3.10+, Bash,
OpenSSL and the Android AVB tool from the checkout.

```bash
set -e
: "${KUU_SIGNING_DIR:?Set KUU_SIGNING_DIR before provisioning}"
bash tools/signing/create-keys.sh "$KUU_SIGNING_DIR"
bash tools/signing/create-apex-keys.sh "$KUU_SIGNING_DIR" "$AOSP"
bash tools/signing/configure.sh "$KUU_SIGNING_DIR" --provision
python3 tools/signing/check-keys.py "$KUU_SIGNING_DIR" "$AOSP"
```

For unattended signing, the private files have no passphrase. Keep
the key directory owner-only (0700), files 0600 and the disk encrypted.
Back up the entire directory offline before distribution. The alias
`testkey` inside this directory is a hard link to the new default release
identity for Android's policy tooling. Never copy this directory into
a checkout, artifact, Docker build context, CI cache or support log.

## Building and verifying

The private path uses the local `kuu-a17-builder` Docker image with the
host user's UID and GID, no network, and a read-only bind mount for the
keys. It is sized for the Kuu workstation. Inspect the builder and its
memory limits before using another host. Always start with a full build
after changing keys, build configuration, policy inputs or file lists.

```bash
bash skills/kuu-system-image-build/scripts/build-image.sh "$AOSP"
```

The first private build must pass the verifier before incremental mode.
Keep the mount present for the entire Android build. Do not run an
unwrapped cached Ninja graph to produce a release. Re-run verification
on any staged copy before using it.

```bash
bash skills/kuu-system-image-build/scripts/verify-image.sh "$AOSP" "$IMAGE"
```

Require both `KUU_SIGNED_OK` and `IMAGE_OK`. Verification needs space
for an extracted system image and its APEX contents. It checks the AVB
signature and tree, APK signers, OTA certificate, SELinux certificate
mapping, compressed and original APEX signatures, payloads and embedded
applications. The default app role is releasekey. The exceptions in
`apk-roles.txt` name another role or pin a Google signer by certificate
SHA-256. The presigned Android CTS shim must match the original prebuilt
byte for byte. Review any new packages or module changes before release.

## Migration

Follow the [user migration guide](../../docs/MIGRATION.md). The
[release procedure](../ota/README.md) keeps legacy clients on the old
feed. Private candidates 3001–3003 share Kuu’s platform identity and
can install 3004 manually while retaining data.

Treat the change from public platform keys as a clean-install boundary.
A system backup alone cannot recover erased personal data. Never offer
a new identity as a routine update to existing installations. Check
backups and account recovery, arrange an attended clean install, then
verify setup, networking, touch, camera, charging and SELinux on the Duo.
The system image signature does not enroll a bootloader key. Leave the
bootloader unlocked. Kernel #183 and the downloader are separate from
this change. Signing a GSI does not add in-place OTA installation.
