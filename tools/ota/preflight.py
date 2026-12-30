#!/usr/bin/env python3
"""Create an offline, signed Kuu compatibility check. No publishing or installation."""
import argparse
from io import BytesIO
import json
import os
from pathlib import Path
import struct
from zipfile import ZipFile

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

import stable

PREFIX = b"Kuu OTA preflight v1\n"
MIN_PRIVATE = 2026123001


def certificate(image):
    props = stable.image_file(image, "/system/build.prop").splitlines()
    stable.require([p for p in props if p.startswith(b"ro.system.build.tags=")] ==
                   [b"ro.system.build.tags=release-keys"], "Expected release keys")
    data = stable.image_file(image, "/system/etc/security/otacerts.zip")
    with ZipFile(BytesIO(data)) as z:
        stable.require(z.namelist() == ["releasekey.x509.pem"], "Unexpected OTA trust store")
        return x509.load_pem_x509_certificate(z.read("releasekey.x509.pem"))


def encode(source, doc, key):
    stable.require(isinstance(key, rsa.RSAPrivateKey) and key.key_size == 4096,
                   "Expected a Kuu RSA-4096 key")
    stable.require(MIN_PRIVATE <= source < doc["build"], "Expected a newer private target")
    body = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
    stable.require(len(body) <= 32768, "Feed too large")
    packet = PREFIX + struct.pack(">Q", source) + body
    return packet + key.sign(packet, padding.PKCS1v15(), hashes.SHA256())


def prepare(source, target, archive, notes, keys):
    # Use the same exact image and archive validation as a stable download preview.
    current, _, boot = stable.metadata(source, allow_early_source=True)
    doc = stable.preview(target, archive, notes)
    stable.require(doc["variants"][0]["boot_sha256"] == boot, "Different boot image")
    trusted = certificate(source)
    stable.require(trusted == certificate(target) ==
                   x509.load_pem_x509_certificate((keys / "releasekey.x509.pem").read_bytes()),
                   "Mismatched OTA identity")
    key = serialization.load_der_private_key((keys / "releasekey.pk8").read_bytes(), password=None)
    stable.require(key.public_key() == trusted.public_key(), "Mismatched signing key")
    return encode(current, doc, key)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for arg in ("source", "image", "archive", "notes", "output"):
        parser.add_argument("--" + arg, type=Path, required=True)
    args = parser.parse_args()
    if not os.getenv("KUU_SIGNING_DIR"):
        parser.error("Set KUU_SIGNING_DIR in the local shell")
    try:
        packet = prepare(args.source, args.image, args.archive, args.notes.read_text(),
                         Path(os.environ["KUU_SIGNING_DIR"]))
        with args.output.open("xb") as dest:
            dest.write(packet)
    except OSError as error:
        parser.error(error.strerror or "Unable to read input or create output")
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
