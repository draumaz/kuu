#!/usr/bin/env python3
"""Render pinned sources into the temporary Duo git-am queue."""
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
USB = "services/usb/java/com/android/server/usb"
CLASSIFIER = "app/src/main/java/xyz/draumaz/hingeveil/PostureClassifier.java"


def git(repo, *args):
    return subprocess.check_output(["git", "-C", repo, *args])


def pinned(name):
    repo = HERE / name
    rev = git(HERE, "rev-parse", ":components/" + name).decode().strip()
    if not (repo / ".git").exists() or git(repo, "rev-parse", "HEAD").decode().strip() != rev:
        sys.exit(f"Missing or stale {name}. Run git submodule update --init from Kuu.")
    if git(repo, "status", "--porcelain", "--untracked-files=no"):
        sys.exit(f"Commit or set aside edits to {name} before preparing Kuu.")
    return repo, rev


def render(queue, project, filename, source, paths, adaptation, hooks=b""):
    repo, rev = source
    with TemporaryDirectory(dir=queue.parent) as tmp:
        # Read blobs from the pin. Never copy untracked files or execute submodule scripts.
        git(tmp, "init", "-q")
        for prefix, target in paths.items():
            for row in git(repo, "ls-tree", "-rz", rev, "--", prefix).split(b"\0"):
                if not row:
                    continue
                meta, path = row.split(b"\t", 1)
                mode, kind, oid = meta.split()
                if mode != b"100644" or kind != b"blob":
                    sys.exit(f"Unexpected component entry {path!r}")
                out = Path(tmp, target, Path(path.decode()).relative_to(prefix))
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(git(repo, "cat-file", "blob", oid.decode()))
        git(tmp, "apply", "--whitespace=error", HERE / adaptation)
        git(tmp, "add", "-f", ".")
        diff = git(tmp, "diff", "--cached", "--binary", "--no-ext-diff", "--no-textconv")
    header = git(repo, "log", "-1", "--format=From: %an <%ae>%nDate: %aD", rev)
    mail = header + f"Subject: [PATCH] Import {filename[5:]} from {repo.name} at {rev[:12]}\n\n---\n".encode()
    with (queue / project / (filename + ".patch")).open("xb") as f:
        f.write(mail + diff + hooks)


def prepare(queue):
    host = pinned("kuu-hostimage")
    hinge = pinned("hingeveil")
    render(queue, "device_phh_treble", "0074-hostimage", host, {
        "app": "hostimage",
        "devices/duo/kuu-usb.rc": "hostimage/kuu-usb.rc",
        "devices/duo/policy": "hostimage/policy",
    }, "app.diff")
    render(queue, "packages_thain_services_PostureProcessor", "0011-classifier", hinge, {
        CLASSIFIER: "src/main/java/com/thain/duo/veil/PostureClassifier.java",
    }, "classifier.diff")

    # Keep the ROM's literal hardware checks and original Duo ConfigFS paths.
    repo, rev = host
    hooks = git(repo, "show", rev + ":framework/android-17.patch")
    for key, value in [(b"DEVICE", b"duo"), (b"VENDOR_DEVICE", b"duo"), (b"HARDWARE", b"surfaceduo")]:
        guard = b"KuuImageProfile." + key
        if hooks.count(guard) != 1:
            sys.exit("Review the Host Image hardware checks before updating the pin.")
        hooks = hooks.replace(guard, b'"' + value + b'"')
    files = git(repo, "ls-tree", "--name-only", rev, "framework/").decode().splitlines()
    java = {p: USB + "/" + Path(p).name for p in files if p.endswith(".java")}
    render(queue, "platform_frameworks_base", "0090-hostimage", host, java, "usb.diff", hooks)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
