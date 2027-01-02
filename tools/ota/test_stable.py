"""Offline release preview tests. Never touch a device or publish fixtures."""
from hashlib import sha256
from io import BytesIO
import json
import lzma
import ssl
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import stable


class PublishedFeedTest(unittest.TestCase):
    def test_legacy_feed_is_frozen(self):
        legacy = (stable.ROOT / "config/ota.json").read_bytes()
        # Exact v2026.12.27 manifest, also read by the last public-key client.
        self.assertEqual(sha256(legacy).hexdigest(),
                         "00de06793f98a7305e260ea4a92264c425c27f8e582a21e281c53db57c99e2ae")
        signed = json.loads((stable.ROOT / "config/ota-signed.json").read_text(),
                            object_pairs_hook=stable.unique_fields)
        self.assertEqual(signed["channel"], stable.CHANNEL)
        self.assertNotEqual(signed["channel"], json.loads(legacy)["channel"])
        self.assertTrue(signed["build"] == 0 or signed["build"] >= 2026123004)


class StableFeedTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.image = self.root / "aosp-arm64-ab-gapps-17.0-20261230.img"
        self.image.write_bytes(b"test" * 2048)
        self.archive = self.image.with_suffix(".img.xz")
        self.compress(self.image.read_bytes())
        self.boot = b"fixture boot"
        self.boot_hash = sha256(self.boot).hexdigest()
        prebuilt = self.root / "prebuilts/boot/5.4/boot.img"
        prebuilt.parent.mkdir(parents=True)
        prebuilt.write_bytes(self.boot)
        self.previous = self.root / "config/ota-signed.json"
        self.previous.parent.mkdir()
        self.previous.write_text(json.dumps(dict(schema=1, channel=stable.CHANNEL, product="duo",
                                                 android=17, build=0, version="")))
        self.props = (
            "ro.system.ota.json_url=" + stable.URL + "\n"
            "ro.system.kuu.build=2026123004\n"
            "ro.system.kuu.channel=signed-stable\n"
            "ro.system.kuu.variant=treble_arm64_bgN\n"
            "ro.system.build.version.sdk=37\n"
            "ro.system.build.tags=release-keys\n"
            "ro.system.build.type=user\n"
            "ro.system.build.date.utc=1798416000\n"
        )
        trust = BytesIO()
        with ZipFile(trust, "w") as z:
            z.writestr("releasekey.x509.pem", ssl.DER_cert_to_PEM_cert(b"test identity"))
        self.files = {"/system/etc/security/otacerts.zip": trust.getvalue(),
                      "/system/build.prop": self.props.encode(),
                      "/system/etc/duo/boot.img": self.boot,
                      "/system/etc/duo/boot.sha256": (self.boot_hash + " *boot.img\n").encode()}
        for stub in (patch.object(stable, "ROOT", self.root),
                     patch.object(stable, "CERT_SHA256", sha256(b"test identity").hexdigest()),
                     patch.object(stable, "image_file", lambda image, name: self.files[name])):
            stub.start()
            self.addCleanup(stub.stop)

    def compress(self, data):
        self.archive.write_bytes(lzma.compress(data, preset=0))
        self.sidecar = Path(str(self.archive) + ".sha256")
        self.sidecar.write_text(sha256(self.archive.read_bytes()).hexdigest() +
                                "  " + self.archive.name + "\n")

    def preview(self):
        return stable.preview(self.image, self.archive, "Dual-screen fixes")

    def test_experimental_usb_cannot_publish(self):
        self.files["/system/build.prop"] += b"ro.system.kuu.usb_image=true\n"
        with self.assertRaises(ValueError):
            self.preview()

    def test_production_host_image(self):
        key = "/system/build.prop"
        base = self.files[key].replace(b"2026123004", b"2027010103")
        enabled = b"ro.system.kuu.usb_image=true\n"
        production = b"ro.system.kuu.usb_image_channel=production\n"
        self.files[key] = base + enabled + production
        self.assertEqual(self.preview()["build"], 2027010103)
        for suffix in (b"", enabled, production, enabled * 2 + production,
                       enabled + production * 2, enabled + production.replace(
                           b"production", b"experimental")):
            with self.subTest(suffix=suffix), self.assertRaises(ValueError):
                self.files[key] = base + suffix
                self.preview()

    def test_numeric_release(self):
        for revision in ("2026123004", "2026123005"):
            self.image = self.image.rename(self.root / f"aosp-arm64-ab-gapps-17.0-{revision}.img")
            self.archive = self.image.with_suffix(".img.xz")
            self.compress(self.image.read_bytes())
            if revision.endswith("04"):
                self.assertEqual(self.preview()["version"], "v2026123004")
            else:
                with self.assertRaises(ValueError):
                    self.preview()

    def test_exact_release(self):
        doc = self.preview()
        self.assertEqual(doc["delivery"], ["download"])
        self.assertEqual(doc["build"], 2026123004)
        self.assertEqual(doc["version"], "v2026.12.30")
        asset, = doc["variants"]
        self.assertEqual(asset["boot_sha256"], self.boot_hash)
        self.assertEqual(asset["sha256"], sha256(self.image.read_bytes()).hexdigest())
        self.assertEqual(asset["image_size"], 8192)
        self.assertEqual(asset["size"], self.archive.stat().st_size)
        self.assertEqual(asset["url"], f"{stable.RELEASES}/v2026.12.30/{self.archive.name}")

    def test_separate_channels(self):
        self.assertEqual(self.preview()["channel"], "signed-stable")
        with patch.object(stable, "CERT_SHA256", "0" * 64), self.assertRaises(ValueError):
            self.preview()
        legacy = self.props.replace("ota-signed.json", "ota.json").replace("signed-stable", "stable")
        for props in (legacy, self.props.replace("release-keys", "test-keys"),
                      self.props.replace("signed-stable", "local"),
                      self.props.replace("2026123004", "2026123003")):
            self.files["/system/build.prop"] = props.encode()
            with self.assertRaises(ValueError):
                self.preview()
        self.files["/system/build.prop"] = legacy.replace("2026123004", "2026123003").encode()
        self.assertEqual(stable.metadata(self.image, allow_early_source=True)[0], 2026123003)
        self.files["/system/build.prop"] = self.props.encode()
        self.previous.write_text(self.previous.read_text().replace("signed-stable", "stable"))
        with self.assertRaises(ValueError):
            self.preview()

    def test_repeated_or_older_build(self):
        doc = self.preview()
        for build, tag in [(2026123004, ""), (2026123005, ""), (1, doc["version"])]:
            self.previous.write_text(json.dumps(dict(doc, build=build, version=tag)))
            with self.assertRaises(ValueError):
                self.preview()

    def test_wrong_properties(self):
        for value in ["stable", "bgN", "=37", "=user", "2026123004", stable.URL]:
            self.files["/system/build.prop"] = self.props.replace(value, "wrong").encode()
            with self.assertRaises(ValueError):
                self.preview()

    def test_ambiguous_previous_feed(self):
        initial = self.previous.read_text()
        for broken in (initial.replace('"build": 0', '"build": 2026123005, "build": 0'),
                       initial.replace('"schema": 1', '"schema": true'),
                       initial.replace('"build": 0', '"build": 1')):
            self.previous.write_text(broken)
            with self.assertRaises(ValueError):
                self.preview()

    def test_ambiguous_boot_marker(self):
        marker = "/system/etc/duo/boot.sha256"
        self.files[marker] *= 2
        with self.assertRaises(ValueError):
            self.preview()

    def test_wrong_boot(self):
        self.files["/system/etc/duo/boot.img"] += b"x"
        with self.assertRaises(ValueError):
            self.preview()

    def test_wrong_archive(self):
        self.sidecar.write_text("bad")
        with self.assertRaises(ValueError):
            self.preview()
        for data in [b"x" * 8192, b"x", self.image.read_bytes() + b"extra"]:
            self.compress(data)
            with self.assertRaises(ValueError):
                self.preview()

    def test_notes_and_filenames(self):
        with self.assertRaises(ValueError):
            stable.preview(self.image, self.root / "wrong.img.xz", "Notes")
        for notes in ["", "\u202e", "a" * 2401]:
            with self.assertRaises(ValueError):
                stable.preview(self.image, self.archive, notes)


if __name__ == "__main__":
    unittest.main()
