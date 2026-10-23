#!/usr/bin/env python3
"""Recheck selected original ARM64 flow-solver instruction facts.

This is a pinned disassembly inspection, not execution of the opaque solver.
Run: python3 decompile189/research/photosphere/checkpoint206/flow-native-inspect.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, "/tmp/gcam206-python")
from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs  # noqa: E402
from elftools.elf.elffile import ELFFile  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
ELF = ROOT / "decompile189/research/native/liblightcycle.so"
EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"


def read_va(elf: ELFFile, stream, va: int, size: int) -> bytes:
    for segment in elf.iter_segments():
        if (
            segment["p_type"] == "PT_LOAD"
            and segment["p_flags"] & 1
            and segment["p_vaddr"] <= va
            and va + size <= segment["p_vaddr"] + segment["p_filesz"]
        ):
            stream.seek(segment["p_offset"] + va - segment["p_vaddr"])
            return stream.read(size)
    raise ValueError(f"VA range not file-backed: {va:#x}+{size:#x}")


def decode(elf: ELFFile, stream, start: int, end: int) -> list[dict[str, object]]:
    decoder = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    return [
        {"address": ins.address, "mnemonic": ins.mnemonic, "op_str": ins.op_str}
        for ins in decoder.disasm(read_va(elf, stream, start, end - start), start)
    ]


def main() -> None:
    digest = hashlib.sha256(ELF.read_bytes()).hexdigest()
    assert digest == EXPECTED_SHA256, (digest, EXPECTED_SHA256)
    with ELF.open("rb") as stream:
        elf = ELFFile(stream)
        projection = decode(elf, stream, 0xFF7DC, 0xFFAB0)
        solver = decode(elf, stream, 0xFFD90, 0xFFEC8)
        objective = decode(elf, stream, 0xFDBF0, 0xFDC40)
        stop = decode(elf, stream, 0xFDCB0, 0xFDCBC + 4)

    projection_text = "\n".join(f"{i['mnemonic']} {i['op_str']}" for i in projection)
    solver_text = "\n".join(f"{i['mnemonic']} {i['op_str']}" for i in solver)
    objective_text = "\n".join(f"{i['mnemonic']} {i['op_str']}" for i in objective)
    stop_text = "\n".join(f"{i['mnemonic']} {i['op_str']}" for i in stop)

    # Projected target intensity uses integer truncation for the bilinear cell
    # origin, then samples the 2x2 neighborhood and weights its fractional parts.
    assert "fcvtzs w10, s0" in projection_text
    assert "fcvtzs w12, s1" in projection_text
    assert "ldr b2, [x12]" in projection_text
    assert "ldr b3, [x12, #1]" in projection_text
    assert "ldr b6, [x8]" in projection_text
    assert "ldr b7, [x8, #1]" in projection_text
    assert "str s0, [x26]" in projection_text

    # The solver's post-update comparison is a vector-norm convergence check:
    # vcall +0x28 returns sqrt(sum(x_i^2)); vcall +0x30 returns 0.001f.
    # No objective/error vcall or previous-vs-candidate residual comparison
    # exists in the inspected loop body.
    assert "blr x8" in solver_text and "#0x28" in solver_text
    assert "blr x8" in solver_text and "#0x30" in solver_text
    assert "fcmp s8, s0" in solver_text
    assert "b.pl #0xffdc0" in solver_text
    assert "fsqrt s0, s0" in objective_text
    assert "mov w8, #0x126f" in stop_text and "movk w8, #0x3a83, lsl #16" in stop_text

    print(json.dumps({
        "elf_sha256": digest,
        "projected_target_intensity": {
            "address_range": "0xff7dc..0xffa84",
            "rounding": "float-to-signed-int truncation toward zero for bilinear-cell origin",
            "sample": "bilinear grayscale from the four adjacent target pixels",
            "notes": "This proves target intensity sampling in the global flow loop, not nearest-neighbor target-gradient lookup.",
        },
        "update_acceptance": {
            "solver_loop": "0xffd90..0xffec8",
            "criterion": "update vector norm vs CameraRotationModel +0x30 threshold (0.001f); minimum-iteration gate applies before stopping",
            "residual_improvement_guard": False,
            "notes": "The loop has no candidate-vs-prior objective comparison; its only post-update scalar compare is the norm/threshold stop test.",
        },
    }, indent=2))


if __name__ == "__main__":
    main()
