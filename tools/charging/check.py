#!/usr/bin/env python3
"""Build a host test from the Duo kernel's USB current and APSD handlers."""

import argparse
from pathlib import Path
import subprocess
import tempfile


def extract(text, start, end):
    begin = text.index(start)
    return text[begin:text.index(end, begin)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kernel", type=Path, help="Surface Duo 5.4 kernel checkout")
    parser.add_argument("--baseline", action="store_true",
                        help="expect the stale 2 mA vote in an unpatched checkout")
    args = parser.parse_args()
    qcom = args.kernel / "drivers/power/supply/qcom"
    source = (qcom / "smb5-lib.c").read_text()
    header = (qcom / "smb5-lib.h").read_text()
    parts = [
        extract(header, "#define SDP_100_MA", "#ifdef CONFIG_MACH_XIAOMI_SM8150"),
        extract(source, "#define typec_rp_med_high", "\n\n"),
        extract(source, "static const struct apsd_result *smblib_update_usb_type(",
                "static int smblib_notifier_call("),
        extract(source, "static int get_rp_based_dcp_current(", "\n#endif"),
        extract(source, "#ifdef CONFIG_MACH_XIAOMI_SM8150\n#define FLOAT_CHARGER_UA",
                "#ifdef CONFIG_MACH_XIAOMI_SM8150\nint smblib_get_prop_type_recheck("),
        extract(source, "static bool smblib_apply_typec_rp_icl(",
                "irqreturn_t smb5_usb_source_change_irq_handler("),
    ]
    fixture = Path(__file__).with_name("attach.c")
    with tempfile.TemporaryDirectory() as directory:
        out = Path(directory)
        (out / "handlers.h").write_text("\n".join(parts))
        for enabled in (0, 1):
            subprocess.run([
                "cc", "-std=c11", "-Wall", "-Werror", "-g",
                "-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                "-I", out, f"-DCONFIG_SURFACE_FIRMWARE={enabled}",
                f"-DBASELINE={int(args.baseline)}", fixture, "-o", out / "check",
            ], check=True)
            subprocess.run([out / "check"], check=True, cwd=out)


if __name__ == "__main__":
    main()
