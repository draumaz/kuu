"""Run with python3 -m unittest discover -s tools/startup from Kuu."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from observe_boot import devices


class BootTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_usb(self):
        usb = self.root / "1-2"
        usb.mkdir()
        for name, value in dict(serial="test", idVendor="045e", idProduct="0c26",
                                devnum="17").items():
            (usb / name).write_text(value + "\n")
        self.assertEqual(devices(self.root, "other"), "absent")
        self.assertEqual(devices(self.root, "test"), "1-2 045e:0c26 dev=17")
        (usb / "devnum").unlink()
        self.assertEqual(devices(self.root, "test"), "absent")

    def test_records(self):
        tree = Path(__file__).resolve().parents[3] / "aosp/device/phh/treble"
        script = (tree / "kuu-boot-progress.sh").read_text()
        # All writes go to a temporary directory, even if run as root.
        script = script.replace("/metadata", "./metadata").replace("/proc/", "./proc/")
        path = self.root / "progress"
        path.write_text('getprop() { echo "$MODEL"; }\nlog() { echo "$@"; }\n' + script)
        (self.root / "metadata").mkdir()
        uuid = self.root / "proc/sys/kernel/random/boot_id"
        uuid.parent.mkdir(parents=True)
        mounts = self.root / "proc/mounts"
        mounts.write_text("disk ./metadata ext4 rw 0 0\n")
        (self.root / "proc/uptime").write_text("7.90 3.20\n")
        record = self.root / "metadata/kuu_boot_progress"

        def run(stage, boot="abcd1234", model="surfaceduo"):
            uuid.write_text(boot + "-1234\n")
            return subprocess.check_output(
                ["sh", "progress", stage], cwd=self.root, text=True, timeout=3,
                env=dict(os.environ, MODEL=model, PATH=".:/usr/bin:/bin"))

        run("post-fs", model="surfaceduo2")
        run("invalid")
        self.assertFalse(record.exists())
        run("post-fs")
        self.assertEqual(record.stat().st_mode & 0o777, 0o600)
        run("early-boot")
        run("post-fs")
        self.assertIn("previous abcd1234 early-boot 7", run("post-fs", "11111111"))
        run("complete", "11111111")
        run("early-boot", "11111111")
        expected = "11111111 complete 7\nabcd1234 early-boot 7\n"
        self.assertEqual(record.read_text(), expected)
        tmp = record.with_suffix(".new")
        tmp.symlink_to(record)
        run("post-fs")
        tmp.unlink()
        dd = self.root / "dd"
        dd.write_text("#!/bin/sh\nexit 1\n")
        dd.chmod(0o700)
        self.assertIn("checkpoint unavailable", run("post-fs"))
        dd.unlink()
        mounts.write_text("")
        run("post-fs")
        self.assertEqual(record.read_text(), expected)
