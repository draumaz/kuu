#!/usr/bin/env python3
"""Compile the Duo USB host policy with simulated CC, power and IIO inputs."""

import argparse
from pathlib import Path
import subprocess
import tempfile


def extract(source, start, end="\n}"):
    first = source.index(start)
    return source[first:source.index(end, first) + len(end)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kernel", type=Path, help="Surface Duo 5.4 kernel checkout")
    kernel = parser.parse_args().kernel
    qcom = kernel / "drivers/power/supply/qcom"
    regs = (qcom / "smb5-reg.h").read_text()
    header = (kernel / "include/linux/qti_power_supply.h").read_text()
    policy = (kernel / "drivers/usb/pd/policy_engine.c").read_text()
    registers = [
        regs[regs.index("#define TYPE_C_SRC_STATUS_REG"):regs.index("#define LEGACY_CABLE_STATUS_REG")],
        extract(header, "enum power_supply_typec_mode {", "\n};"),
        extract(policy, "enum iio_psy_property {", "\n};"),
    ]
    functions = [extract((qcom / "qpnp-smb5.c").read_text(), "int smb5_duo_sink_cc(")]
    for signature in (
        "static bool duo_missing_mode(",
        "static int duo_attached_cc(",
        "int usbpd_get_psy_iio_property(struct usbpd *pd,",
        "static int usbpd_process_typec_mode(",
        "static int enable_vbus(struct usbpd *pd)",
        "static void handle_state_unknown(struct usbpd *pd,",
    ):
        functions.append(extract(policy, signature))
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "registers.h").write_text("\n".join(registers))
        (work / "policy.h").write_text("\n".join(functions))
        binary = work / "attach"
        subprocess.run(["cc", "-Wall", "-Werror", "-I", work,
                        Path(__file__).with_name("attach.c"), "-o", binary], check=True)
        subprocess.run([binary], check=True)


if __name__ == "__main__":
    main()
