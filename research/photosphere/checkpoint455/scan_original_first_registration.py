#!/usr/bin/env python3
"""Photo Sphere 455: exact-original ARM64 Ceres AddResidualBlock entry inventory.

Read-only static scan. It does not execute any registration or infer that
all native branches have been observed. Only original GCam 8.8.225 SHA-pinned
liblightcycle.so is accepted.
"""
import argparse
import hashlib
import json
from pathlib import Path

from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
from elftools.elf.elffile import ELFFile

ELF_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS = {
    "original_solver_first_point_bl": (0x128db4, 0x128e0c),
    "original_problem_forwarder": (0x133ba0, 0x133ba8),
    "original_ceres_add_entry": (0x134720, 0x134880),
    "original_first_parameter_lookup": (0x133bd0, 0x133e30),
    "original_registration_after_parameters": (0x134880, 0x134964),
}
SOURCE_PINS = {
    0x128e04: ("bl", "#0x133ba0"),
    0x133ba0: ("ldr", "x0, [x0]"),
    0x133ba4: ("b", "#0x134720"),
    0x13473c: ("cbz", "x1, #0x134c50"),
    0x134760: ("b.ne", "#0x134c70"),
    0x134854: ("bl", "#0x133bd0"),
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("elf", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    raw = args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ELF_SHA256, "original ARM64 SHA mismatch"
    with args.elf.open("rb") as source:
        elf = ELFFile(source)
        assert elf["e_machine"] == "EM_AARCH64"
        segments = [p for p in elf.iter_segments() if p["p_type"] == "PT_LOAD"]
        for lo, hi in WINDOWS.values():
            assert any(p["p_offset"] <= lo and hi <= p["p_offset"] + p["p_filesz"]
                       and p["p_vaddr"] == p["p_offset"] for p in segments), hex(lo)
    cs = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    decoded = {}
    by_pc = {}
    for name, (lo, hi) in WINDOWS.items():
        instructions = list(cs.disasm(raw[lo:hi], lo))
        assert len(instructions) == (hi - lo) // 4, ("decode gap", name)
        decoded[name] = [
            {"pc":hex(i.address), "mnemonic":i.mnemonic,
             "operands":i.op_str, "opcode_le_hex":raw[i.address:i.address+4].hex()}
            for i in instructions
        ]
        by_pc.update({i.address:(i.mnemonic,i.op_str) for i in instructions})
    for pc, mnemonic_and_args in SOURCE_PINS.items():
        assert by_pc[pc] == mnemonic_and_args, (hex(pc), by_pc[pc])
    entry = decoded["original_ceres_add_entry"]
    transfers = [
        row for row in entry if row["mnemonic"] in (
            "bl", "b", "blr", "br", "cbz", "cbnz", "tbz", "tbnz", "ret")
            or row["mnemonic"].startswith("b.")
    ]
    result = {
        "checkpoint": 455,
        "original_elf_sha256": ELF_SHA256,
        "original_binary_static_opcode_pins_verified": True,
        "source_original_first_add_residual_executed": False,
        "original_abi_entry": {
            "caller": "0x128e04",
            "forwarding_thunk":"0x133ba0",
            "implementation":"0x134720",
            "first_parameter_lookup_call":"0x134854",
            "first_parameter_lookup_target":"0x133bd0",
        },
        "decoded_source_windows": decoded,
        "registration_entry_transfers": transfers,
    }
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n",
                               encoding="utf-8")
    print("CHECKPOINT455_ORIGINAL_REGISTRATION_STATIC=" + json.dumps({
        "checkpoint":455,"verified":True,"entry_transfers":transfers,
        "registration_executed":False}, separators=(",",":")))


if __name__ == "__main__":
    main()
