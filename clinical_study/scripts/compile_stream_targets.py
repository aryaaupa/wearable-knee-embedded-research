"""Compile/link streaming harness for two ARM CPUs; no board execution."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
EMBEDDED = ROOT / "clinical_study/embedded"


def run(toolchain):
    prefix = toolchain.resolve() / "bin/arm-none-eabi-"
    gcc = str(prefix) + "gcc"
    reports = []
    for cpu in ("cortex-m0plus", "cortex-m4"):
        build = ROOT / "build/stream-targets" / cpu
        build.mkdir(parents=True, exist_ok=True)
        flags = ["-std=c11", "-Os", "-mthumb", "-mcpu=" + cpu, "-mfloat-abi=soft",
                 "-ffreestanding", "-fno-builtin", "-fstack-usage",
                 "-ffunction-sections", "-fdata-sections", "-Wall", "-Wextra", "-Werror"]
        objects = []
        for name in ("knee_affine", "knee_stream", "stream_harness"):
            obj = build / (name + ".o")
            subprocess.run([gcc, *flags, "-c", str(EMBEDDED / (name + ".c")),
                            "-o", str(obj)], check=True)
            objects.append(str(obj))
        elf = build / "stream.elf"
        subprocess.run([gcc, "-mthumb", "-mcpu=" + cpu, "-mfloat-abi=soft",
                        "-nostdlib", "-Wl,--gc-sections",
                        "-T" + str(ROOT / "firmware/linker.ld"), *objects,
                        "-lgcc", "-o", str(elf)], check=True)
        unresolved = subprocess.check_output([str(prefix) + "nm", "-u", str(elf)], text=True)
        if unresolved.strip():
            raise RuntimeError("Unresolved symbols: " + unresolved)
        size = subprocess.check_output([str(prefix) + "size", str(elf)], text=True)
        text, data, bss, *_ = size.splitlines()[-1].split()
        frames = {}
        for su in sorted(build.glob("*.su")):
            for line in su.read_text().splitlines():
                function, byte_count, kind = line.split("\t")
                frames[function.rsplit(":", 1)[-1]] = {
                    "bytes": int(byte_count), "kind": kind}
        report = {"cpu": cpu, "float_abi": "soft", "text_bytes": int(text),
                  "data_bytes": int(data), "bss_bytes": int(bss),
                  "application_stack_frames": frames,
                  "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest(),
                  "evidence_class": "compiler-only synthetic harness",
                  "physical_execution": False}
        (build / "report.json").write_text(json.dumps(report, indent=2) + "\n")
        reports.append(report)
    print(json.dumps(reports, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--toolchain", required=True, type=Path)
    run(parser.parse_args().toolchain)
