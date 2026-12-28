# Kuu updates for Surface Duo 1

Part of the [Android 17 release plan](STARTUP_RELEASE_PLAN.md).
The December 27 client implements stable discovery and verified downloads.
See the [release procedure](../../tools/ota/README.md) for future builds.
The installation and recovery work in section 3 is still pending.

## What the owner sees

Install the first Kuu-connected image once using the normal manual
upgrade. Earlier builds read the upstream Android 16 feed, so changing
Kuu's repository cannot redirect them.

From that build onward, **Settings → System → System updates** checks
Kuu. A newer stable release shows its version, size and release notes.
The owner chooses whether to download. A completed download is verified
against the published archive. Preserve manual installation and clearly
label it when in-place installation is unavailable. Never start an
install or reboot on a feed check.

An older client that can only download will need a manual upgrade to
the first install-capable client. A server flag alone cannot add that
capability. If avoiding that second manual upgrade is essential, complete
the installation tests below before shipping the first connected build.

## 1. Establish one stable source

- Use the URL already documented by Kuu's tooling,
  `https://raw.githubusercontent.com/draumaz/kuu/main-17/config/ota.json`.
  Serve the exact tested archive from `draumaz/kuu` GitHub Releases.
  Use separate test fixtures and a private candidate channel. Never
  publish test builds, deliberate corruption or prereleases to stable.
- Replace the legacy Android 16 contents of `config/ota.json` with a
  versioned Kuu manifest. Support an explicit empty feed with no eligible
  release as the bootstrap state. Until the stable branch is promoted,
  reject the old document and test against a controlled fixture.
- Change `device/phh/treble/aosp.mk`. Bake in the URL, a monotonically
  increasing numeric Kuu build number, channel and explicit variant.
  Allocate a number once per distinct candidate. Reuse it only for the
  exact same release bytes. Keep the human-readable tag independent.
  Require a concrete Duo 1 hardware match and Android 17 GApps ARM64 A/B.
  Development builds must opt into a test channel explicitly.
- The December 25 and 27 images both report `ro.system.build.date.utc`
  of `1797893811` and `ro.build.flavor=generic_system-user`. The legacy
  publisher defaults to `treble_arm64_bgN`. Check the effective values
  on the Duo. Use the same explicit variant ID in product configuration,
  manifest generation and the app. Compare Kuu build numbers numerically.
  Neither a reused build date nor a generic flavor identifies a release.
- Regenerate the build graph for the product change. Rebuild and sign
  TrebleApp using the existing project workflow. Export patches for
  `device_phh_treble`, `treble_app` and any changed Android projects.
  Inspect the final ext4 image for the exact properties, APK and helpers.
  Audit the separate legacy `files/ota.sh` path, which fetches from
  phhusson. Remove it from Kuu packaging if unused or route it through
  the same verified implementation. Avoid a second update source.

## 2. Verify the release before offering it

Keep the existing `version`, `date` and `variants` fields for tooling.
Add schema, product, Android major, channel, build number, release notes,
minimum client capability and permitted delivery modes. For each variant
record the canonical name, exact HTTPS release asset URL, compressed
`size`, raw `image_size`, `xz_sha256`, `sha256` and embedded boot hash.
Generate these from the frozen, verified files. A manifest must never
name an archive that has been replaced since testing.

- In `UpdaterActivity.kt`, separate check, download and install. Validate
  the entire document before enabling a button. Require one compatible
  variant and a strictly newer build. Fail closed for a wrong channel,
  product, platform, source, duplicate entry, invalid length or missing
  hash. Reject downgrades and repeated offers of the installed build.
- Bind the release link to the expected repository, tag and filename.
  Handle GitHub's HTTPS release asset redirects. Check response status,
  length, free space, archive digest and decompressed size and digest.
  Report a failed check separately from “up to date”. Keep incomplete
  downloads private and remove them on failure. Keep the verified archive
  available for the owner to save for manual use.
- For privileged installation, authenticate the manifest with a release
  signature verified against a public key shipped in the client. Use an
  established signing tool and library. Keep private keys out of the
  repository and image. A pair of checksums from the same feed checks
  file integrity but does not authenticate the publisher.
- Test offline, timeouts, malformed or empty responses, mismatched files,
  redirects, low storage, cancellation, retry, a current build, an older
  build, a legitimate newer build and mismatched variants. Confirm the
  real Settings entry opens Kuu's updater on the Duo. Discovery and
  download-only operation must leave boot selection untouched.

## 3. Make in-place installation recoverable

The previous updater started preparing a bootable image during download.
The PHH helper uses files under `/data/gsi/phh` and a selector at
`/metadata/phh/img`. These are separate from physical bootloader slots.
The December 27 raw image is 4,571,611,136 bytes. The helper reserves
4,294,967,296 bytes, a shortfall of 276,643,840 bytes. The app's 4.5 GiB
free-space check does not increase that allocation.

1. Update `device/phh/treble/ota/phh-ota.cpp` and its service interface.
   Allocate a bounded, block-aligned backing image for the authenticated
   raw size. Include the retained rollback image, download and working
   margin in the free-space calculation without double-counting existing
   files. Verify mapping, target identity and capacity before writing.
2. Replace unbounded waits for a stopped service with timeouts and an
   explicit result for the current attempt. Check every write, flush,
   read-back and selector update. An error leaves the old system selected.
3. Coordinate `system/core/init/selinux.cpp` (`setupPhhOta`),
   `phh-ota.rc` and `rw-system.sh`. Preserve the known-good system and
   matching boot until the trial completes. Decide fallback in the
   already-flashed base before switching root. Bound trial boots and
   restore the previous selection after failure. Delay cleanup until
   health is confirmed. Account for Kuu's automatic kernel installation
   and extra reboot. Until paired rollback is proven, restrict in-place
   trials to matching boot hashes and deliver kernel changes manually.
4. Prove the failure paths with isolated fixtures before a live trial.
   The [historical test notes](https://github.com/draumaz/kuu/blob/d1873c9/tools/ota/README.md) record a
   non-booting image that required data loss to recover. Do not rerun
   destructive cases on the owner's phone. Test invalid manifests and
   interrupted downloads without writing to the live boot selection.
5. On the real Duo, use a private feed and two known-good candidates.
   Confirm N sees N+1, installs only after a deliberate choice, preserves
   data, boots the intended image, survives another restart and sees no
   repeat offer. Verify a second upgrade and non-destructive rollback
   before opening stable installation. A successful manual flash does
   not constitute an OTA test.

## 4. Publish each release once

1. Adapt the existing `tools/ota` helpers. The retired test scripts could
   overwrite the production branch, replace assets or run unscoped ADB.
   Separate stable publishing from test commands, make preview the
   default, target the verified Duo explicitly and reject production
   targets for all negative tests. Update the old README and Linux
   command handling.
2. Build and test the candidate, freeze the release commit and verify
   the exact compressed and raw bytes. Generate the manifest locally
   from those files. Check the previous stable build number and validate
   the proposed response in the same parser used by the app.
3. Publish the GitHub release and checksum first. Fetch the public asset
   and verify both hashes and lengths. Promote the manifest in a separate
   reviewed commit on `main-17` only after the public download works.
   Preserve the tag at the tested release commit and sync the metadata
   commit back to `dev-17` before the next release.
4. Check the actual uncached and normal feed responses. Allow for cache
   propagation. Confirm the shipped build sees no update and a compatible
   prior client sees exactly one. For the first release, use a test
   fixture for that prior client. Keep the last good manifest to withdraw
   an offer. Withdrawing an offer cannot roll back installed phones.
