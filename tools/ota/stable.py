#!/usr/bin/env python3
"""Create a Kuu stable preview locally. This command never publishes a feed."""
import argparse
from datetime import datetime
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import ssl
import sys
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[2]
URL = "https://raw.githubusercontent.com/draumaz/kuu/main-17/config/ota-signed.json"
CHANNEL = "signed-stable"
# SHA-256 of the public Kuu release certificate in the system OTA trust store.
CERT_SHA256 = "bc4836314694a067a14a26055d7485ba3ddd68413b0e3f86e9861a25f61ba285"
RELEASES = "https://github.com/draumaz/kuu/releases/download"
VARIANT = "treble_arm64_bgN"
NAME = re.compile(r"aosp-arm64-ab-gapps-17\.0-([0-9]{8}(?:[0-9]{2})?)\.img")
BLOCK = 1024 * 1024


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_fields(pairs):
    fields = {}
    for name, value in pairs:
        require(name not in fields, f"Duplicate stable feed field {name}")
        fields[name] = value
    return fields


def image_file(image, path):
    data = subprocess.check_output(
        ["debugfs", "-R", "cat " + path, str(image.resolve())],
        stderr=subprocess.DEVNULL,
    )
    require(data, f"Missing {path} in system image")
    return data


def check_certificate(image):
    with ZipFile(BytesIO(image_file(image, "/system/etc/security/otacerts.zip"))) as store:
        require(store.namelist() == ["releasekey.x509.pem"], "Unexpected OTA trust store")
        pem = store.read("releasekey.x509.pem").decode("ascii")
    require(sha256(ssl.PEM_cert_to_DER_cert(pem)).hexdigest() == CERT_SHA256,
            "Image has a different release certificate")


def metadata(image, *, allow_early_source=False):
    props = image_file(image, "/system/build.prop").decode().splitlines()

    def prop(key):
        values = [line.split("=", 1)[1] for line in props if line.startswith(key + "=")]
        require(len(values) == 1, f"Missing or duplicate {key}")
        return values[0]

    number = prop("ro.system.kuu.build")
    require(re.fullmatch(r"[1-9][0-9]{0,9}", number), "Invalid build number")
    # Legacy trials have the enable flag but no production designation.
    usb = [v for v in props if v.startswith("ro.system.kuu.usb_image=")]
    channel = [v for v in props if v.startswith("ro.system.kuu.usb_image_channel=")]
    if int(number) >= 2027010103:
        require(usb == ["ro.system.kuu.usb_image=true"] and
                channel == ["ro.system.kuu.usb_image_channel=production"],
                "Production Host Image build required")
    else:
        require(not usb and not channel, "Experimental USB build is not stable")
    # 3001–3003 used the private identity before the channel split. They can
    # only be sources for offline experiments, never new release targets.
    early = allow_early_source and 2026123001 <= int(number) <= 2026123003
    require(early or int(number) >= 2026123004, "Build predates the signed feed")
    for name, expected in [
        ("ro.system.ota.json_url", URL.replace("ota-signed.json", "ota.json") if early else URL),
        ("ro.system.kuu.channel", "stable" if early else CHANNEL),
        ("ro.system.build.tags", "release-keys"),
        ("ro.system.kuu.variant", VARIANT),
        ("ro.system.build.version.sdk", "37"),
        ("ro.system.build.type", "user"),
    ]:
        require(prop(name) == expected, f"Unexpected {name}")

    check_certificate(image)
    epoch = int(prop("ro.system.build.date.utc"))
    require(0 < epoch <= 253402300799, "Invalid build date")
    boot = sha256(image_file(image, "/system/etc/duo/boot.img")).hexdigest()
    embedded = image_file(image, "/system/etc/duo/boot.sha256").decode().splitlines()
    require(embedded in ([boot + " *boot.img"], [boot + "  boot.img"]),
            "Invalid embedded boot checksum")
    require(sha256((ROOT / "prebuilts/boot/5.4/boot.img").read_bytes()).hexdigest() == boot,
            "Embedded boot differs from the tracked boot image")
    return int(number), epoch, boot


