#!/usr/bin/env python3
"""Run the patched Duo startup code on Linux without connecting a phone."""

import argparse
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent


def excerpt(source, start, end):
    pos = source.index(start)
    return source[pos:source.index(end, pos)]


def trigger(lines, command):
    # These two vndk.rc commands each have their own single-line trigger.
    matches = [i for i, line in enumerate(lines) if line.strip() == command]
    if len(matches) != 1 or not lines[matches[0] - 1].startswith("on "):
        raise ValueError(f"Check the trigger for {command}")
    terms = lines[matches[0] - 1][3:].split(" && ")
    event = "" if terms[0].startswith("property:") else terms.pop(0)
    props = {}
    for term in terms:
        key, value = term.removeprefix("property:").split("=", 1)
        if not term.startswith("property:") or not key or key in props:
            raise ValueError(term)
        props[key] = value
    pairs = ", ".join("{" + json.dumps(k) + ", " + json.dumps(v) + "}"
                      for k, v in props.items())
    return "{" + json.dumps(event) + ", {" + pairs + "}}"


def android_sources(aosp, out):
    source = (aosp / "system/core/init/action.cpp").read_text()
    rc = (aosp / "device/phh/treble/vndk.rc").read_text().splitlines()
    guard = excerpt(source, "static bool MissingDuoTest(", "#endif")
    launch = excerpt(source, "void Action::ExecuteCommand(", "command.InvokeFunc(")
    if "if (SkipDuoFactoryAction(" not in launch or "return;" not in launch:
        raise ValueError("Check the factory guard before command execution")
    (out / "factory.inc").write_text(guard)
    predicate = excerpt(source, "bool Action::CheckPropertyTriggers(",
                        "bool Action::CheckEvent(const BuiltinAction")
    mark = trigger(rc, "setprop ro.system.kuu.density_ready 1")
    restart = trigger(rc, "restart surfaceflinger")
    (out / "triggers.inc").write_text(
        predicate + f"const Action mark{mark};\nconst Action restart{restart};\n")


def kernel_sources(kernel, out):
    surface = kernel / "drivers/firmware/surface"
    header = (kernel / "include/linux/soc/surface/surface_utils.h").read_text()
    reader = (surface / "xbl_hlos_hob.c").read_text()
    mcfg = (surface / "mcfg_check.c").read_text()
    if not re.search(r"#define\s+MAX_VERSION_LEN\s+16\b", header) or \
            "TouchFWVersion[MAX_VERSION_LEN]" not in header:
        raise ValueError("Review the firmware field layout")
    if "DEVICE_ATTR_RO(version_status)" not in mcfg or "&dev_attr_version_status.attr" not in mcfg:
        raise ValueError("Expected a read-only version_status node")
    before_sysfs = mcfg[:mcfg.index("rc = initialize_sysfs_nodes")]
    publish = excerpt(before_sysfs, "rc = surface_get_touch_fw_version", "// Print to dmesg")
    array = excerpt(mcfg, "static char touch_fw_version[", ";")
    function = excerpt(reader, "int surface_get_touch_fw_version(", "uint16_t get_sproduct_id")
    (out / "firmware.inc").write_text(
        function + array + ";\nstatic void publish(void) { int rc;\n" + publish + "}\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aosp", type=Path, default=HERE.parents[2] / "aosp")
    parser.add_argument("--kernel", type=Path, help="Also test a matching Duo kernel checkout")
    parser.add_argument("--sanitize", action="store_true", help="Enable ASan and UBSan")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="kuu-startup-") as work:
        out = Path(work)
        flags = ["-Wall", "-Wextra", "-Werror", "-O1", "-I", work]
        if args.sanitize:
            flags += ["-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=all"]

        def run(compiler, standard, filename):
            exe = out / Path(filename).stem
            subprocess.run([compiler, standard, *flags, HERE / filename, "-o", exe], check=True)
            subprocess.run([exe], check=True, cwd=work)

        android_sources(args.aosp, out)
        run("c++", "-std=c++17", "init.cpp")
        if args.kernel:
            kernel_sources(args.kernel, out)
            run("cc", "-std=c11", "touch.c")


if __name__ == "__main__":
    main()
