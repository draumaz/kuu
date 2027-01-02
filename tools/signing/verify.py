#!/usr/bin/env python3
"""Check the signed raw GSI itself, independent of the staging tree."""
import hashlib
import re
import os
import ssl
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent


def require(ok, reason):
    if not ok:
        raise SystemExit(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def build_number(props):
    builds = [line.split("=", 1)[1] for line in props if line.startswith("ro.system.kuu.build=")]
    require(len(builds) == 1 and builds[0].isdigit(), "Invalid Kuu build number")
    return int(builds[0])


def check_browser_packages(system, build, roles):
    if build <= 2026123007:
        # Preserve the pinned Chrome stub signer for older recovery images.
        return 705

    roles.pop("product/app/Chrome-Stub/Chrome-Stub.apk")
    apps = system / "product/app"
    for name in ("Chrome", "Chrome-Stub", "Browser2", "DuckDuckGo"):
        require(not (apps / name).exists(), f"Unexpected bundled browser: {name}")
    for name in ("WebViewGoogle", "TrichromeLibrary"):
        for module, ext in ((name, ".apk.gz"), (name + "-Stub", ".apk")):
            path = apps / module / (module + ext)
            require(path.is_file() and path.stat().st_size > 0, f"Missing {module}")
    return 704


def cert(pem):
    return digest(ssl.PEM_cert_to_DER_cert(pem.decode()))


def run(*args, **kw):
    return subprocess.check_output(args, **kw)


def verify(tree, keys, image, work):
    host = tree / "out/host/linux-x86"
    tools = host / "bin"
    avb = tree / "external/avb/avbtool.py"
    java = tree / "prebuilts/jdk/jdk25/linux-x86/bin/java"
    system = work / "system"
    for sums in ("SHA256SUMS", "APEX-SHA256SUMS", "NESTED-SHA256SUMS"):
        run("sha256sum", "-c", "--strict", sums, cwd=keys)
    link = work / "system.img"
    link.symlink_to(image)
    run(sys.executable, avb, "verify_image", "--image", link,
        "--key", keys / "avb-system.pub.pem")
    # debugfs may exit successfully on a missing file. Require every expected role below.
    result = subprocess.run(["debugfs", "-R", "rdump /system .", link], cwd=work,
                            env={**os.environ, "LC_ALL": "C"}, capture_output=True,
                            text=True, check=True)
    # An unprivileged extraction cannot chown files to the device's UIDs.
    # Verify bytes here. Any other extraction diagnostic is unexpected.
    for line in result.stderr.splitlines():
        require(line.startswith(("debugfs ", "rdump: Operation not permitted while changing ownership of ",
                                 "dump_file: Operation not permitted while changing ownership of ")), line)
    props = (system / "build.prop").read_text().splitlines()
    for prop in ("ro.build.tags", "ro.system.build.tags"):
        require([v for v in props if v.startswith(prop + "=")] == [prop + "=release-keys"], prop)
    roles = dict(line.split() for line in (HERE / "apk-roles.txt").read_text().splitlines())
    build = build_number(props)
    expected_apks = check_browser_packages(system, build, roles)
    flags = [v for v in props if v.startswith("ro.system.kuu.usb_image=")]
    enabled = flags == ["ro.system.kuu.usb_image=true"]
    channels = [v.partition("=")[2] for v in props if v.startswith("ro.system.kuu.usb_image_channel=")]
    if build >= 2027010103:
        require(enabled and channels in (["production"], ["experimental"]),
                "Invalid Host Image channel")
    else:
        require(not channels and (not flags or enabled), "Invalid legacy Host Image properties")
    host_image = system / "system_ext/app/KuuHostImage/KuuHostImage.apk"
    require(host_image.is_file() == enabled, "Host Image package and flag disagree")
    require((system / "etc/init/kuu-usb.rc").is_file() == enabled,
            "Host Image init and flag disagree")
    if enabled:
        expected_apks += 1  # Same default release certificate check as other bundled apps.
    expected = {}
    seen = set()

    def add(path, role):
        if re.fullmatch("[0-9a-f]{64}", role):
            expected[path] = role  # Presigned Google APK
        else:
            expected[path] = cert((keys / (role + ".x509.pem")).read_bytes())

    def apk(path, label):
        require(label not in seen, f"Duplicate APK: {label}")
        seen.add(label)
        add(path, roles.get(label, "releasekey"))

    for path in system.rglob("*.apk"):
        apk(path, str(path.relative_to(system)))
    require(system / "etc/security/fsverity/BuildManifest.apk" in expected, "No BuildManifest")
    with ZipFile(system / "etc/security/otacerts.zip") as z:
        require(len(z.namelist()) == 1 and cert(z.read(z.namelist()[0])) ==
                cert((keys / "releasekey.x509.pem").read_bytes()), "Unexpected OTA trust")
    policy = (system / "etc/selinux/plat_mac_permissions.xml").read_text().lower()
    for role in ("platform", "media", "networkstack", "bluetooth", "nfc", "sdk_sandbox"):
        pem = (keys / (role + ".x509.pem")).read_text()
        require(ssl.PEM_cert_to_DER_cert(pem).hex() in policy, f"SELinux missing {role}")

    modules = set()
    for outer in sorted(system.rglob("*.*pex")):
        if outer.suffix not in (".apex", ".capex"):
            continue
        name = outer.stem
        require(name not in modules, "Duplicate APEX " + name)
        modules.add(name)
        if name == "com.android.apex.cts.shim":
            fixture = tree / "system/apex/shim/prebuilts/arm/com.android.apex.cts.shim.v1.apex"
            require(outer.read_bytes() == fixture.read_bytes(), "CTS prebuilt changed")
            continue
        role = re.sub(r"^com\.android\.vndk\.v\d+$", "com.android.vndk", name)
        if name == "com.android.hardware.biometrics.fingerprint.virtual":
            role = "com.android.hardware"
        add(outer, role)
        module = work / name
        module.mkdir()
        original = outer
        if outer.suffix == ".capex":
            with ZipFile(outer) as z:
                original = Path(z.extract("original_apex", module))
                add(original, role)
        with ZipFile(original) as z:
            require(z.read("apex_pubkey") == (keys / (role + ".avbpubkey")).read_bytes(), name)
            payload = z.extract("apex_payload.img", module)
        run(sys.executable, avb, "verify_image", "--image", payload, "--key", keys / (role + ".pem"))
        contents = module / "contents"
        run(tools / "deapexer", "--debugfs_path", tools / "debugfs_static",
            "--fsckerofs_path", tools / "fsck.erofs", "extract", original, contents)
        for app in contents.rglob("*.apk"):
            apk(app, "@" + name + "/" + app.name)
    require(len(seen) == expected_apks, f"Recheck app inventory: {len(seen)}")
    require(len(modules) == 46, "Recheck module inventory")
    require(not roles.keys() - seen, f"Missing signed apps: {roles.keys() - seen}")
    result = run(java, "-XX:ActiveProcessorCount=2", "-Xmx768m", "-cp",
                 host / "framework/apksigner.jar", HERE / "CheckSigners.java",
                 input="".join(f"{path}\n" for path in expected), text=True)
    actual = {}
    for line in result.splitlines():
        signer, path = line.split(" ", 1)
        actual[Path(path)] = signer
    failures = [str(p.relative_to(work)) for p in expected if actual.get(p) != expected[p]]
    require(not failures, f"Wrong signer ({len(failures)}): {failures[:12]}")
    print(f"Verified AVB, OTA, SELinux, {len(seen)} APKs, {len(modules)} modules including CTS fixture")
    print("KUU_SIGNED_OK")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("Usage: verify.py AOSP KEYS SYSTEM_IMG")
    paths = [Path(v).resolve(strict=True) for v in sys.argv[1:]]
    with tempfile.TemporaryDirectory(dir=paths[0] / "out") as temp:
        verify(*paths, Path(temp))
