"""Offline release preview tests. Never touch a device or publish fixtures."""
from hashlib import sha256
import json
import lzma
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import stable


class StableFeedTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.image = self.root / "aosp-arm64-ab-gapps-17.0-20261227.img"
        self.image.write_bytes(b"test" * 2048)
        self.archive = self.image.with_suffix(".img.xz")
        self.compress(self.image.read_bytes())
        self.boot = b"fixture boot"
        self.boot_hash = sha256(self.boot).hexdigest()
        prebuilt = self.root / "prebuilts/boot/5.4/boot.img"
        prebuilt.parent.mkdir(parents=True)
        prebuilt.write_bytes(self.boot)
        self.previous = self.root / "config/ota.json"
        self.previous.parent.mkdir()
        self.previous.write_text(json.dumps(dict(schema=1, channel="stable", product="duo",
                                                  android=17, build=0, version="")))
        self.props = (
            "ro.system.ota.json_url=" + stable.URL + "\n"
            "ro.system.kuu.build=2026122701\n"
            "ro.system.kuu.channel=stable\n"
            "ro.system.kuu.variant=treble_arm64_bgN\n"
            "ro.system.build.version.sdk=37\n"
            "ro.system.build.type=user\n"
            "ro.system.build.date.utc=1798416000\n"
        )
        self.files = {"/system/build.prop": self.props.encode(),
                      "/system/etc/duo/boot.img": self.boot,
                      "/system/etc/duo/boot.sha256": (self.boot_hash + " *boot.img\n").encode()}
        for stub in (patch.object(stable, "ROOT", self.root),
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

    def test_exact_release(self):
        doc = self.preview()
        self.assertEqual(doc["delivery"], ["download"])
        self.assertEqual(doc["build"], 2026122701)
        self.assertEqual(doc["version"], "v2026.12.27")
        asset, = doc["variants"]
        self.assertEqual(asset["boot_sha256"], self.boot_hash)
        self.assertEqual(asset["sha256"], sha256(self.image.read_bytes()).hexdigest())
        self.assertEqual(asset["image_size"], 8192)
        self.assertEqual(asset["size"], self.archive.stat().st_size)
        self.assertEqual(asset["url"], f"{stable.RELEASES}/v2026.12.27/{self.archive.name}")

    def test_repeated_or_older_build(self):
        doc = self.preview()
        for build, tag in [(2026122701, ""), (2026122702, ""), (1, doc["version"])]:
            self.previous.write_text(json.dumps(dict(doc, build=build, version=tag)))
            with self.assertRaises(ValueError):
                self.preview()

    def test_wrong_properties(self):
        for value in ["stable", "bgN", "=37", "=user", "2026122701", stable.URL]:
            self.files["/system/build.prop"] = self.props.replace(value, "wrong").encode()
            with self.assertRaises(ValueError):
                self.preview()

    def test_ambiguous_previous_feed(self):
        initial = self.previous.read_text()
        for broken in (initial.replace('"build": 0', '"build": 2026122702, "build": 0'),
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
