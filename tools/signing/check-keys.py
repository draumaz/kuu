#!/usr/bin/env python3
"""Check private/public pairs before exposing the key directory to a build."""
import os
import subprocess
import sys
from pathlib import Path


def public(*cmd):
    return subprocess.check_output(["openssl", *cmd])


def check(condition, message):
    if not condition:
        sys.exit(message)


directory, tree = (Path(p).resolve(strict=True) for p in sys.argv[1:])
os.chdir(directory)
ids = set()
for cert in Path(".").glob("*.x509.pem"):
    name = cert.name.removesuffix(".x509.pem")
    key = public("pkey", "-inform", "DER", "-in", name + ".pk8", "-pubout")
    check(key == public("x509", "-in", cert, "-pubkey", "-noout"), name)
    if name != "testkey":  # SELinux alias of releasekey
        check(key not in ids, "Duplicate key: " + name)
        ids.add(key)
for name in Path(__file__).with_name("apex-keys.txt").read_text().splitlines():
    path = name + ".pem"
    key = public("pkey", "-in", path, "-pubout")
    check(key not in ids, "Duplicate APEX key: " + name)
    ids.add(key)
    expected = subprocess.check_output([sys.executable, tree / "external/avb/avbtool.py",
                                        "extract_public_key", "--key", path, "--output", "/dev/stdout"])
    for ext in (".avbpubkey", ".pubkey"):
        check(Path(name + ext).read_bytes() == expected, name + ext)
avb = public("pkey", "-in", "avb-system.pem", "-pubout")
check(avb not in ids and avb == Path("avb-system.pub.pem").read_bytes(), "AVB key")
for path in (tree / "build/make/target/product/security").glob("*.x509.pem"):
    check(public("x509", "-in", path, "-pubkey", "-noout") not in ids, path.name)
print(f"Checked {len(ids)+1} independent key pairs")