def archive_hashes(image, archive):
    compressed = sha256()
    with archive.open("rb") as src:
        for chunk in iter(lambda: src.read(BLOCK), b""):
            compressed.update(chunk)
    checksum = Path(str(archive) + ".sha256").read_text(encoding="ascii")
    require(checksum == f"{compressed.hexdigest()}  {archive.name}\n", "Archive checksum mismatch")
    raw = sha256()
    with image.open("rb") as src, subprocess.Popen(
        ["xz", "--decompress", "--stdout", "--threads=1", "--memlimit-decompress=128MiB",
         "--", str(archive)], stdout=subprocess.PIPE
    ) as decoder:
        try:
            for chunk in iter(lambda: src.read(BLOCK), b""):
                require(decoder.stdout.read(len(chunk)) == chunk, "Archive and raw image differ")
                raw.update(chunk)
            require(not decoder.stdout.read(1), "Unexpected trailing image data")
            require(decoder.wait() == 0, "XZ integrity check failed")
        finally:
            if decoder.poll() is None:
                decoder.kill()
    return raw.hexdigest(), compressed.hexdigest()


def preview(image, archive, notes):
    match = NAME.fullmatch(image.name)
    require(match and archive.name == image.name + ".xz", "Expected a matching dated Android 17 GApps image and .xz")
    version = datetime.strptime(match[1][:8], "%Y%m%d").strftime("v%Y.%m.%d")
    size, raw_size = archive.stat().st_size, image.stat().st_size
    require(0 < size < 2**31 and size < raw_size <= 8 * 2**30 and raw_size % 4096 == 0,
            "Unexpected archive or image length")
    notes = notes.strip()
    require(0 < len(notes.encode("utf-16-le")) // 2 <= 2400 and
            not re.search(r"[\x00-\x09\x0b-\x1f\u202a-\u202e]", notes), "Invalid notes")
    build, epoch, boot = metadata(image)
    if len(match[1]) == 10:
        require(match[1] == str(build) and build % 100 != 0, "Revision must match the build")
        version = f"v{build}"
    previous = json.loads((ROOT / "config/ota-signed.json").read_text(encoding="utf-8"),
                          object_pairs_hook=unique_fields)
    require(type(previous["schema"]) is int and previous["schema"] == 1 and
            previous["product"] == "duo" and previous["channel"] == CHANNEL and
            type(previous["android"]) is int and previous["android"] == 17 and
            type(previous["build"]) is int and 0 <= previous["build"] < build,
            "Expected a higher build number than the checked-out stable feed")
    require(isinstance(previous["version"], str) and
            (previous["version"] == "" if previous["build"] == 0 else
             (re.fullmatch(r"v[0-9]{4}\.[0-9]{2}\.[0-9]{2}", previous["version"]) or
              previous["version"] == 'v%d' % previous["build"])),
            "Invalid previous stable version")
    require(previous["version"] != version, "Do not reuse a stable tag")
    raw_hash, archive_hash = archive_hashes(image, archive)
    return {
        "schema": 1, "product": "duo", "android": 17, "channel": CHANNEL,
        "build": build, "version": version, "date": epoch, "notes": notes,
        "min_client": 1, "delivery": ["download"],
        "variants": [{
            "name": VARIANT, "url": f"{RELEASES}/{version}/{archive.name}",
            "size": size, "image_size": raw_size, "xz_sha256": archive_hash,
            "sha256": raw_hash, "boot_sha256": boot,
        }],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--notes", type=Path, required=True, help="Short UTF-8 release notes for Settings")
    args = parser.parse_args()
    try:
        doc = preview(args.image, args.archive, args.notes.read_text(encoding="utf-8"))
        data = json.dumps(doc, indent=2, ensure_ascii=False) + "\n"
        require(len(data.encode()) <= 32768, "Feed too large")
        sys.stdout.buffer.write(data.encode())
    except (BadZipFile, ValueError, OSError, KeyError, IndexError, TypeError, subprocess.SubprocessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
