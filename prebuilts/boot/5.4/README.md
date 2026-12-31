# Surface Duo 1 kernel

This is boot image #188, Linux `5.4.302-kuu-5.4+`. The
[kernel source](https://github.com/draumaz/kernel_microsoft_surfaceduo/commit/50830de01fd4ddf91fd24bfb48b105737df18c28)
includes the SPI HID recovery fix from #170 and restores the read-only
touch firmware version used by the original Duo's startup service.
When a dedicated Type-C charger replaces a PC, SMB5 can retire the
previous USB suspend request after confirming the new source limit.
The Type-C driver recognizes controllers and USB hubs on legacy Duo
firmware. See the [USB host tests](../../../docs/agent/USB_HOST.md).
It retains the tested `sm8150-v2.dtb`, Android ramdisk and boot options.
There are no temporary diagnostic options in this image.

- SHA-256 `044b426527b670aa8ed2c766beefa21015cc2b2c6f6b1e32d3ced603d8de8c3a`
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
