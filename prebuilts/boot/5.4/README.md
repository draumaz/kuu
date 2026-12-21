# Surface Duo 1 5.4 kernel boot image

`boot.img` is the matched 5.4 boot image (kernel `5.4.302-kuu-5.4+`, kernel
commit `c43bbfb8c` + Duo parallel DSI bring-up/deferred panel-off (`4dc4c52fb`) + USB first-attach fix, plus `sm8150-v2.dtb` and the live Android ramdisk).

- SHA-256: `8e7a1e4f92707a3467f111ac35ed2a5e96ba37ca0e1248e481381eb57bf0161b`
- Source backup copy: `kernel_backups/boot_54_live_android.img` in the
  workspace root.
- `stage-boot-image.sh` copies it to
  `aosp/vendor/surface/prebuilts/boot/5.4/boot.img` and generates
  `boot.img.sha256`.
- `kuu/patches/duo/vendor_surface/0003-...patch` and `0004-...patch` copies both files to
  `/system/etc/duo/boot.img` and `/system/etc/duo/boot.sha256` in the system
  image.
- `kuu/patches/duo/device_phh_treble/0038-...patch` adds logic to
  `rw-system.sh`: on Surface Duo 1 (`ro.hardware=surfaceduo`) first boot after
  flashing writes the embedded boot image to the active `boot<slot>` partition
  if it differs, records `/metadata/duo_boot_sha256`, and triggers one reboot
  into 5.4. If the partition already matches, it only records the marker (no
  reboot). Once the marker matches, a manually flashed stock 4.14/custom boot
  is not overwritten.

When updating the kernel boot image, replace `boot.img` here and update:

- `EXPECTED_SHA` in
  `skills/kuu-system-image-build/scripts/stage-boot-image.sh`
- `EXPECTED_BOOT` in
  `skills/kuu-system-image-build/scripts/verify-image.sh`
- `RELEASE_*.md` boot-image hash notes and `HANDOFF.md` hashes/paths.
