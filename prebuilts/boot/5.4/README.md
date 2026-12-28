# Surface Duo 1 kernel

This is boot image #183, Linux `5.4.302-kuu-5.4+`. The
[kernel source](https://github.com/draumaz/kernel_microsoft_surfaceduo/commit/81869007a3f12ec048f80cf565ff3bb9c302c5ae)
includes the SPI HID recovery fix from #170 and restores the read-only
touch firmware version used by the original Duo's startup service.
When a dedicated Type-C charger replaces a PC, SMB5 can retire the
previous USB suspend request after confirming the new source limit.
It retains the tested `sm8150-v2.dtb`, Android ramdisk and boot options.
There are no temporary diagnostic options in this image.

- SHA-256 `1c5a7ef55073fed5ccbae39c4d4a080006b55ac2610e0ba2f7b34df4f726180b`
- `stage-boot-image.sh` copies it to
  `aosp/vendor/surface/prebuilts/boot/5.4/boot.img` and generates
  `boot.img.sha256`.
- The `vendor_surface` patches 0003 and 0004 copy both files to
  `/system/etc/duo/boot.img` and `/system/etc/duo/boot.sha256` in the system
  image.
- The `device_phh_treble` patch 0038 updates `rw-system.sh`. On the original
  Surface Duo, the first startup checks the active `boot<slot>` partition.
  If the image differs, Kuu writes the embedded image, records
  `/metadata/duo_boot_sha256` and restarts once. If the partition matches,
  it only records the marker. Once the marker matches, Kuu leaves a
  manually flashed boot image alone.

When replacing `boot.img`, also update the following files.

- `EXPECTED_SHA` in
  `skills/kuu-system-image-build/scripts/stage-boot-image.sh`
- `EXPECTED_BOOT` in
  `skills/kuu-system-image-build/scripts/verify-image.sh`
- `RELEASE_*.md` boot-image hash notes and `HANDOFF.md` hashes/paths.
