"""Offline interoperability fixtures. Private keys stay ephemeral in memory."""
import datetime as dt
import hashlib
import lzma
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa

import preflight


def identity():
    key = rsa.generate_private_key(65537, 4096)
    name = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "Kuu test fixture")])
    now = dt.datetime.now(dt.timezone.utc)
    cert = (x509.CertificateBuilder().issuer_name(name).subject_name(name)
            .public_key(key.public_key()).serial_number(1).not_valid_before(now)
            .not_valid_after(now + dt.timedelta(days=1)).sign(key, hashes.SHA256()))
    return key, cert.public_bytes(serialization.Encoding.PEM)


def fixtures(root):
    key, pem = identity()
    with ZipFile(root / "trust.zip", "x") as z:
        z.writestr("releasekey.x509.pem", pem)
    with ZipFile(root / "wrong.zip", "x") as z:
        z.writestr("releasekey.x509.pem", identity()[1])
    item = dict(name="treble_arm64_bgN", size=1000, image_size=4575289344,
                url=preflight.stable.RELEASES + "/v2026.12.30/aosp-arm64-ab-gapps-17.0-20261230.img.xz",
                boot_sha256="a" * 64, sha256="b" * 64, xz_sha256="c" * 64)
    doc = dict(schema=1, product="duo", android=17, channel=preflight.stable.CHANNEL, build=2026123002,
               version="v2026.12.30", notes="Private compatibility fixture", date=1798675200,
               min_client=1, delivery=["download"], variants=[item])
    (root / "valid.bin").write_bytes(preflight.encode(2026123001, doc, key))
    raw = b"offline trial 01" * 512
    archive = lzma.compress(raw, preset=0)
    item.update(size=len(archive), image_size=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                xz_sha256=hashlib.sha256(archive).hexdigest())
    (root / "test.img.xz").write_bytes(archive)
    (root / "small.bin").write_bytes(preflight.encode(2026123001, doc, key))
    item["sha256"] = "d" * 64
    (root / "wrong-raw.bin").write_bytes(preflight.encode(2026123001, doc, key))
    doc["product"] = "other"
    (root / "other.bin").write_bytes(preflight.encode(2026123001, doc, key))
    doc["product"] = "duo"
    doc["build"] = 2026123001
    return key, doc


class PreflightTest(unittest.TestCase):
    def test_source_bound(self):
        with tempfile.TemporaryDirectory() as tmp:
            key, doc = fixtures(Path(tmp))
            for source in (2026122908, 2026123001, 2026123002):
                with self.assertRaises(ValueError):
                    preflight.encode(source, doc, key)


if __name__ == "__main__":
    unittest.main()
