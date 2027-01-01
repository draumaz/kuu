"""Source-only checks for the paired Kuu test app and USB controller."""
from pathlib import Path
from xml.etree import ElementTree
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
TREE = ROOT.parent / "aosp"
DEVICE = TREE / "device/phh/treble"
APP = DEVICE / "hostimage"
USB = TREE / "frameworks/base/services/usb/java/com/android/server/usb"
A = "{http://schemas.android.com/apk/res/android}"


class SourceChecks(unittest.TestCase):
    def test_app(self):
        manifest = ElementTree.parse(APP / "AndroidManifest.xml").getroot()
        app = manifest.find("application")
        self.assertEqual(app.get(A + "allowBackup"), "false")
        self.assertEqual([p.get(A + "name") for p in manifest.findall("uses-permission")],
                         ["android.permission.HIDE_OVERLAY_WINDOWS"])
        self.assertEqual({a.get(A + "name"): a.get(A + "exported")
                          for a in app.findall("activity")},
                         {".MainActivity": "true", ".PickActivity": "false"})
        self.assertIn('APP = "' + manifest.get("package") + '"', (USB / "KuuUsbImage.java").read_text())
        strings = {s.get("name") for s in ElementTree.parse(APP / "res/values/strings.xml").getroot()}
        for file in (APP / "src").glob("*.kt"):
            self.assertFalse(set(re.findall(r"(?<!android\.)R.string.(\w+)", file.read_text())) - strings)

    def test_gate(self):
        make = (DEVICE / "aosp.mk").read_text()
        self.assertEqual(make, (ROOT / "build/aosp.mk").read_text())
        gate = make.split("ifeq ($(KUU_USB_IMAGE_TEST),true)", 1)[-1].split("endif", 1)[0]
        for needle in ["ro.system.kuu.usb_image=true", "KuuHostImage", "hostimage/policy",
                       "hostimage/kuu-usb.rc"]:
            self.assertIn(needle, gate)
            self.assertEqual(make.count(needle), 1)

    def test_usb_data_connection(self):
        # The Duo can enumerate while both USB power indicators remain false.
        manager = (USB / "UsbDeviceManager.java").read_text()
        self.assertIn("boolean imageCable() { return mConnected; }", manager)

    def test_usb_queue_isolation(self):
        service = (USB / "KuuUsbImage.java").read_text()
        # UsbHandler removes messages numbered zero during gadget rebinding.
        # Handler.post uses that same number for Runnable callbacks.
        self.assertIn("handler = new Handler(h.getLooper());", service)
        self.assertIn("handler.postDelayed(poll,", service)

    def test_screen_off(self):
        service = (USB / "KuuUsbImage.java").read_text()
        self.assertIn("PowerManager.class).isInteractive()", service)
        self.assertIn("!keyguard.isKeyguardLocked()", service)
        self.assertIn("!keyguard.isDeviceLocked()", service)
        self.assertIn("IntentFilter(Intent.ACTION_SCREEN_OFF)", service)

    def test_consent(self):
        picker = (APP / "src/PickActivity.kt").read_text()
        for guard in ('setPackage("com.android.documentsui")', 'FLAG_SECURE',
                      'filterTouchesWhenObscured = true', 'setHideOverlayWindows(true)',
                      'uri.authority != "com.android.externalstorage.documents"',
                      'if (!hasWindowFocus()', 'label.none', 'require(input.read() == -1)'):
            self.assertIn(guard, picker)
        authorities = {"com.android.externalstorage.documents",
                       "com.android.providers.downloads.documents"}
        self.assertEqual(set(re.findall(r'uri.authority != "([^"]+)"', picker)), authorities)
        manifest = ElementTree.parse(APP / "AndroidManifest.xml")
        self.assertEqual({p.get("{http://schemas.android.com/apk/res/android}authorities")
                          for p in manifest.findall("queries/provider")}, authorities)
        service = (USB / "KuuUsbImage.java").read_text()
        for guard in ('getSentFromUid() != appUid()', '!app.isUpdatedSystemApp()',
                      'getCallingUid() != uid', 'data.enforceNoDataAvail()',
                      '!tx.accepts(generation, id)', 'uid != appUid()', '&& appUid() >= 0',
                      'FLAG_IMMUTABLE', 'initialConfig.equals(gadget.config())'):
            self.assertIn(guard, service)
        shell = (USB / "UsbService.java").read_text().split('!"kuu-image".equals(args[0])')[1]
        for gate in ('Binder.getCallingUid() != android.os.Process.SHELL_UID',
                     'android.Manifest.permission.MANAGE_USB'):
            self.assertLess(shell.index(gate), shell.index('Binder.clearCallingIdentity()'))

    def test_scope(self):
        policy = (APP / "policy/kuu_image.te").read_text()
        self.assertNotRegex(policy, r"(?m)^\s*(permissive|allow\s+shell\b)")
        self.assertIn("allow kernel kuu_image_data:file read;", policy)
        self.assertEqual([line for line in policy.splitlines() if " configfs:" in line and not line.startswith("neverallow ")], [
            "allow system_server configfs:file read;",
            "allow system_server configfs:lnk_file read;",
        ])
        self.assertFalse((APP / "policy/genfs_contexts").exists())
        gadget = (USB / "KuuImageGadget.java").read_text()
        self.assertEqual(set(re.findall(r'write\("(\w+)"', gadget)), {"file", "ro", "removable", "cdrom"})
        self.assertIn('write("file", PATH)', gadget)
        self.assertIn('write("file", "")', gadget)
        self.assertNotIn("persist.", gadget)
        init = (APP / "kuu-usb.rc").read_text()
        links = [line.strip() for line in init.splitlines() if line.endswith("/configs/b.1")]
        self.assertEqual(links, [op + " /config/usb_gadget/g1/configs/b.1" for op in
                                 ("chmod 0700", "chown root system", "chmod 0710")])
        self.assertNotIn("recursive", init)
        self.assertNotIn("shell", "\n".join(line for line in init.splitlines() if line.startswith("    ")))
        self.assertIn("chmod 0710 /config/usb_gadget/g1\n", init)
        self.assertIn("KuuImageGuard.allowedNode(path, write)", gadget)
        self.assertIn("KuuImageGuard.safeNode(path, st.st_uid, st.st_gid, st.st_mode)", gadget)
        self.assertIn("KuuImageGuard.allowedStore(attr, value, PATH)", gadget)
        self.assertEqual(gadget.count('if (link("f" + i) != null) return blocked("extra function");'), 2)
        self.assertEqual(gadget.count("i <= 9; i++"), 2)
        guard = (USB / "KuuImageGuard.java").read_text()
        for attr in ["file", "ro", "removable", "cdrom"]:
            self.assertIn("lun.0/" + attr, init)
            self.assertIn('(LUN + "' + attr + '").equals(path)', guard)
        self.assertIn("OsConstants.O_NOFOLLOW", gadget)
        self.assertIn("SELinux.getFileContext(fd)", gadget)
        self.assertNotIn("kuu_image_lun", gadget)


if __name__ == "__main__":
    unittest.main()
